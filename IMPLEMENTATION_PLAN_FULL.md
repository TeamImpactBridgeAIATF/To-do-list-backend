# IBList Backend - FULL FEATURED Implementation Plan

> **Version**: Full-Featured (All Optional Extensions Included)  
> **Purpose**: Complete implementation guide with ALL possible features  
> **Use For**: Future enhancements, feature-complete version, enterprise deployment

---

## Overview

This plan includes **ALL features**, both MVP and optional extensions. Use this for:
- Understanding the complete feature set
- Planning Phase 4B+ implementations
- Enterprise/commercial versions
- Long-term product roadmap

**Compare with**: `IMPLEMENTATION_PLAN.md` (simplified MVP version)

---

## Complete Feature Set

### MVP Features (Phases 3-4)
- ✅ Authentication (implemented)
- ✅ Lists CRUD
- ✅ Items CRUD
- ✅ Mark done/undone
- ✅ Item reordering

### Extended Features (Phases 4B-8)
- 📅 Due dates and reminders
- 🎯 Priority levels
- 🎨 List customization (colors, icons)
- 📂 List archiving
- ⭐ Favorites
- 🔁 Sub-tasks (hierarchical items)
- 🏷️ Tags and categorization
- 👥 List sharing and collaboration
- 📎 File attachments
- 📊 Activity logging and audit trail

---

## Part 1: Complete Database Schema (Full Version)

### All Tables

1. ✅ **users** - User accounts (implemented)
2. ✅ **password_reset_tokens** - Password recovery (implemented)
3. 📝 **todo_lists** - Lists with FULL customization
4. 📝 **todo_items** - Items with ALL features
5. 🔖 **tags** - Reusable labels
6. 🔗 **item_tags** - Item-tag relationships
7. 👥 **list_shares** - Collaboration
8. 📎 **item_attachments** - File uploads
9. 📊 **activity_logs** - Audit trail

### Complete Schema Relationships

```
users (1) ──────────< (N) todo_lists
                              │
                              │ (1)
                              │
                              └──< (N) todo_items
                                      │
                                      ├──< (N) todo_items (parent_item_id - sub-tasks)
                                      │
                                      ├──< (N) item_tags >──< (N) tags
                                      │
                                      └──< (N) item_attachments

users (1) ──────────< (N) list_shares >──────────< (N) todo_lists
users (1) ──────────< (N) tags (created_by)
users (1) ──────────< (N) activity_logs
```

---

## Part 2: Full Table Specifications

### Table 3: todo_lists (FULL VERSION)

```sql
CREATE TABLE todo_lists (
    -- Core fields
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    name VARCHAR(255) NOT NULL,
    
    -- Extended fields
    description TEXT,
    color VARCHAR(7),  -- Hex color code for UI (#RRGGBB)
    icon VARCHAR(50),  -- Icon name/emoji for UI
    is_archived BOOLEAN NOT NULL DEFAULT FALSE,
    is_favorite BOOLEAN NOT NULL DEFAULT FALSE,
    sort_order INTEGER NOT NULL DEFAULT 0,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign Keys
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    
    -- Indexes
    INDEX ix_todo_lists_user_id (user_id),
    INDEX ix_todo_lists_user_archived (user_id, is_archived),
    INDEX ix_todo_lists_user_favorite (user_id, is_favorite),
    INDEX ix_todo_lists_sort_order (sort_order),
    INDEX ix_todo_lists_created_at (created_at),
    
    -- Constraints
    CHECK (LENGTH(name) > 0),
    CHECK (color IS NULL OR color REGEXP '^#[0-9A-Fa-f]{6}$')
);
```

**All Fields Explained**:

