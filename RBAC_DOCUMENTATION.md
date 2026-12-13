# RBAC (Role-Based Access Control) Implementation

## Overview

The IBList backend now includes a comprehensive Role-Based Access Control (RBAC) system with admin dashboard capabilities. This system provides granular permission control, user management, and data recovery features.

## Role Hierarchy

The system implements a 4-tier role hierarchy:

### 1. User (Default)
- **Description**: Standard user with no special permissions
- **Capabilities**: Can only manage their own lists and items
- **Permissions**: None (inherits from standard user endpoints)

### 2. Moderator
- **Description**: Read-only access to all content for moderation purposes
- **Capabilities**:
  - View all users, lists, and items
  - Access audit logs
- **Permissions**:
  - `list:read:all` - View any user's lists
  - `item:read:all` - View any user's items
  - `audit:read` - View audit logs

### 3. Admin
- **Description**: Full user and content management capabilities
- **Capabilities**:
  - Create, update, ban, and delete users
  - Manage all lists and items
  - Restore soft-deleted data
  - Assign user and moderator roles
- **Permissions**:
  - `user:read`, `user:create`, `user:update`, `user:ban`
  - `list:read:all`, `list:update:all`, `list:delete:all`
  - `item:read:all`, `item:update:all`, `item:delete:all`
  - `data:restore` - Restore soft-deleted data
  - `audit:read`, `audit:export`
  - `config:read` - View system configuration

### 4. Super Admin
- **Description**: Full system access with all permissions
- **Capabilities**: Everything an Admin can do, plus:
  - Assign admin and super_admin roles
  - Permanently delete data (purge)
  - Modify system configuration
  - Manage all system aspects
- **Permissions**: ALL (19 total permissions)

## Permission System

### Available Permissions

#### User Management
- `user:read` - View user details
- `user:create` - Create new users
- `user:update` - Update user information
- `user:delete` - Delete users
- `user:ban` - Ban/unban users

#### Role Management
- `role:assign` - Assign roles to users
- `role:revoke` - Revoke roles from users

#### Content Management - Lists
- `list:read:all` - View any user's lists
- `list:update:all` - Edit any user's lists
- `list:delete:all` - Delete any user's lists

#### Content Management - Items
- `item:read:all` - View any user's items
- `item:update:all` - Edit any user's items
- `item:delete:all` - Delete any user's items

#### Data Recovery
- `data:restore` - Restore soft-deleted data
- `data:purge` - Permanently delete data

#### System Configuration
- `config:read` - View system configuration
- `config:update` - Modify system configuration

#### Audit & Monitoring
- `audit:read` - View audit logs
- `audit:export` - Export audit data

## Admin Endpoints

### User Management (`/api/admin/users`)

#### List Users
```http
GET /api/admin/users
```
**Permission Required**: `user:read`

**Query Parameters**:
- `skip` (int): Pagination offset (default: 0)
- `limit` (int): Results per page (default: 100, max: 1000)
- `search` (string): Search by name or email
- `role` (string): Filter by role
- `include_deleted` (bool): Include soft-deleted users

**Response**:
```json
{
  "users": [
    {
      "id": "uuid",
      "name": "User Name",
      "email": "user@example.com",
      "role": "admin",
      "status": "active",
      "created_at": "2026-12-12T10:00:00Z",
      "updated_at": "2026-12-12T10:00:00Z",
      "deleted_at": null
    }
  ],
  "total": 10,
  "skip": 0,
  "limit": 100
}
```

#### Get User Details
```http
GET /api/admin/users/{user_id}
```
**Permission Required**: `user:read`

#### Update User Role
```http
PUT /api/admin/users/{user_id}/role
```
**Permission Required**: `role:assign`

**Request Body**:
```json
{
  "role": "admin"
}
```

**Role Assignment Rules**:
- Super admins can assign any role
- Admins can assign: `user`, `moderator` (not `admin` or `super_admin`)
- Cannot change your own role

#### Ban User
```http
POST /api/admin/users/{user_id}/ban
```
**Permission Required**: `user:ban`

**Request Body** (optional):
```json
{
  "reason": "Violation of terms"
}
```

#### Unban User
```http
POST /api/admin/users/{user_id}/unban
```
**Permission Required**: `user:ban`

#### Delete User (Soft Delete)
```http
DELETE /api/admin/users/{user_id}
```
**Permission Required**: `user:delete`

### Data Recovery (`/api/admin/recovery`)

#### List Deleted Resources
```http
GET /api/admin/recovery/users
GET /api/admin/recovery/lists
GET /api/admin/recovery/items
```
**Permission Required**: `data:restore`

**Query Parameters**:
- `skip` (int): Pagination offset
- `limit` (int): Results per page

#### Restore Resources
```http
POST /api/admin/recovery/users/{user_id}/restore
POST /api/admin/recovery/lists/{list_id}/restore
POST /api/admin/recovery/items/{item_id}/restore
```
**Permission Required**: `data:restore`

