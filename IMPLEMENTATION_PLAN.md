# IBList Backend - Database-Driven Implementation Plan

## ✅ Alignment with Requirements (todo.md)

**This plan is designed to meet ALL requirements from todo.md:**

### MVP Requirements (Must Have)
- ✅ **Authentication**: Sign up, login, logout, session persistence → **Implemented**
- ✅ **Lists**: Create, rename, delete, view own lists → **Phase 3 (MVP schema)**
- ✅ **Items**: Add, edit, mark done, delete, count open items → **Phase 4 (MVP schema)**
- ✅ **Data Security**: Server storage, cross-device sync, user isolation → **Built-in**

### Stretch Goals (From todo.md)
- 📅 **Due dates** → Planned as Phase 4B (ALTER TABLE extension)
- 🎯 **Reorder items** → MVP includes `position` field
- 🔍 **Filter by status** → Supported by `is_done` field
- 🏷️ **Tags/Categories** → Phase 5 (optional, not required)
- 👥 **Share lists** → Phase 6 (optional, not required)

### Schema Strategy
- **MVP First**: Simplified schema (Phases 3-4) meets ALL required features
- **Extensible**: Can add stretch goal fields via ALTER TABLE without breaking changes
- **No Over-Engineering**: MVP excludes nice-to-have features (tags, sharing, priorities)
- **Production-Ready**: Proper constraints, indexes, and relationships from day one

---

## Philosophy: Database-First Design

This implementation follows a **database-driven architecture** where:
1. Database schema is designed first with proper normalization and relationships
2. All features are built on top of the schema
3. Schema integrity and data consistency are never compromised
4. Proper indexes, constraints, and relationships ensure performance and data quality
5. **MVP is simple, but extensible** for future enhancements

---

## Part 1: Complete Database Schema Design

### MVP Tables (Phases 3-4) - Required for todo.md

1. ✅ **users** - User accounts and authentication (Implemented)
2. ✅ **password_reset_tokens** - Password recovery (Implemented)
3. 📝 **todo_lists** - User's to-do lists (MVP: id, user_id, name, timestamps)
4. 📝 **todo_items** - Individual tasks (MVP: id, list_id, text, is_done, position, timestamps)

### Extended Tables (Phases 5-8) - Stretch Goals / Optional

5. 🔖 **tags** - Reusable labels for categorization (Phase 5 - Optional)
6. 🔗 **item_tags** - Many-to-many relationship between items and tags (Phase 5 - Optional)
7. 👥 **list_shares** - Share lists with other users (Phase 6 - Optional)
8. 📎 **item_attachments** - File attachments on items (Phase 7 - Optional)
9. 📊 **activity_logs** - Audit trail of changes (Phase 8 - Optional)

**Implementation Priority:**
- **Phases 3-4** (MVP): Covers ALL requirements from todo.md
- **Phases 5-8** (Optional): Enhanced features for stretch goals

### MVP Schema Relationships (Simplified)

```
users (1) ──────────< (N) todo_lists
                              │
                              │ (1)
                              │
                              └──< (N) todo_items
```

**Simple, clean, and meets all MVP requirements!**

### Full Schema Relationships (With Optional Features)

```
users (1) ──────────< (N) todo_lists
                              │
                              │ (1)
                              │
                              └──< (N) todo_items
                                      │
                                      │ (N)
                                      │
                                      ├──< (N) item_tags >──< (N) tags
                                      │
                                      └──< (N) item_attachments

users (1) ──────────< (N) list_shares >──────────< (N) todo_lists
users (1) ──────────< (N) tags (created_by)
```

---

## Part 2: Detailed Table Specifications

### Table 1: users ✅ (Already Implemented)

```sql
CREATE TABLE users (
    id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255),
    status VARCHAR(30) NOT NULL DEFAULT 'active',
    password_changed_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Indexes
    INDEX ix_users_email (email),
    INDEX ix_users_status (status)
);
```

**Purpose**: Core user accounts and authentication  
**Status**: ✅ Implemented  
**Relationships**: 
- One user has many todo_lists
- One user has many list_shares (as sharer)
- One user has many tags

---

### Table 2: password_reset_tokens ✅ (Already Implemented)