| Field | Type | Purpose | MVP? |
|-------|------|---------|------|
| id | UUID | Primary key | ✅ |
| user_id | UUID FK | Owner | ✅ |
| name | VARCHAR(255) | List name | ✅ |
| description | TEXT | Longer description | ⭐ Extended |
| color | VARCHAR(7) | UI customization (#RRGGBB) | ⭐ Extended |
| icon | VARCHAR(50) | Icon/emoji for list | ⭐ Extended |
| is_archived | BOOLEAN | Hide from default view | ⭐ Extended |
| is_favorite | BOOLEAN | Pin to top | ⭐ Extended |
| sort_order | INTEGER | Manual ordering | ⭐ Extended |
| created_at | TIMESTAMP | Creation time | ✅ |
| updated_at | TIMESTAMP | Last modified | ✅ |

**Business Rules (Full)**:
- User can have unlimited lists
- List name cannot be empty
- Archived lists hidden but accessible
- Favorites shown at top
- Color must be valid hex code if provided
- Icon can be emoji or icon name (e.g., "📋", "work", "home")
- Sort order allows manual arrangement

---

### Table 4: todo_items (FULL VERSION)

```sql
CREATE TABLE todo_items (
    -- Core fields
    id VARCHAR(36) PRIMARY KEY,
    list_id VARCHAR(36) NOT NULL,
    text VARCHAR(1000) NOT NULL,
    is_done BOOLEAN NOT NULL DEFAULT FALSE,
    position INTEGER NOT NULL DEFAULT 0,
    
    -- Extended fields
    parent_item_id VARCHAR(36),  -- For sub-tasks/hierarchy
    description TEXT,
    priority VARCHAR(20) DEFAULT 'medium',  -- low, medium, high, urgent
    due_date DATE,
    due_time TIME,
    reminder_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign Keys
    FOREIGN KEY (list_id) REFERENCES todo_lists(id) ON DELETE CASCADE,
    FOREIGN KEY (parent_item_id) REFERENCES todo_items(id) ON DELETE CASCADE,
    
    -- Indexes
    INDEX ix_todo_items_list_id (list_id),
    INDEX ix_todo_items_parent_id (parent_item_id),
    INDEX ix_todo_items_is_done (is_done),
    INDEX ix_todo_items_list_done (list_id, is_done),
    INDEX ix_todo_items_list_position (list_id, position),
    INDEX ix_todo_items_due_date (due_date),
    INDEX ix_todo_items_priority (priority),
    INDEX ix_todo_items_list_priority (list_id, priority),
    
    -- Constraints
    CHECK (LENGTH(text) > 0),
    CHECK (priority IN ('low', 'medium', 'high', 'urgent')),
    CHECK (parent_item_id != id)  -- Prevent self-reference
);
```

**All Fields Explained**:

| Field | Type | Purpose | MVP? |
|-------|------|---------|------|
| id | UUID | Primary key | ✅ |
| list_id | UUID FK | Parent list | ✅ |
| text | VARCHAR(1000) | Task description | ✅ |
| is_done | BOOLEAN | Completion status | ✅ |
| position | INTEGER | Display order | ✅ |
| parent_item_id | UUID FK | Parent task (sub-tasks) | ⭐ Extended |
| description | TEXT | Detailed notes | ⭐ Extended |
| priority | ENUM | low/medium/high/urgent | ⭐ Extended |
| due_date | DATE | Deadline (date part) | ⭐ Extended |
| due_time | TIME | Deadline (time part) | ⭐ Extended |
| reminder_at | TIMESTAMP | When to remind | ⭐ Extended |
| completed_at | TIMESTAMP | Completion timestamp | ⭐ Extended |
| created_at | TIMESTAMP | Creation time | ✅ |
| updated_at | TIMESTAMP | Last modified | ✅ |

**Business Rules (Full)**:
- Item must belong to a list
- Text cannot be empty (1-1000 chars)
- Items can have sub-items (unlimited depth via parent_item_id)
- Deleting parent cascades to children
- Priority must be one of 4 values
- Due date/time are separate (can have date without time)
- Reminder triggers notification at specified time
- Completed_at automatically set when is_done becomes true
- Position determines order within list

**Sub-tasks Example**:
```
Item 1: "Complete project"
  └─ Item 1.1: "Research" (parent_item_id = Item 1.id)
  └─ Item 1.2: "Write code" (parent_item_id = Item 1.id)
      └─ Item 1.2.1: "Write tests" (parent_item_id = Item 1.2.id)
```

---

### Table 5: tags (Full Specification)

```sql
CREATE TABLE tags (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    name VARCHAR(50) NOT NULL,
    color VARCHAR(7) DEFAULT '#808080',  -- Default gray
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign Keys
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    
    -- Indexes
    INDEX ix_tags_user_id (user_id),
    UNIQUE INDEX uq_tags_user_name (user_id, name),
    
    -- Constraints
    CHECK (LENGTH(name) > 0),
    CHECK (LENGTH(name) <= 50),
    CHECK (color REGEXP '^#[0-9A-Fa-f]{6}$')
);
```

**Purpose**: User-created tags for categorizing items

**Features**:
- Each user has their own tags (not shared)
- Tag names must be unique per user
- Color-coded for visual distinction
- Max 50 characters for tag name
- Used for filtering and organizing items

**Use Cases**:
- Categorize by context: "work", "personal", "urgent"
- Categorize by project: "project-a", "project-b"
- Categorize by area: "home", "office", "errands"
- Categorize by status: "blocked", "waiting", "in-progress"

---

### Table 6: item_tags (Full Specification)

```sql
CREATE TABLE item_tags (
    id VARCHAR(36) PRIMARY KEY,
    item_id VARCHAR(36) NOT NULL,
    tag_id VARCHAR(36) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(36) NOT NULL,  -- Who applied the tag
    
    -- Foreign Keys
    FOREIGN KEY (item_id) REFERENCES todo_items(id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE CASCADE,
    
    -- Indexes
    INDEX ix_item_tags_item_id (item_id),
    INDEX ix_item_tags_tag_id (tag_id),
    INDEX ix_item_tags_created_by (created_by),
    UNIQUE INDEX uq_item_tags_item_tag (item_id, tag_id)
);
```

**Purpose**: Many-to-many relationship between items and tags

**Features**:
- One item can have multiple tags
- One tag can be on multiple items
- Tracks who applied the tag (for shared lists)
- Prevents duplicate tag on same item (unique constraint)

**Query Examples**:
```sql
-- Get all items with tag "urgent"
SELECT i.* FROM todo_items i
JOIN item_tags it ON i.id = it.item_id
JOIN tags t ON it.tag_id = t.id
WHERE t.name = 'urgent';

-- Get all tags on an item
SELECT t.* FROM tags t
JOIN item_tags it ON t.id = it.tag_id
WHERE it.item_id = 'item-uuid';
```

---

### Table 7: list_shares (Full Specification)

```sql
CREATE TABLE list_shares (
    id VARCHAR(36) PRIMARY KEY,
    list_id VARCHAR(36) NOT NULL,
    shared_with_user_id VARCHAR(36) NOT NULL,
    shared_by_user_id VARCHAR(36) NOT NULL,
    permission_level VARCHAR(20) NOT NULL DEFAULT 'view',  -- view, edit, admin
    accepted_at TIMESTAMP WITH TIME ZONE,
    revoked_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign Keys
    FOREIGN KEY (list_id) REFERENCES todo_lists(id) ON DELETE CASCADE,
    FOREIGN KEY (shared_with_user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (shared_by_user_id) REFERENCES users(id) ON DELETE CASCADE,
    
    -- Indexes
    INDEX ix_list_shares_list_id (list_id),
    INDEX ix_list_shares_shared_with (shared_with_user_id),
    INDEX ix_list_shares_shared_by (shared_by_user_id),
    INDEX ix_list_shares_accepted (accepted_at),
    UNIQUE INDEX uq_list_shares_list_user (list_id, shared_with_user_id),
    
    -- Constraints
    CHECK (permission_level IN ('view', 'edit', 'admin')),
    CHECK (shared_with_user_id != shared_by_user_id)
);
```

**Purpose**: Share lists between users for collaboration

**Permission Levels**:

| Level | Can View | Can Add Items | Can Edit Items | Can Delete Items | Can Edit List | Can Share |
|-------|----------|---------------|----------------|------------------|---------------|-----------|
| **view** | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| **edit** | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ |
| **admin** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

**States**:
- **Pending**: accepted_at IS NULL (invitation sent, not accepted)
- **Active**: accepted_at IS NOT NULL, revoked_at IS NULL
- **Revoked**: revoked_at IS NOT NULL

**Business Rules**:
- List owner always has full access (not in shares table)
- Cannot share with yourself
- Same list cannot be shared twice with same user
- Deleting list removes all shares
- Revoking share sets revoked_at timestamp (soft delete for audit)

---

### Table 8: item_attachments (Full Specification)

```sql
CREATE TABLE item_attachments (
    id VARCHAR(36) PRIMARY KEY,
    item_id VARCHAR(36) NOT NULL,
    filename VARCHAR(255) NOT NULL,  -- Stored filename (hashed/unique)
    original_filename VARCHAR(255) NOT NULL,  -- User's original name
    file_path VARCHAR(500) NOT NULL,  -- Storage location
    file_url VARCHAR(500),  -- Public URL (if using CDN)
    file_size INTEGER NOT NULL,  -- Bytes
    mime_type VARCHAR(100) NOT NULL,  -- e.g., image/png
    uploaded_by VARCHAR(36) NOT NULL,  -- Who uploaded
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign Keys
    FOREIGN KEY (item_id) REFERENCES todo_items(id) ON DELETE CASCADE,
    FOREIGN KEY (uploaded_by) REFERENCES users(id) ON DELETE CASCADE,
    
    -- Indexes
    INDEX ix_item_attachments_item_id (item_id),
    INDEX ix_item_attachments_uploaded_by (uploaded_by),
    INDEX ix_item_attachments_created_at (created_at),
    
    -- Constraints
    CHECK (file_size > 0),
    CHECK (file_size <= 10485760),  -- Max 10MB
    CHECK (LENGTH(filename) > 0)
);
```

**Purpose**: File attachments on to-do items

**Features**:
- Item can have multiple attachments
- Tracks who uploaded (for shared lists)
- Stores both original and hashed filenames
- Supports local storage or cloud (S3, etc.)
- 10MB file size limit (configurable)
- Automatic CASCADE delete with item

**Supported File Types** (configurable):
- Images: jpg, png, gif, webp
- Documents: pdf, docx, xlsx, txt
- Archives: zip, tar.gz
- Other: by MIME type

**Storage Strategies**:
1. **Local**: Store in `/uploads/{user_id}/{item_id}/{filename}`
2. **S3**: Store in S3 bucket with pre-signed URLs
3. **CDN**: Serve via CloudFront/CDN for performance

---

### Table 9: activity_logs (Full Specification)

```sql
CREATE TABLE activity_logs (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    entity_type VARCHAR(50) NOT NULL,  -- list, item, tag, share, attachment
    entity_id VARCHAR(36) NOT NULL,
    action VARCHAR(50) NOT NULL,  -- created, updated, deleted, completed, shared, etc.
    changes JSON,  -- Before/after values
    metadata JSON,  -- Additional context
    ip_address VARCHAR(45),  -- IPv4 or IPv6
    user_agent VARCHAR(500),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign Keys
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,  -- Keep logs even if user deleted
    
    -- Indexes
    INDEX ix_activity_logs_user_id (user_id),
    INDEX ix_activity_logs_entity (entity_type, entity_id),
    INDEX ix_activity_logs_action (action),
    INDEX ix_activity_logs_created_at (created_at),
    INDEX ix_activity_logs_entity_created (entity_type, entity_id, created_at),
    
    -- Constraints
    CHECK (entity_type IN ('list', 'item', 'tag', 'share', 'attachment', 'user')),
    CHECK (action IN ('created', 'updated', 'deleted', 'completed', 'uncompleted', 
                      'shared', 'unshared', 'archived', 'unarchived', 'uploaded', 'downloaded'))
);
```

**Purpose**: Complete audit trail of all user actions

**Features**:
- Immutable log (INSERT only, no UPDATE/DELETE)
- Tracks what, when, who, where
- JSON changes for before/after comparison
- Keeps logs even if user is deleted (ON DELETE SET NULL)
- Useful for debugging, analytics, and compliance

**Example Log Entry**:
```json
{
  "user_id": "user-123",
  "entity_type": "item",
  "entity_id": "item-456",
  "action": "updated",
  "changes": {
    "text": {
      "before": "Buy milk",
      "after": "Buy milk and bread"
    },
    "is_done": {
      "before": false,
      "after": true
    }
  },
  "metadata": {
    "list_id": "list-789",
    "list_name": "Groceries"
  },
  "ip_address": "192.168.1.1",
  "user_agent": "Mozilla/5.0...",
  "created_at": "2024-12-12T10:30:00Z"
}
```

**Use Cases**:
- Activity feed: "John completed 'Buy milk' in Groceries"
- Debugging: "Why did this item disappear?"
- Analytics: "How many tasks completed per day?"
- Compliance: "Who accessed this data?"
- Undo feature: "Restore previous value from changes"

---

## Part 3: Extended Implementation Phases

### Phase 3B: List Customization

**Add to todo_lists table**:
```sql
ALTER TABLE todo_lists ADD COLUMN description TEXT;
ALTER TABLE todo_lists ADD COLUMN color VARCHAR(7);
ALTER TABLE todo_lists ADD COLUMN icon VARCHAR(50);
ALTER TABLE todo_lists ADD COLUMN is_archived BOOLEAN DEFAULT FALSE;
ALTER TABLE todo_lists ADD COLUMN is_favorite BOOLEAN DEFAULT FALSE;
ALTER TABLE todo_lists ADD COLUMN sort_order INTEGER DEFAULT 0;
```

**New Endpoints**:
- `PATCH /api/lists/{list_id}/color` - Set list color
- `PATCH /api/lists/{list_id}/icon` - Set list icon
- `PATCH /api/lists/{list_id}/archive` - Archive/unarchive
- `PATCH /api/lists/{list_id}/favorite` - Toggle favorite
- `PATCH /api/lists/reorder` - Reorder lists

---

### Phase 4B: Item Extended Features

**Add to todo_items table**:
```sql
ALTER TABLE todo_items ADD COLUMN parent_item_id VARCHAR(36) REFERENCES todo_items(id) ON DELETE CASCADE;
ALTER TABLE todo_items ADD COLUMN description TEXT;
ALTER TABLE todo_items ADD COLUMN priority VARCHAR(20) DEFAULT 'medium';
ALTER TABLE todo_items ADD COLUMN due_date DATE;
ALTER TABLE todo_items ADD COLUMN due_time TIME;
ALTER TABLE todo_items ADD COLUMN reminder_at TIMESTAMP WITH TIME ZONE;
ALTER TABLE todo_items ADD COLUMN completed_at TIMESTAMP WITH TIME ZONE;

CREATE INDEX ix_todo_items_parent_id ON todo_items(parent_item_id);
CREATE INDEX ix_todo_items_due_date ON todo_items(due_date);
CREATE INDEX ix_todo_items_priority ON todo_items(priority);
```

**New Endpoints**:
- `POST /api/items/{item_id}/subtasks` - Create sub-task
- `GET /api/items/{item_id}/subtasks` - Get sub-tasks
- `PATCH /api/items/{item_id}/priority` - Set priority
- `PATCH /api/items/{item_id}/due` - Set due date/time
- `PATCH /api/items/{item_id}/reminder` - Set reminder
- `GET /api/lists/{list_id}/items?priority=high` - Filter by priority
- `GET /api/lists/{list_id}/items?overdue=true` - Get overdue items

---

### Phase 5: Tags & Categorization

**Tables**: `tags`, `item_tags`

**Models**:
- `app/models/tag.py`
- `app/models/item_tag.py`

**Endpoints** (8 total):
1. `POST /api/tags` - Create tag
2. `GET /api/tags` - Get all user's tags
3. `GET /api/tags/{tag_id}` - Get single tag
4. `PUT /api/tags/{tag_id}` - Update tag
5. `DELETE /api/tags/{tag_id}` - Delete tag
6. `POST /api/items/{item_id}/tags` - Add tags to item (bulk)
7. `DELETE /api/items/{item_id}/tags/{tag_id}` - Remove tag from item
8. `GET /api/tags/{tag_id}/items` - Get all items with tag

**Additional Query Params**:
- `GET /api/lists/{list_id}/items?tags=work,urgent` - Filter by multiple tags
- `GET /api/items?tags=personal` - Search across all lists

---

### Phase 6: Collaboration & Sharing

**Table**: `list_shares`

**Models**: `app/models/list_share.py`

**Endpoints** (8 total):
1. `POST /api/lists/{list_id}/shares` - Share list
2. `GET /api/lists/{list_id}/shares` - Get shares for list
3. `GET /api/shares/with-me` - Get lists shared with me
4. `GET /api/shares/by-me` - Get lists I've shared
5. `PUT /api/shares/{share_id}` - Update permissions
6. `POST /api/shares/{share_id}/accept` - Accept invitation
7. `POST /api/shares/{share_id}/revoke` - Revoke access
8. `DELETE /api/shares/{share_id}` - Remove share

**Permission Enforcement**:
Update all services to check permissions:
```python
def can_edit_list(db: Session, list_id: str, user_id: str) -> bool:
    # Owner always can edit
    list_obj = db.query(TodoList).filter_by(id=list_id, user_id=user_id).first()
    if list_obj:
        return True
    
    # Check if user has edit/admin permission via share
    share = db.query(ListShare).filter(
        ListShare.list_id == list_id,
        ListShare.shared_with_user_id == user_id,
        ListShare.permission_level.in_(['edit', 'admin']),
        ListShare.accepted_at.isnot(None),
        ListShare.revoked_at.is_(None)
    ).first()
    
    return share is not None
```

---

### Phase 7: File Attachments

**Table**: `item_attachments`

**Setup**:
1. Configure storage backend (local/S3)
2. Install file upload library: `python-multipart`
3. Configure max file size limits
4. Set up file cleanup on delete

**Endpoints** (5 total):
1. `POST /api/items/{item_id}/attachments` - Upload file
2. `GET /api/items/{item_id}/attachments` - List attachments
3. `GET /api/attachments/{attachment_id}` - Download file
4. `GET /api/attachments/{attachment_id}/info` - Get metadata
5. `DELETE /api/attachments/{attachment_id}` - Delete file

**File Upload Example**:
```python
@router.post("/items/{item_id}/attachments")
async def upload_attachment(
    item_id: str,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    # Validate file size
    if file.size > 10 * 1024 * 1024:  # 10MB
        raise HTTPException(400, "File too large")
    
    # Validate MIME type
    allowed_types = ["image/jpeg", "image/png", "application/pdf"]
    if file.content_type not in allowed_types:
        raise HTTPException(400, "File type not allowed")
    
    # Save file and create record
    # ...
```

---

### Phase 8: Activity Logging & Analytics

**Table**: `activity_logs`

**Implementation**:
1. Create logging middleware
2. Add logging to all CRUD operations
3. Track IP address and user agent
4. Store changes in JSON format

**Endpoints** (5 total):
1. `GET /api/activity` - Get user's activity feed
2. `GET /api/activity?entity_type=list` - Filter by entity
3. `GET /api/lists/{list_id}/activity` - List-specific activity
4. `GET /api/items/{item_id}/activity` - Item-specific activity
5. `GET /api/analytics/summary` - Activity summary (counts, trends)

**Logging Middleware**:
```python
@app.middleware("http")
async def log_activity(request: Request, call_next):
    # Capture request details
    start_time = time.time()
    
    # Process request
    response = await call_next(request)
    
    # Log to activity_logs if it was a data-changing operation
    if request.method in ["POST", "PUT", "PATCH", "DELETE"]:
        # Extract user, entity info from request
        # Create activity log entry
        # ...
    
    return response
```

---

## Part 4: Advanced Features

### Feature 1: Recurring Tasks

**Add to todo_items**:
```sql
ALTER TABLE todo_items ADD COLUMN recurrence_rule VARCHAR(100);
ALTER TABLE todo_items ADD COLUMN recurrence_end_date DATE;
```

**Recurrence Rules** (iCalendar RRULE format):
- `FREQ=DAILY;INTERVAL=1` - Every day
- `FREQ=WEEKLY;BYDAY=MO,WE,FR` - Monday, Wednesday, Friday
- `FREQ=MONTHLY;BYMONTHDAY=1` - First of each month
- `FREQ=YEARLY;BYMONTH=1;BYMONTHDAY=1` - Every New Year's Day

**Implementation**:
- Cron job checks for recurring tasks
- Creates new instance when previous is completed
- Maintains reference to original task

---

### Feature 2: Templates

**New Table**:
```sql
CREATE TABLE list_templates (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36),  -- NULL for system templates
    name VARCHAR(255) NOT NULL,
    description TEXT,
    is_public BOOLEAN DEFAULT FALSE,
    template_data JSON NOT NULL,  -- List structure + items
    created_at TIMESTAMP WITH TIME ZONE
);
```

**Endpoints**:
- `GET /api/templates` - Browse templates
- `POST /api/templates` - Create template from list
- `POST /api/lists/from-template/{template_id}` - Create list from template

---

### Feature 3: Time Tracking

**Add to todo_items**:
```sql
ALTER TABLE todo_items ADD COLUMN estimated_minutes INTEGER;
ALTER TABLE todo_items ADD COLUMN actual_minutes INTEGER;
ALTER TABLE todo_items ADD COLUMN started_at TIMESTAMP WITH TIME ZONE;
```

**New Table**:
```sql
CREATE TABLE time_entries (
    id VARCHAR(36) PRIMARY KEY,
    item_id VARCHAR(36) NOT NULL,
    user_id VARCHAR(36) NOT NULL,
    started_at TIMESTAMP WITH TIME ZONE NOT NULL,
    ended_at TIMESTAMP WITH TIME ZONE,
    duration_minutes INTEGER,
    notes TEXT
);
```

---

### Feature 4: Notifications

**New Table**:
```sql
CREATE TABLE notifications (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    type VARCHAR(50) NOT NULL,  -- reminder, share_invite, item_assigned
    title VARCHAR(255) NOT NULL,
    message TEXT,
    entity_type VARCHAR(50),
    entity_id VARCHAR(36),
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE
);
```

**Notification Types**:
- Reminder due
- Item assigned to you
- List shared with you
- Collaborator completed task
- Comment added
- Deadline approaching

---

### Feature 5: Comments & Discussion

**New Table**:
```sql
CREATE TABLE item_comments (
    id VARCHAR(36) PRIMARY KEY,
    item_id VARCHAR(36) NOT NULL,
    user_id VARCHAR(36) NOT NULL,
    comment TEXT NOT NULL,
    parent_comment_id VARCHAR(36),  -- For threaded comments
    created_at TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE,
    
    FOREIGN KEY (item_id) REFERENCES todo_items(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (parent_comment_id) REFERENCES item_comments(id) ON DELETE CASCADE
);
```

---

## Part 5: Performance Optimization (Full System)

### Database Optimization

**Additional Indexes**:
```sql
-- For activity feed queries
CREATE INDEX ix_activity_logs_user_created 
  ON activity_logs(user_id, created_at DESC);

-- For overdue items
CREATE INDEX ix_todo_items_overdue 
  ON todo_items(due_date) 
  WHERE is_done = FALSE;

-- For priority + list queries
CREATE INDEX ix_todo_items_list_priority_done 
  ON todo_items(list_id, priority, is_done);

-- For shared list queries
CREATE INDEX ix_list_shares_active 
  ON list_shares(shared_with_user_id, accepted_at) 
  WHERE revoked_at IS NULL;
```

**Materialized Views** (PostgreSQL):
```sql
CREATE MATERIALIZED VIEW user_stats AS
SELECT 
    u.id as user_id,
    COUNT(DISTINCT l.id) as list_count,
    COUNT(DISTINCT i.id) as item_count,
    COUNT(DISTINCT CASE WHEN i.is_done = FALSE THEN i.id END) as open_item_count,
    COUNT(DISTINCT CASE WHEN i.is_done = TRUE THEN i.id END) as completed_item_count
FROM users u
LEFT JOIN todo_lists l ON u.id = l.user_id
LEFT JOIN todo_items i ON l.id = i.list_id
GROUP BY u.id;

-- Refresh periodically
REFRESH MATERIALIZED VIEW user_stats;
```

---

### Caching Strategy

**Redis Cache Keys**:
```python
# User's lists (expires in 5 minutes)
cache_key = f"user:{user_id}:lists"

# List items (expires in 2 minutes)
cache_key = f"list:{list_id}:items"

# User's tags (expires in 10 minutes)
cache_key = f"user:{user_id}:tags"

# Open items count (expires in 1 minute)
cache_key = f"list:{list_id}:open_count"
```

**Cache Invalidation**:
```python
def invalidate_list_cache(list_id: str, user_id: str):
    redis.delete(f"user:{user_id}:lists")
    redis.delete(f"list:{list_id}:items")
    redis.delete(f"list:{list_id}:open_count")
```

---

### Query Optimization

**Use SELECT_IN loading** to avoid N+1:
```python
# Bad (N+1 queries)
lists = db.query(TodoList).filter_by(user_id=user_id).all()
for list in lists:
    item_count = len(list.items)  # Lazy load - N queries

# Good (2 queries total)
from sqlalchemy.orm import selectinload

lists = db.query(TodoList).options(
    selectinload(TodoList.items)
).filter_by(user_id=user_id).all()
```

---

## Part 6: Testing Strategy (Complete)

### Unit Tests (200+ tests)

**Models**: Test constraints, relationships, cascade deletes
**Services**: Test business logic, permissions, edge cases
**Schemas**: Test validation, serialization
**Utils**: Test helpers, formatters

### Integration Tests (100+ tests)

**Happy Paths**: Complete user flows
**Error Cases**: Invalid inputs, unauthorized access
**Edge Cases**: Empty lists, nested items, duplicate tags
**Concurrent Operations**: Race conditions, locks

### Performance Tests

**Load Testing**: 100 concurrent users
**Stress Testing**: 1000 concurrent users
**Endurance**: 24-hour continuous operation
**Spike Testing**: Sudden traffic bursts

### Security Tests

**OWASP Top 10**: SQL injection, XSS, CSRF, etc.
**Authentication**: Token expiry, refresh flows
**Authorization**: Permission boundaries
**Data Isolation**: Cross-user access attempts

---

## Part 7: Deployment Checklist

### Pre-Deployment

- [ ] All tests passing (unit, integration, performance)
- [ ] Security audit completed
- [ ] Database migrations tested (up and down)
- [ ] Environment variables configured
- [ ] SSL certificates installed
- [ ] Backup strategy in place
- [ ] Monitoring configured (logs, metrics, alerts)
- [ ] Documentation complete

### Production Configuration

```python
# settings.py
class ProductionSettings(Settings):
    DEBUG = False
    DATABASE_URL = os.getenv("DATABASE_URL")  # PostgreSQL
    SECRET_KEY = os.getenv("SECRET_KEY")  # Strong random key
    ALLOWED_HOSTS = ["api.iblist.com"]
    REDIS_URL = os.getenv("REDIS_URL")
    S3_BUCKET = os.getenv("S3_BUCKET")
    CDN_URL = os.getenv("CDN_URL")
    SENTRY_DSN = os.getenv("SENTRY_DSN")  # Error tracking
```

---

## Conclusion

This FULL FEATURED implementation plan provides:

✅ **Complete database schema** with all optional features  
✅ **Extended functionality** beyond MVP requirements  
✅ **Advanced features** for enterprise deployment  
✅ **Performance optimization** strategies  
✅ **Security best practices**  
✅ **Scalability considerations**  

**Use this plan for**:
- Long-term product roadmap
- Enterprise/commercial versions
- Understanding complete feature set
- Planning Phase 4B+ implementations

**Compare with** `IMPLEMENTATION_PLAN.md` for MVP-focused approach.

🚀 **Ready for full-featured development!**