#### Permanent Delete (Purge)
```http
DELETE /api/admin/recovery/users/{user_id}/permanent
DELETE /api/admin/recovery/lists/{list_id}/permanent
DELETE /api/admin/recovery/items/{item_id}/permanent
```
**Permission Required**: `data:purge`

**Warning**: This action cannot be undone!

### System Configuration (`/api/admin/config`)

#### Get System Config
```http
GET /api/admin/config
```
**Permission Required**: `config:read`

**Response**:
```json
{
  "maintenance_mode": false,
  "registration_enabled": true,
  "max_lists_per_user": 100,
  "max_items_per_list": 1000
}
```

#### Update System Config
```http
PUT /api/admin/config
```
**Permission Required**: `config:update`

**Request Body**:
```json
{
  "maintenance_mode": false,
  "registration_enabled": true,
  "max_lists_per_user": 150,
  "max_items_per_list": 2000
}
```

## Database Schema Changes

### Users Table
Added two new columns:
- `role` (VARCHAR(20), NOT NULL, DEFAULT 'user', INDEXED)
- `permissions` (TEXT, NULLABLE) - For custom permission overrides

### Migration
Migration file: `dbe32f110bf0_add_role_and_permissions_to_users.py`

To apply:
```bash
alembic upgrade head
```

## Setup Instructions

### 1. Apply Database Migration
```bash
alembic upgrade head
```

### 2. Create First Super Admin
```bash
python -m app.scripts.create_super_admin
```

This interactive script will prompt for:
- Admin name
- Admin email
- Password (min 8 characters)
- Password confirmation

### 3. Test Admin Endpoints
```bash
python test_admin.py
```

## Code Structure

```
app/
├── core/
│   ├── roles.py           # Role/Permission enums, mapping, helper functions
│   └── permissions.py     # FastAPI dependencies for permission checks
├── services/
│   ├── admin_service.py         # User management operations
│   └── data_recovery_service.py # Data recovery operations
├── routers/
│   ├── admin/
│   │   ├── users.py            # User management endpoints
│   │   ├── data_recovery.py    # Data recovery endpoints
│   │   └── config.py           # System config endpoints
│   └── auth.py                 # Updated with role in responses
├── schemas/
│   ├── admin.py               # Admin-specific schemas
│   └── auth.py                # Updated with role field
├── scripts/
│   └── create_super_admin.py  # Admin user creation script
└── models/
    └── user.py                 # Updated with role and permissions fields
```

## Security Considerations

### Permission Checks
- All admin endpoints use `require_permission` dependency
- Checks happen before route handler execution
- Returns 403 Forbidden if user lacks permission
- Returns 401 Unauthorized if not authenticated

### Self-Modification Prevention
- Users cannot change their own role
- Users cannot ban themselves
- Users cannot delete themselves

### Role Assignment Restrictions
- Admins cannot create other admins or super admins
- Only super admins can assign admin/super_admin roles
- Prevents privilege escalation

### Soft Delete Strategy
- All deletions are soft by default
- Data can be recovered by admins with `data:restore` permission
- Permanent deletion requires `data:purge` permission (super admins only)

## Testing

### Test Coverage
✅ User registration and authentication  
✅ Permission-based access control  
✅ Role information in API responses  
✅ Admin user management endpoints  
✅ Data recovery endpoints  
✅ System configuration endpoints  

### Test Users Created
- Regular User: `user@test.com` / `password123`
- Super Admin: `admin@iblist.com` / `admin123`
- Regular Admin: `admin2@iblist.com` / `admin123`

## API Documentation

When running in development mode, full API documentation is available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

Admin endpoints are grouped under:
- `admin-users` - User management
- `admin-recovery` - Data recovery
- `admin-config` - System configuration

## Future Enhancements

### Planned Features
1. **Audit Logging**: Track all admin actions
2. **Custom Permissions**: Per-user permission overrides
3. **Role Templates**: Predefined permission sets
4. **System Statistics**: Dashboard with analytics
5. **Persistent Config**: Store system config in database
6. **Email Notifications**: Alert on admin actions
7. **IP Whitelisting**: Restrict admin access by IP
8. **2FA for Admins**: Additional security for privileged accounts

### Configuration Storage
Currently, system configuration is hardcoded. Future versions will implement:
- Database storage for config
- Config file support (YAML/JSON)
- Environment variable overrides
- Real-time config updates without restart

## Troubleshooting

### Cannot Access Admin Endpoints
1. Verify you're logged in as an admin user
2. Check your user's role: `GET /api/auth/me`
3. Ensure the role has the required permission

### Cannot Create Super Admin
1. Check database connection
2. Verify alembic migrations are applied: `alembic current`
3. Ensure no user exists with the same email

### 403 Forbidden on Admin Endpoints
- Your user lacks the required permission
- Regular users cannot access admin endpoints
- Admins have limited permissions compared to super admins

### 500 Internal Server Error
- Check server logs for detailed error
- Verify database schema matches models
- Ensure all migrations are applied

## Support

For issues or questions:
1. Check server logs: `uvicorn app.main:app --reload --log-level debug`
2. Review test results: `python test_admin.py`
3. Verify database schema: `alembic current`
4. Check permission definitions in `app/core/roles.py`