```sql
CREATE TABLE password_reset_tokens (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    token VARCHAR(255) UNIQUE NOT NULL,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    used_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign Keys
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    
    -- Indexes
    INDEX ix_password_reset_tokens_user_id (user_id),
    INDEX ix_password_reset_tokens_token (token),
    INDEX ix_password_reset_tokens_expires_at (expires_at)
);
```

**Purpose**: Password recovery tokens  
**Status**: ✅ Implemented  

---

### Table 3: todo_lists (Core Table - Phase 3)

```sql
CREATE TABLE todo_lists (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    name VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign Keys
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    
    -- Indexes
    INDEX ix_todo_lists_user_id (user_id),
    INDEX ix_todo_lists_created_at (created_at),
    
    -- Constraints
    CHECK (LENGTH(name) > 0)
);
```

**MVP SIMPLIFIED VERSION** (above)
- Removed: description, color, icon, is_archived, is_favorite, sort_order
- Keeps: Essential fields for core functionality
- Extensible: Can add fields later without breaking changes

**FULL VERSION** (for stretch goals - Phase 3B):
```sql
-- Add these columns later if needed:
ALTER TABLE todo_lists ADD COLUMN description TEXT;
ALTER TABLE todo_lists ADD COLUMN color VARCHAR(7);
ALTER TABLE todo_lists ADD COLUMN is_archived BOOLEAN DEFAULT FALSE;
-- etc.
```

**Purpose**: User's to-do lists (projects, categories)  
**MVP Fields**:
- `id`: UUID primary key
- `user_id`: Owner of the list
- `name`: List name (required)
- `created_at`, `updated_at`: Timestamps for auditing

**Business Rules**:
- User can have unlimited lists
- List name cannot be empty (CHECK constraint)
- Deleting user cascades to delete all their lists (FK CASCADE)
- Simple and focused on core functionality

**Stretch Goal Fields** (can be added later via ALTER TABLE):
- `description`: Longer text description
- `color`: UI color (#RRGGBB hex code)
- `icon`: Icon name or emoji
- `is_archived`: Soft delete/hide from view
- `is_favorite`: Pin to top of list
- `sort_order`: Manual reordering

---

### Table 4: todo_items (Core Table - Phase 4)

```sql
CREATE TABLE todo_items (
    id VARCHAR(36) PRIMARY KEY,
    list_id VARCHAR(36) NOT NULL,
    text VARCHAR(500) NOT NULL,
    is_done BOOLEAN NOT NULL DEFAULT FALSE,
    position INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign Keys
    FOREIGN KEY (list_id) REFERENCES todo_lists(id) ON DELETE CASCADE,
    
    -- Indexes
    INDEX ix_todo_items_list_id (list_id),
    INDEX ix_todo_items_is_done (is_done),
    INDEX ix_todo_items_list_done (list_id, is_done),
    INDEX ix_todo_items_list_position (list_id, position),
    
    -- Constraints
    CHECK (LENGTH(text) > 0)
);
```

**MVP SIMPLIFIED VERSION** (above)
- Removed: parent_item_id, description, priority, due_date, due_time, reminder_at, completed_at
- Keeps: Essential fields for core to-do functionality
- Extensible: Can add fields later via ALTER TABLE

**FULL VERSION** (for stretch goals - Phase 4B):
```sql
-- Add these columns later if needed:
ALTER TABLE todo_items ADD COLUMN parent_item_id VARCHAR(36) REFERENCES todo_items(id) ON DELETE CASCADE;
ALTER TABLE todo_items ADD COLUMN description TEXT;
ALTER TABLE todo_items ADD COLUMN priority VARCHAR(20) DEFAULT 'medium';
ALTER TABLE todo_items ADD COLUMN due_date DATE;
-- etc.
```

**Purpose**: Individual to-do items/tasks  
**MVP Fields**:
- `id`: UUID primary key
- `list_id`: Which list this item belongs to
- `text`: Task description (required, max 500 chars)
- `is_done`: Completion status (boolean)
- `position`: Manual ordering within list (for drag-drop reorder)
- `created_at`, `updated_at`: Timestamps for auditing

**Business Rules**:
- Item must belong to a list
- Deleting list cascades to delete all items (FK CASCADE)
- Position determines display order
- Text cannot be empty (CHECK constraint)
- Simple and focused on core to-do functionality

**Stretch Goal Fields** (can be added later via ALTER TABLE):
- `parent_item_id`: For sub-tasks (recursive FK)
- `description`: Longer notes/details
- `priority`: Task priority (low/medium/high/urgent)
- `due_date`: Deadline date
- `due_time`: Deadline time
- `reminder_at`: Reminder timestamp
- `completed_at`: Completion timestamp (for analytics)

---

### Table 5: tags (Supporting Table - Phase 5)

```sql
CREATE TABLE tags (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    name VARCHAR(50) NOT NULL,
    color VARCHAR(7) DEFAULT '#808080',  -- Default gray
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign Keys
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    
    -- Indexes
    INDEX ix_tags_user_id (user_id),
    UNIQUE INDEX uq_tags_user_name (user_id, name),
    
    -- Constraints
    CHECK (LENGTH(name) > 0),
    CHECK (color REGEXP '^#[0-9A-Fa-f]{6}$')
);
```

**Purpose**: User-created tags/labels for categorization  
**Fields**:
- `id`: UUID primary key
- `user_id`: Creator/owner of tag
- `name`: Tag name (unique per user)
- `color`: Display color
- Timestamp for auditing

**Business Rules**:
- Tags are user-specific
- Tag names must be unique per user
- Deleting user cascades to delete their tags
- Color must be valid hex code

---

### Table 6: item_tags (Junction Table - Phase 5)

```sql
CREATE TABLE item_tags (
    id VARCHAR(36) PRIMARY KEY,
    item_id VARCHAR(36) NOT NULL,
    tag_id VARCHAR(36) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign Keys
    FOREIGN KEY (item_id) REFERENCES todo_items(id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE,
    
    -- Indexes
    INDEX ix_item_tags_item_id (item_id),
    INDEX ix_item_tags_tag_id (tag_id),
    UNIQUE INDEX uq_item_tags_item_tag (item_id, tag_id)
);
```

**Purpose**: Many-to-many relationship between items and tags  
**Fields**:
- `id`: UUID primary key
- `item_id`: Reference to todo_items
- `tag_id`: Reference to tags
- Timestamp for auditing

**Business Rules**:
- One item can have multiple tags
- One tag can be applied to multiple items
- Same tag cannot be applied twice to same item (unique constraint)
- Deleting item removes all its tag associations
- Deleting tag removes all item associations

---

### Table 7: list_shares (Supporting Table - Phase 6)

```sql
CREATE TABLE list_shares (
    id VARCHAR(36) PRIMARY KEY,
    list_id VARCHAR(36) NOT NULL,
    shared_with_user_id VARCHAR(36) NOT NULL,
    shared_by_user_id VARCHAR(36) NOT NULL,
    permission_level VARCHAR(20) NOT NULL DEFAULT 'view',  -- view, edit, admin
    accepted_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign Keys
    FOREIGN KEY (list_id) REFERENCES todo_lists(id) ON DELETE CASCADE,
    FOREIGN KEY (shared_with_user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (shared_by_user_id) REFERENCES users(id) ON DELETE CASCADE,
    
    -- Indexes
    INDEX ix_list_shares_list_id (list_id),
    INDEX ix_list_shares_shared_with (shared_with_user_id),
    INDEX ix_list_shares_shared_by (shared_by_user_id),
    UNIQUE INDEX uq_list_shares_list_user (list_id, shared_with_user_id),
    
    -- Constraints
    CHECK (permission_level IN ('view', 'edit', 'admin')),
    CHECK (shared_with_user_id != shared_by_user_id)
);
```

**Purpose**: Share lists between users (collaboration)  
**Fields**:
- `id`: UUID primary key
- `list_id`: Which list is shared
- `shared_with_user_id`: Recipient of share
- `shared_by_user_id`: Who shared the list
- `permission_level`: What recipient can do
- `accepted_at`: When recipient accepted (NULL = pending)
- Timestamp for auditing

**Business Rules**:
- List can be shared with multiple users
- Same list cannot be shared twice with same user
- Cannot share with yourself
- Deleting list removes all shares
- Deleting user removes shares they created or received
- Permission levels:
  - `view`: Read-only access
  - `edit`: Can add/edit/delete items
  - `admin`: Can edit list and manage shares

---

### Table 8: item_attachments (Optional - Phase 7)

```sql
CREATE TABLE item_attachments (
    id VARCHAR(36) PRIMARY KEY,
    item_id VARCHAR(36) NOT NULL,
    filename VARCHAR(255) NOT NULL,
    original_filename VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    file_size INTEGER NOT NULL,
    mime_type VARCHAR(100) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign Keys
    FOREIGN KEY (item_id) REFERENCES todo_items(id) ON DELETE CASCADE,
    
    -- Indexes
    INDEX ix_item_attachments_item_id (item_id),
    
    -- Constraints
    CHECK (file_size > 0),
    CHECK (LENGTH(filename) > 0)
);
```

**Purpose**: File attachments on to-do items  
**Fields**:
- `id`: UUID primary key
- `item_id`: Which item this is attached to
- `filename`: Stored filename (unique/hashed)
- `original_filename`: User's original filename
- `file_path`: Storage path/URL
- `file_size`: File size in bytes
- `mime_type`: File MIME type
- Timestamp for auditing

**Business Rules**:
- Item can have multiple attachments
- Deleting item removes all attachments (cascade + file cleanup)
- File size must be positive
- Filename cannot be empty

---

### Table 9: activity_logs (Optional - Phase 8)

```sql
CREATE TABLE activity_logs (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    entity_type VARCHAR(50) NOT NULL,  -- list, item, tag, share
    entity_id VARCHAR(36) NOT NULL,
    action VARCHAR(50) NOT NULL,  -- created, updated, deleted, completed, shared
    changes TEXT,  -- JSON of what changed
    ip_address VARCHAR(45),
    user_agent VARCHAR(500),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign Keys
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    
    -- Indexes
    INDEX ix_activity_logs_user_id (user_id),
    INDEX ix_activity_logs_entity (entity_type, entity_id),
    INDEX ix_activity_logs_created_at (created_at),
    
    -- Constraints
    CHECK (entity_type IN ('list', 'item', 'tag', 'share', 'user')),
    CHECK (action IN ('created', 'updated', 'deleted', 'completed', 'uncompleted', 'shared', 'unshared'))
);
```

**Purpose**: Audit trail of all user actions  
**Fields**:
- `id`: UUID primary key
- `user_id`: Who performed the action
- `entity_type`: What type of entity
- `entity_id`: Which specific entity
- `action`: What action was performed
- `changes`: JSON of before/after values
- `ip_address`: User's IP for security
- `user_agent`: Browser/app identifier
- Timestamp for auditing

**Business Rules**:
- Immutable log (no updates/deletes)
- One entry per action
- Used for activity feeds and debugging
- Deleting user does NOT delete their logs (data retention)

---

## Part 3: Implementation Phases

### Phase 3: Core Lists Feature (Priority 1 - MVP)

**Tables**: `todo_lists` (simplified MVP schema)

**Models**: `app/models/todo_list.py`
**Schemas**: `app/schemas/lists.py`
**Services**: `app/services/list_service.py`
**Routers**: `app/routers/lists.py`

**MVP Fields to Implement**:
- Required: id, user_id, name, created_at, updated_at
- **NO optional fields** for MVP (description, color, icon, archiving, etc.)
- Keep it simple and focused!

**Endpoints** (MVP):
1. `POST /api/lists` - Create list
2. `GET /api/lists` - Get all user's lists
3. `GET /api/lists/{list_id}` - Get single list with items
4. `PUT /api/lists/{list_id}` - Update list name
5. `DELETE /api/lists/{list_id}` - Delete list

**Migration**:
```bash
alembic revision --autogenerate -m "add_todo_lists_table_mvp"
alembic upgrade head
```

**Testing**: Create `test_lists.py` to verify all CRUD operations and user isolation

---

### Phase 4: Core Items Feature (Priority 1 - MVP)

**Tables**: `todo_items` (simplified MVP schema)

**Models**: `app/models/todo_item.py`
**Schemas**: `app/schemas/items.py`
**Services**: `app/services/item_service.py`
**Routers**: `app/routers/items.py`

**MVP Fields to Implement**:
- Required: id, list_id, text, is_done, position, created_at, updated_at
- **NO optional fields** for MVP (description, priority, due dates, parent_item_id, etc.)
- Covers ALL requirements from todo.md!

**Endpoints** (MVP):
1. `POST /api/lists/{list_id}/items` - Create item
2. `GET /api/lists/{list_id}/items` - Get items (all or filtered by is_done)
3. `GET /api/items/{item_id}` - Get single item
4. `PUT /api/items/{item_id}` - Update item text and/or is_done
5. `PATCH /api/items/{item_id}/toggle` - Toggle done status (convenience)
6. `PATCH /api/lists/{list_id}/items/reorder` - Reorder items (update positions)
7. `DELETE /api/items/{item_id}` - Delete item

**Migration**:
```bash
alembic revision --autogenerate -m "add_todo_items_table_mvp"
alembic upgrade head
```

**Testing**: Create `test_items.py` to verify all operations and cascade deletes

---

### Phase 4B: Extended Item Features (Stretch Goals - Optional)

**Add these fields ONLY if needed** (via ALTER TABLE after MVP is complete):
```sql
ALTER TABLE todo_items ADD COLUMN description TEXT;
ALTER TABLE todo_items ADD COLUMN priority VARCHAR(20) DEFAULT 'medium';
ALTER TABLE todo_items ADD COLUMN due_date DATE;
ALTER TABLE todo_items ADD COLUMN due_time TIME;
ALTER TABLE todo_items ADD COLUMN parent_item_id VARCHAR(36) REFERENCES todo_items(id) ON DELETE CASCADE;
```

**Additional Endpoints** (if Phase 4B implemented):
- `PATCH /api/items/{item_id}/priority` - Update priority
- `GET /api/lists/{list_id}/items?priority=high` - Filter by priority
- `GET /api/lists/{list_id}/items?overdue=true` - Get overdue items

---

### Phase 5: Tags Feature (Optional - Stretch Goal)

**Status**: NOT REQUIRED for todo.md MVP - Implement ONLY if time permits

**Tables**: `tags`, `item_tags`

**Models**: 
- `app/models/tag.py`
- `app/models/item_tag.py`

**Schemas**: `app/schemas/tags.py`
**Services**: `app/services/tag_service.py`
**Routers**: `app/routers/tags.py`

**Endpoints**:
1. `POST /api/tags` - Create tag
2. `GET /api/tags` - Get all user's tags
3. `PUT /api/tags/{tag_id}` - Update tag
4. `DELETE /api/tags/{tag_id}` - Delete tag
5. `POST /api/items/{item_id}/tags/{tag_id}` - Add tag to item
6. `DELETE /api/items/{item_id}/tags/{tag_id}` - Remove tag from item
7. `GET /api/items/{item_id}/tags` - Get item's tags
8. `GET /api/tags/{tag_id}/items` - Get items with tag

**Migration**:
```bash
alembic revision --autogenerate -m "add_tags_and_item_tags_tables"
alembic upgrade head
```

---

### Phase 6: List Sharing (Optional - Stretch Goal)

**Status**: Mentioned in todo.md stretch goals as "Share a list with another user"

**Tables**: `list_shares`

**Models**: `app/models/list_share.py`
**Schemas**: `app/schemas/shares.py`
**Services**: `app/services/share_service.py`
**Routers**: `app/routers/shares.py`

**Endpoints**:
1. `POST /api/lists/{list_id}/shares` - Share list
2. `GET /api/lists/{list_id}/shares` - Get list shares
3. `GET /api/shares/with-me` - Get lists shared with me
4. `PUT /api/shares/{share_id}` - Update share permissions
5. `POST /api/shares/{share_id}/accept` - Accept share
6. `DELETE /api/shares/{share_id}` - Remove share

**Migration**:
```bash
alembic revision --autogenerate -m "add_list_shares_table"
alembic upgrade head
```

---

### Phase 7: Attachments (Optional - Future Enhancement)

**Status**: NOT REQUIRED - Advanced feature for future consideration

**Tables**: `item_attachments`

**Models**: `app/models/item_attachment.py`
**Schemas**: `app/schemas/attachments.py`
**Services**: `app/services/attachment_service.py`
**Routers**: `app/routers/attachments.py`

**Additional Setup**:
- File storage configuration (local/S3)
- File upload handling
- File size limits
- MIME type validation

**Endpoints**:
1. `POST /api/items/{item_id}/attachments` - Upload attachment
2. `GET /api/items/{item_id}/attachments` - Get attachments
3. `GET /api/attachments/{attachment_id}` - Download attachment
4. `DELETE /api/attachments/{attachment_id}` - Delete attachment

---

### Phase 8: Activity Logging (Optional - Future Enhancement)

**Status**: NOT REQUIRED - Advanced feature for future consideration

**Tables**: `activity_logs`

**Models**: `app/models/activity_log.py`
**Schemas**: `app/schemas/activity.py`
**Services**: `app/services/activity_service.py`
**Routers**: `app/routers/activity.py`

**Integration**:
- Add logging to all create/update/delete operations
- Create middleware to capture IP and user agent

**Endpoints**:
1. `GET /api/activity` - Get user's activity feed
2. `GET /api/lists/{list_id}/activity` - Get list activity
3. `GET /api/items/{item_id}/activity` - Get item activity

---

## Part 4: Database Optimization Strategy

### Indexes Strategy

**Primary Indexes** (Already in schema):
- All foreign keys have indexes
- Frequently queried combinations (list_id + is_done)
- Unique constraints for data integrity

**Query Patterns to Optimize**:
1. Get all lists for user → `ix_todo_lists_user_id`
2. Get all items in list → `ix_todo_items_list_id`
3. Get open items count → `ix_todo_items_list_done`
4. Get items by priority → `ix_todo_items_priority`
5. Get items by due date → `ix_todo_items_due_date`
6. Get user's tags → `ix_tags_user_id`
7. Get shared lists → `ix_list_shares_shared_with`

### Performance Considerations

1. **Pagination**: Implement limit/offset for large lists
2. **Soft Deletes**: Use `deleted_at` instead of hard deletes for recovery
3. **Caching**: Cache user's lists and tags (Redis)
4. **Eager Loading**: Use SQLAlchemy relationships to prevent N+1 queries
5. **Connection Pooling**: Configure appropriate pool size

---

## Part 5: Data Integrity Rules

### Cascade Rules

```
users DELETE CASCADE →
    ├── todo_lists DELETE CASCADE →
    │   ├── todo_items DELETE CASCADE →
    │   │   ├── item_tags DELETE CASCADE
    │   │   └── item_attachments DELETE CASCADE (+ file cleanup)
    │   └── list_shares DELETE CASCADE
    ├── tags DELETE CASCADE →
    │   └── item_tags DELETE CASCADE
    └── password_reset_tokens DELETE CASCADE
```

### Validation Rules

**At Database Level**:
- NOT NULL constraints
- CHECK constraints (priority values, color format)
- UNIQUE constraints (email, tag names)
- Foreign key constraints

**At Application Level** (Pydantic):
- String length limits
- Email format validation
- Password strength requirements
- Date range validation

---

## Part 6: Migration Strategy

### Initial Database Setup

```bash
# 1. Create all tables in order (respecting foreign keys)
alembic revision --autogenerate -m "initial_schema"

# 2. Review generated migration
# 3. Add any custom indexes or constraints
# 4. Apply migration
alembic upgrade head
```

### Adding New Features

```bash
# Each phase gets its own migration
alembic revision --autogenerate -m "add_tags_feature"
alembic upgrade head
```

### Rollback Strategy

```bash
# Rollback last migration
alembic downgrade -1

# Rollback to specific version
alembic downgrade <revision_id>

# Rollback all
alembic downgrade base
```

---

## Part 7: Implementation Checklist

### Phase 3: Lists (Week 1)
- [ ] Design final todo_lists schema
- [ ] Create model: `app/models/todo_list.py`
- [ ] Create schemas: `app/schemas/lists.py`
- [ ] Create service: `app/services/list_service.py`
- [ ] Create router: `app/routers/lists.py`
- [ ] Create migration
- [ ] Apply migration
- [ ] Write tests: `test_lists.py`
- [ ] Test all endpoints
- [ ] Document API

### Phase 4: Items (Week 2)
- [ ] Design final todo_items schema
- [ ] Create model: `app/models/todo_item.py`
- [ ] Create schemas: `app/schemas/items.py`
- [ ] Create service: `app/services/item_service.py`
- [ ] Create router: `app/routers/items.py`
- [ ] Update list service (count items)
- [ ] Update list router (include items)
- [ ] Create migration
- [ ] Apply migration
- [ ] Write tests: `test_items.py`
- [ ] Test all endpoints
- [ ] Document API

### Phase 5: Tags (Week 3)
- [ ] Create models: `tag.py`, `item_tag.py`
- [ ] Create schemas: `app/schemas/tags.py`
- [ ] Create service: `app/services/tag_service.py`
- [ ] Create router: `app/routers/tags.py`
- [ ] Create migration
- [ ] Apply migration
- [ ] Write tests
- [ ] Document API

### Phase 6: Sharing (Week 4)
- [ ] Create model: `app/models/list_share.py`
- [ ] Update permissions logic in services
- [ ] Create schemas: `app/schemas/shares.py`
- [ ] Create service: `app/services/share_service.py`
- [ ] Create router: `app/routers/shares.py`
- [ ] Create migration
- [ ] Apply migration
- [ ] Write tests
- [ ] Document API

### Phase 7: Attachments (Optional)
- [ ] Configure file storage
- [ ] Create model: `app/models/item_attachment.py`
- [ ] Create schemas: `app/schemas/attachments.py`
- [ ] Create service: `app/services/attachment_service.py`
- [ ] Create router: `app/routers/attachments.py`
- [ ] Add file cleanup on delete
- [ ] Create migration
- [ ] Write tests
- [ ] Document API

### Phase 8: Activity Logs (Optional)
- [ ] Create model: `app/models/activity_log.py`
- [ ] Create logging middleware
- [ ] Integrate logging in all services
- [ ] Create schemas: `app/schemas/activity.py`
- [ ] Create service: `app/services/activity_service.py`
- [ ] Create router: `app/routers/activity.py`
- [ ] Create migration
- [ ] Write tests
- [ ] Document API

---

## Part 8: Testing Strategy

### Unit Tests
- Test each service method independently
- Mock database calls
- Test validation logic

### Integration Tests
- Test complete API flows
- Test with real database (test DB)
- Test cascade deletes
- Test data isolation

### Performance Tests
- Test with large datasets
- Test query performance
- Test pagination
- Identify slow queries

### Security Tests
- Test authentication on all endpoints
- Test authorization (can't access other users' data)
- Test input validation
- Test SQL injection prevention

---

## Part 9: API Documentation Structure

### Endpoint Groups

1. **Authentication** (6 endpoints) ✅
2. **Health** (2 endpoints) ✅
3. **Lists** (7 endpoints)
4. **Items** (8 endpoints)
5. **Tags** (8 endpoints)
6. **Shares** (6 endpoints)
7. **Attachments** (4 endpoints) - Optional
8. **Activity** (3 endpoints) - Optional

**Total Core Endpoints**: 29  
**Total with Optional**: 36

---

## Part 10: Success Criteria

### MVP (Phases 3-4)
✅ Users can create/read/update/delete lists  
✅ Users can create/read/update/delete items  
✅ Items can be marked done/undone  
✅ Items can have priorities and due dates  
✅ Items can be reordered  
✅ Open items count is accurate  
✅ All data is properly isolated by user  
✅ All operations are fast (<100ms)  
✅ Database integrity maintained  

### Full Feature Set (Phases 5-6)
✅ Users can create and apply tags  
✅ Users can filter items by tags  
✅ Users can share lists with other users  
✅ Shared users have appropriate permissions  
✅ Activity is logged for audit trail  

### Production Ready
✅ All endpoints documented  
✅ All endpoints tested  
✅ Database properly indexed  
✅ Migrations are reversible  
✅ Error handling is comprehensive  
✅ Security is verified  
✅ Performance is acceptable  

---

## Conclusion

This database-driven implementation plan ensures:

1. **Proper Normalization**: No data redundancy
2. **Data Integrity**: Foreign keys and constraints
3. **Performance**: Strategic indexes
4. **Scalability**: Can handle growth
5. **Maintainability**: Clear relationships
6. **Flexibility**: Easy to extend

The schema supports all standard to-do list features plus advanced features like:
- Collaboration (sharing)
- Organization (tags)
- Sub-tasks (hierarchy)
- File attachments
- Activity tracking
- Customization (colors, icons)

Ready for implementation! 🚀
