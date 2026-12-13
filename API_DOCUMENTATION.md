# IBList API Documentation

**Version:** 1.0  
**Base URL:** `http://localhost:8000` (Development)  
**Last Updated:** December 12, 2026

---

## Table of Contents

1. [Authentication & Authorization](#authentication--authorization)
2. [Health Check Endpoints](#health-check-endpoints)
3. [Authentication Endpoints](#authentication-endpoints)
4. [Todo Lists Endpoints](#todo-lists-endpoints)
5. [Todo Items Endpoints](#todo-items-endpoints)
6. [Admin - User Management](#admin---user-management)
7. [Admin - Statistics](#admin---statistics)
8. [Admin - Data Recovery](#admin---data-recovery)
9. [Admin - System Configuration](#admin---system-configuration)
10. [Error Responses](#error-responses)
11. [Rate Limiting](#rate-limiting)

---

## Authentication & Authorization

### Authentication Method
- **Type:** Cookie-based authentication
- **Cookies Used:**
  - `access_token` - HttpOnly cookie (15 minutes expiry)
  - `refresh_token` - HttpOnly cookie (7 days expiry)

### How to Authenticate
1. Call `POST /api/auth/login` with credentials
2. Server sets HttpOnly cookies automatically
3. All subsequent requests include cookies automatically
4. Frontend should handle 401 responses by calling `/api/auth/refresh`

### User Roles
- `user` - Regular user (default)
- `moderator` - Can moderate content
- `admin` - Can manage users and system
- `super_admin` - Full system access

### Permissions
- **user:read** - View user data
- **user:ban** - Ban/unban users
- **user:delete** - Delete users
- **role:assign** - Change user roles
- **data:restore** - Restore deleted data
- **data:purge** - Permanently delete data
- **config:read** - View system configuration
- **config:update** - Update system configuration

---

## Health Check Endpoints

### 1. Basic Health Check

**Endpoint:** `GET /health`  
**Authentication:** None  
**Description:** Check if the API is running

**Response:** `200 OK`
```json
{
  "status": "healthy"
}
```

---

### 2. Database Health Check

**Endpoint:** `GET /health/db`  
**Authentication:** None  
**Description:** Check database connectivity

**Response:** `200 OK`
```json
{
  "status": "healthy",
  "database": "connected"
}
```

**Error Response:** `503 Service Unavailable`
```json
{
  "detail": "Database connection failed"
}
```

---

## Authentication Endpoints

### 1. Register New User

**Endpoint:** `POST /api/auth/register`  
**Authentication:** None  
**Rate Limit:** 5 requests/minute  
**Description:** Create a new user account and send verification email

**Request Body:**
```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "SecurePass123"
}
```

**Validation Rules:**
- `name`: Required, string
- `email`: Required, valid email format
- `password`: Required, minimum 8 characters

**Response:** `201 Created`
```json
{
  "message": "Registration successful. Please check your email to verify your account."
}
```

**Error Responses:**
- `400 Bad Request` - Email already registered
- `409 Conflict` - Concurrent registration with same email
- `422 Unprocessable Entity` - Validation errors

---

### 2. Login

**Endpoint:** `POST /api/auth/login`  
**Authentication:** None  
**Rate Limit:** 10 requests/minute  
**Description:** Login with email and password, receive auth cookies

**Request Body:**
```json
{
  "email": "john@example.com",
  "password": "SecurePass123"
}
```

**Response:** `200 OK`
```json
{
  "token_type": "cookie",
  "user_id": "123e4567-e89b-12d3-a456-426614174000",
  "email": "john@example.com",
  "name": "John Doe",
  "role": "user",
  "email_verified": true
}
```

**Cookies Set:**
- `access_token` - HttpOnly, 15 min expiry
- `refresh_token` - HttpOnly, 7 days expiry

**Error Responses:**
- `401 Unauthorized` - Invalid email or password
- `403 Forbidden` - Account suspended OR email not verified

---

### 3. Logout

**Endpoint:** `POST /api/auth/logout`  
**Authentication:** Optional (works with expired access token if refresh token is valid)  
**Description:** Clear auth cookies and revoke all sessions

**Request Body:** None

**Response:** `200 OK`
```json
{
  "message": "Logged out successfully"
}
```

**Notes:**
- Revokes ALL sessions by updating `password_changed_at` timestamp
- Clears both access and refresh token cookies

---

### 4. Get Current User

**Endpoint:** `GET /api/auth/me`  
**Authentication:** Required  
**Description:** Get information about the currently authenticated user

**Response:** `200 OK`
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "name": "John Doe",
  "email": "john@example.com",
  "status": "active",
  "role": "user",
  "email_verified": true
}
```

**Error Responses:**
- `401 Unauthorized` - Not authenticated or token expired

---

### 5. Refresh Access Token

**Endpoint:** `POST /api/auth/refresh`  
**Authentication:** Requires valid refresh token cookie  
**Description:** Silently renew access token using refresh token (sliding window)

**Request Body:** None

**Response:** `200 OK`
```json
{
  "message": "Token refreshed"
}
```

**Cookies Updated:**
- `access_token` - New token issued
- `refresh_token` - Rotated (new token issued)

**Error Responses:**
- `401 Unauthorized` - Refresh token missing, expired, or invalid
- `403 Forbidden` - Account suspended

**Notes:**
- Frontend should call this automatically on 401 responses
- Token rotation prevents session fixation attacks

---

### 6. Change Password

**Endpoint:** `POST /api/auth/change-password`  
**Authentication:** Required  
**Description:** Change password for authenticated user (requires current password)

**Request Body:**
```json
{
  "current_password": "OldPass123",
  "new_password": "NewSecurePass456"
}
```

**Validation:**
- `new_password`: Minimum 8 characters

**Response:** `200 OK`
```json
{
  "message": "Password changed successfully"
}
```

**Error Responses:**
- `400 Bad Request` - Current password is incorrect
- `401 Unauthorized` - Not authenticated
- `422 Unprocessable Entity` - Password validation failed

---

### 7. Verify Email

**Endpoint:** `POST /api/auth/verify-email`  
**Authentication:** None  
**Description:** Verify email address using token from verification email

**Request Body:**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response:** `200 OK`
```json
{
  "message": "Email verified successfully. You can now log in."
}
```

**Error Responses:**
- `400 Bad Request` - Invalid or expired verification token

**Notes:**
- Token expires after 24 hours
- Token is single-use (deleted after verification)

---

### 8. Resend Verification Email

**Endpoint:** `POST /api/auth/resend-verification`  
**Authentication:** None  
**Rate Limit:** 3 requests/minute  
**Description:** Request a new verification email

**Request Body:**
```json
{
  "email": "john@example.com"
}
```

**Response:** `200 OK` (always, to prevent email enumeration)
```json
{
  "message": "If that email is registered and unverified, a new verification link has been sent."
}
```

**Notes:**
- Returns 200 even if email doesn't exist (security measure)
- Only sends email if account exists and is unverified

---

### 9. Forgot Password

**Endpoint:** `POST /api/auth/forgot-password`  
**Authentication:** None  
**Rate Limit:** 3 requests/minute  
**Description:** Request password reset email

**Request Body:**
```json
{
  "email": "john@example.com"
}
```

**Response:** `200 OK` (always, to prevent email enumeration)
```json
{
  "message": "If that email is registered, a password reset link has been sent."
}
```

**Notes:**
- Returns 200 even if email doesn't exist (security measure)
- Reset token expires after configured time (default: 1 hour)

---

### 10. Reset Password

**Endpoint:** `POST /api/auth/reset-password`  
**Authentication:** None  
**Description:** Reset password using token from reset email

**Request Body:**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "new_password": "NewSecurePass789"
}
```

**Validation:**
- `new_password`: Minimum 8 characters

**Response:** `200 OK`
```json
{
  "message": "Password reset successfully. You can now log in with your new password."
}
```

**Error Responses:**
- `400 Bad Request` - Invalid or expired reset token
- `422 Unprocessable Entity` - Password validation failed

---

## Todo Lists Endpoints

### 1. Create Todo List

**Endpoint:** `POST /api/lists`  
**Authentication:** Required  
**Description:** Create a new todo list

**Request Body:**
```json
{
  "name": "My Shopping List"
}
```

**Validation:**
- `name`: Required, 1-200 characters

**Response:** `201 Created`
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "My Shopping List",
  "open_items_count": 0,
  "created_at": "2026-12-12T10:30:00Z",
  "updated_at": "2026-12-12T10:30:00Z"
}
```

---

### 2. Get All Todo Lists

**Endpoint:** `GET /api/lists`  
**Authentication:** Required  
**Description:** Get all todo lists for the current user with pagination

**Query Parameters:**
- `skip` (optional): Number of records to skip (default: 0, min: 0)
- `limit` (optional): Max records to return (default: 100, min: 1, max: 1000)

**Example:** `GET /api/lists?skip=0&limit=20`

**Response:** `200 OK`
```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "My Shopping List",
    "open_items_count": 5,
    "created_at": "2026-12-12T10:30:00Z",
    "updated_at": "2026-12-12T10:30:00Z"
  },
  {
    "id": "660e8400-e29b-41d4-a716-446655440001",
    "name": "Work Tasks",
    "open_items_count": 12,
    "created_at": "2026-12-11T08:15:00Z",
    "updated_at": "2026-12-12T14:20:00Z"
  }
]
```

---

### 3. Get Single Todo List with Items

**Endpoint:** `GET /api/lists/{list_id}`  
**Authentication:** Required  
**Description:** Get detailed information about a specific list including all items

**Path Parameters:**
- `list_id`: UUID of the todo list

**Example:** `GET /api/lists/550e8400-e29b-41d4-a716-446655440000`

**Response:** `200 OK`
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "My Shopping List",
  "open_items_count": 5,
  "created_at": "2026-12-12T10:30:00Z",
  "updated_at": "2026-12-12T10:30:00Z",
  "items": [
    {
      "id": "770e8400-e29b-41d4-a716-446655440002",
      "text": "Buy milk",
      "is_done": false,
      "position": 0,
      "due_date": "2026-12-13T18:00:00Z",
      "created_at": "2026-12-12T10:35:00Z",
      "updated_at": "2026-12-12T10:35:00Z"
    }
  ]
}
```

**Error Responses:**
- `404 Not Found` - List not found or no access permission

---

### 4. Update Todo List

**Endpoint:** `PUT /api/lists/{list_id}`  
**Authentication:** Required  
**Description:** Update a todo list's name

**Path Parameters:**
- `list_id`: UUID of the todo list

**Request Body:**
```json
{
  "name": "Updated Shopping List"
}
```

**Response:** `200 OK`
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "Updated Shopping List",
  "open_items_count": 5,
  "created_at": "2026-12-12T10:30:00Z",
  "updated_at": "2026-12-12T15:45:00Z"
}
```

**Error Responses:**
- `404 Not Found` - List not found or no access permission

---

### 5. Delete Todo List

**Endpoint:** `DELETE /api/lists/{list_id}`  
**Authentication:** Required  
**Description:** Soft delete a todo list and all its items

**Path Parameters:**
- `list_id`: UUID of the todo list

**Response:** `200 OK`
```json
{
  "message": "List deleted successfully",
  "deleted_list_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Error Responses:**
- `404 Not Found` - List not found or no access permission

**Notes:**
- This is a soft delete (can be restored by admins)
- All items in the list are also soft deleted

---

## Todo Items Endpoints

### 1. Create Todo Item

**Endpoint:** `POST /api/lists/{list_id}/items`  
**Authentication:** Required  
**Description:** Create a new todo item in a specific list

**Path Parameters:**
- `list_id`: UUID of the todo list

**Request Body:**
```json
{
  "text": "Buy milk and bread",
  "position": 0,
  "due_date": "2026-12-13T18:00:00Z"
}
```

**Field Details:**
- `text`: Required, 1-1000 characters
- `position`: Optional, integer (defaults to end of list)
- `due_date`: Optional, ISO 8601 datetime string with timezone

**Response:** `201 Created`
```json
{
  "id": "770e8400-e29b-41d4-a716-446655440002",
  "text": "Buy milk and bread",
  "is_done": false,
  "position": 0,
  "due_date": "2026-12-13T18:00:00Z",
  "created_at": "2026-12-12T10:35:00Z",
  "updated_at": "2026-12-12T10:35:00Z"
}
```

**Error Responses:**
- `404 Not Found` - List not found or no access permission

---

### 2. Get All Items in List

**Endpoint:** `GET /api/lists/{list_id}/items`  
**Authentication:** Required  
**Description:** Get all todo items in a specific list with counts

**Path Parameters:**
- `list_id`: UUID of the todo list

**Query Parameters:**
- `include_done` (optional): Include completed items (default: true)
- `skip` (optional): Pagination offset (default: 0)
- `limit` (optional): Max results (default: 1000, max: 1000)

**Example:** `GET /api/lists/550e8400-e29b-41d4-a716-446655440000/items?include_done=true`

**Response:** `200 OK`
```json
{
  "items": [
    {
      "id": "770e8400-e29b-41d4-a716-446655440002",
      "text": "Buy milk",
      "is_done": false,
      "position": 0,
      "due_date": "2026-12-13T18:00:00Z",
      "created_at": "2026-12-12T10:35:00Z",
      "updated_at": "2026-12-12T10:35:00Z"
    },
    {
      "id": "880e8400-e29b-41d4-a716-446655440003",
      "text": "Buy eggs",
      "is_done": true,
      "position": 1,
      "due_date": null,
      "created_at": "2026-12-12T10:40:00Z",
      "updated_at": "2026-12-12T14:20:00Z"
    }
  ],
  "total_count": 10,
  "done_count": 3,
  "pending_count": 7
}
```

**Error Responses:**
- `404 Not Found` - List not found or no access permission

---

### 3. Get Single Todo Item

**Endpoint:** `GET /api/lists/{list_id}/items/{item_id}`  
**Authentication:** Required  
**Description:** Get a specific todo item by ID

**Path Parameters:**
- `list_id`: UUID of the todo list
- `item_id`: UUID of the todo item

**Response:** `200 OK`
```json
{
  "id": "770e8400-e29b-41d4-a716-446655440002",
  "text": "Buy milk",
  "is_done": false,
  "position": 0,
  "due_date": "2026-12-13T18:00:00Z",
  "created_at": "2026-12-12T10:35:00Z",
  "updated_at": "2026-12-12T10:35:00Z"
}
```

**Error Responses:**
- `404 Not Found` - Item not found or no access permission

---

### 4. Update Todo Item

**Endpoint:** `PUT /api/lists/{list_id}/items/{item_id}`  
**Authentication:** Required  
**Description:** Update an existing todo item (text, completion status, position, due date)

**Path Parameters:**
- `list_id`: UUID of the todo list
- `item_id`: UUID of the todo item

**Request Body:** (all fields optional)
```json
{
  "text": "Buy milk, bread, and eggs",
  "is_done": false,
  "position": 2,
  "due_date": "2026-12-14T10:00:00Z"
}
```

**To Remove Due Date:**
```json
{
  "due_date": null
}
```

**Response:** `200 OK`
```json
{
  "id": "770e8400-e29b-41d4-a716-446655440002",
  "text": "Buy milk, bread, and eggs",
  "is_done": false,
  "position": 2,
  "due_date": "2026-12-14T10:00:00Z",
  "created_at": "2026-12-12T10:35:00Z",
  "updated_at": "2026-12-12T16:20:00Z"
}
```

**Error Responses:**
- `404 Not Found` - Item not found or no access permission

---

### 5. Toggle Item Completion

**Endpoint:** `PATCH /api/lists/{list_id}/items/{item_id}/toggle`  
**Authentication:** Required  
**Description:** Toggle an item's completion status (convenience endpoint)

**Path Parameters:**
- `list_id`: UUID of the todo list
- `item_id`: UUID of the todo item

**Request Body:**
```json
{
  "is_done": true
}
```

**Response:** `200 OK`
```json
{
  "id": "770e8400-e29b-41d4-a716-446655440002",
  "text": "Buy milk",
  "is_done": true,
  "position": 0,
  "due_date": "2026-12-13T18:00:00Z",
  "created_at": "2026-12-12T10:35:00Z",
  "updated_at": "2026-12-12T16:25:00Z"
}
```

**Error Responses:**
- `404 Not Found` - Item not found or no access permission

---

### 6. Reorder Items

**Endpoint:** `POST /api/lists/{list_id}/items/reorder`  
**Authentication:** Required  
**Description:** Reorder all items in a list by providing new order

**Path Parameters:**
- `list_id`: UUID of the todo list

**Request Body:**
```json
{
  "item_ids": [
    "880e8400-e29b-41d4-a716-446655440003",
    "770e8400-e29b-41d4-a716-446655440002",
    "990e8400-e29b-41d4-a716-446655440004"
  ]
}
```

**Response:** `200 OK`
```json
{
  "items": [
    {
      "id": "880e8400-e29b-41d4-a716-446655440003",
      "text": "Buy eggs",
      "is_done": false,
      "position": 0,
      "due_date": null,
      "created_at": "2026-12-12T10:40:00Z",
      "updated_at": "2026-12-12T16:30:00Z"
    },
    {
      "id": "770e8400-e29b-41d4-a716-446655440002",
      "text": "Buy milk",
      "is_done": false,
      "position": 1,
      "due_date": "2026-12-13T18:00:00Z",
      "created_at": "2026-12-12T10:35:00Z",
      "updated_at": "2026-12-12T16:30:00Z"
    }
  ],
  "total_count": 3,
  "done_count": 0,
  "pending_count": 3
}
```

**Error Responses:**
- `404 Not Found` - List not found, invalid items, or no access permission

**Notes:**
- Must provide ALL item IDs in the list
- Items not included will remain unchanged

---

### 7. Delete Todo Item

**Endpoint:** `DELETE /api/lists/{list_id}/items/{item_id}`  
**Authentication:** Required  
**Description:** Soft delete a todo item

**Path Parameters:**
- `list_id`: UUID of the todo list
- `item_id`: UUID of the todo item

**Response:** `200 OK`
```json
{
  "message": "Item deleted successfully",
  "deleted_item_id": "770e8400-e29b-41d4-a716-446655440002"
}
```

**Error Responses:**
- `404 Not Found` - Item not found or no access permission

**Notes:**
- This is a soft delete (can be restored by admins)

---

## Admin - User Management

**Note:** All admin endpoints require appropriate permissions

### 1. List Users

**Endpoint:** `GET /api/admin/users`  
**Authentication:** Required  
**Permission:** `user:read`  
**Description:** List all users with filtering and pagination

**Query Parameters:**
- `skip` (optional): Pagination offset (default: 0, min: 0)
- `limit` (optional): Max results (default: 100, min: 1, max: 1000)
- `search` (optional): Search by name or email
- `role` (optional): Filter by role (user, moderator, admin, super_admin)
- `include_deleted` (optional): Include soft-deleted users (default: false)

**Example:** `GET /api/admin/users?search=john&role=admin&skip=0&limit=50`

**Response:** `200 OK`
```json
{
  "users": [
    {
      "id": "123e4567-e89b-12d3-a456-426614174000",
      "name": "John Admin",
      "email": "john@admin.com",
      "role": "admin",
      "status": "active",
      "email_verified": true,
      "created_at": "2026-11-01T10:00:00Z",
      "updated_at": "2026-12-12T14:30:00Z",
      "deleted_at": null
    }
  ],
  "total": 1,
  "skip": 0,
  "limit": 50
}
```

---

### 2. Get User Details

**Endpoint:** `GET /api/admin/users/{user_id}`  
**Authentication:** Required  
**Permission:** `user:read`  
**Description:** Get detailed information about a specific user

**Path Parameters:**
- `user_id`: UUID of the user

**Query Parameters:**
- `include_deleted` (optional): Include soft-deleted users (default: false)

**Response:** `200 OK`
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "name": "John Doe",
  "email": "john@example.com",
  "role": "user",
  "status": "active",
  "email_verified": true,
  "created_at": "2026-11-01T10:00:00Z",
  "updated_at": "2026-12-12T14:30:00Z",
  "deleted_at": null
}
```

**Error Responses:**
- `404 Not Found` - User not found
- `403 Forbidden` - Insufficient permissions

---

### 3. Update User Role

**Endpoint:** `PUT /api/admin/users/{user_id}/role`  
**Authentication:** Required  
**Permission:** `role:assign`  
**Description:** Change a user's role

**Path Parameters:**
- `user_id`: UUID of the user

**Request Body:**
```json
{
  "role": "admin"
}
```

**Valid Roles:**
- `user`
- `moderator`
- `admin`
- `super_admin`

**Role Assignment Rules:**
- **Super admins** can assign any role
- **Admins** can assign: user, moderator (NOT admin or super_admin)
- **Moderators and users** cannot assign roles
- Cannot change your own role

**Response:** `200 OK`
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "name": "John Doe",
  "email": "john@example.com",
  "role": "admin",
  "status": "active",
  "email_verified": true,
  "created_at": "2026-11-01T10:00:00Z",
  "updated_at": "2026-12-12T16:45:00Z",
  "deleted_at": null
}
```

**Error Responses:**
- `400 Bad Request` - Attempting to change own role
- `403 Forbidden` - Insufficient permissions for role assignment
- `404 Not Found` - User not found

---

### 4. Ban User

**Endpoint:** `POST /api/admin/users/{user_id}/ban`  
**Authentication:** Required  
**Permission:** `user:ban`  
**Description:** Ban a user (set status to 'banned')

**Path Parameters:**
- `user_id`: UUID of the user

**Request Body:** (optional)
```json
{
  "reason": "Violation of terms of service"
}
```

**Response:** `200 OK`
```json
{
  "success": true,
  "message": "User john@example.com has been banned",
  "user": {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "name": "John Doe",
    "email": "john@example.com",
    "role": "user",
    "status": "banned",
    "email_verified": true,
    "created_at": "2026-11-01T10:00:00Z",
    "updated_at": "2026-12-12T17:00:00Z",
    "deleted_at": null
  }
}
```

**Error Responses:**
- `400 Bad Request` - Attempting to ban yourself
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - User not found

**Notes:**
- Banned users cannot log in
- All active sessions are invalidated

---

### 5. Unban User

**Endpoint:** `POST /api/admin/users/{user_id}/unban`  
**Authentication:** Required  
**Permission:** `user:ban`  
**Description:** Unban a user (set status back to 'active')

**Path Parameters:**
- `user_id`: UUID of the user

**Request Body:** None

**Response:** `200 OK`
```json
{
  "success": true,
  "message": "User john@example.com has been unbanned",
  "user": {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "name": "John Doe",
    "email": "john@example.com",
    "role": "user",
    "status": "active",
    "email_verified": true,
    "created_at": "2026-11-01T10:00:00Z",
    "updated_at": "2026-12-12T17:05:00Z",
    "deleted_at": null
  }
}
```

---

### 6. Delete User

**Endpoint:** `DELETE /api/admin/users/{user_id}`  
**Authentication:** Required  
**Permission:** `user:delete`  
**Description:** Soft delete a user

**Path Parameters:**
- `user_id`: UUID of the user

**Response:** `200 OK`
```json
{
  "success": true,
  "message": "User john@example.com has been deleted",
  "user": {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "name": "John Doe",
    "email": "john@example.com",
    "role": "user",
    "status": "active",
    "email_verified": true,
    "created_at": "2026-11-01T10:00:00Z",
    "updated_at": "2026-12-12T17:10:00Z",
    "deleted_at": "2026-12-12T17:10:00Z"
  }
}
```

**Error Responses:**
- `400 Bad Request` - Attempting to delete yourself
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - User not found

**Notes:**
- This is a soft delete (user can be restored)
- Use data recovery endpoints to restore or permanently delete

---

## Admin - Statistics

### 1. Get System Statistics

**Endpoint:** `GET /api/admin/stats/system`  
**Authentication:** Required  
**Permission:** `user:read`  
**Description:** Get system-wide statistics

**Response:** `200 OK`
```json
{
  "total_users": 1250,
  "verified_users": 1180,
  "unverified_users": 70,
  "banned_users": 15,
  "deleted_users": 8,
  "total_lists": 3420,
  "total_items": 18750,
  "completed_items": 12340,
  "pending_items": 6410,
  "items_with_due_date": 4520,
  "overdue_items": 890
}
```

**Field Descriptions:**
- `total_users`: All users (including deleted)
- `verified_users`: Users who verified their email
- `unverified_users`: Users who haven't verified email
- `banned_users`: Currently banned users
- `deleted_users`: Soft-deleted users
- `total_lists`: Total active todo lists
- `total_items`: Total active todo items
- `completed_items`: Items marked as done
- `pending_items`: Items not done
- `items_with_due_date`: Items that have a due date
- `overdue_items`: Uncompleted items past their due date

---

### 2. Get User Role Statistics

**Endpoint:** `GET /api/admin/stats/users`  
**Authentication:** Required  
**Permission:** `user:read`  
**Description:** Get breakdown of users by role

**Response:** `200 OK`
```json
{
  "super_admins": 2,
  "admins": 8,
  "moderators": 15,
  "users": 1225
}
```

**Notes:**
- Counts only active (non-deleted) users

---

## Admin - Data Recovery

### 1. List Deleted Users

**Endpoint:** `GET /api/admin/recovery/users`  
**Authentication:** Required  
**Permission:** `data:restore`  
**Description:** List all soft-deleted users

**Query Parameters:**
- `skip` (optional): Pagination offset (default: 0)
- `limit` (optional): Max results (default: 100, max: 1000)

**Response:** `200 OK`
```json
{
  "users": [
    {
      "id": "123e4567-e89b-12d3-a456-426614174000",
      "name": "Deleted User",
      "email": "deleted@example.com",
      "role": "user",
      "status": "active",
      "deleted_at": "2026-12-10T15:30:00Z"
    }
  ],
  "total": 1,
  "skip": 0,
  "limit": 100
}
```

---

### 2. List Deleted Lists

**Endpoint:** `GET /api/admin/recovery/lists`  
**Authentication:** Required  
**Permission:** `data:restore`  
**Description:** List all soft-deleted todo lists

**Query Parameters:**
- `skip` (optional): Pagination offset (default: 0)
- `limit` (optional): Max results (default: 100, max: 1000)

**Response:** `200 OK`
```json
{
  "lists": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "name": "Deleted Shopping List",
      "user_id": "123e4567-e89b-12d3-a456-426614174000",
      "deleted_at": "2026-12-11T10:00:00Z"
    }
  ],
  "total": 1,
  "skip": 0,
  "limit": 100
}
```

---

### 3. List Deleted Items

**Endpoint:** `GET /api/admin/recovery/items`  
**Authentication:** Required  
**Permission:** `data:restore`  
**Description:** List all soft-deleted todo items

**Query Parameters:**
- `skip` (optional): Pagination offset (default: 0)
- `limit` (optional): Max results (default: 100, max: 1000)

**Response:** `200 OK`
```json
{
  "items": [
    {
      "id": "770e8400-e29b-41d4-a716-446655440002",
      "text": "Deleted item",
      "list_id": "550e8400-e29b-41d4-a716-446655440000",
      "deleted_at": "2026-12-11T14:00:00Z"
    }
  ],
  "total": 1,
  "skip": 0,
  "limit": 100
}
```

---

### 4. Restore User

**Endpoint:** `POST /api/admin/recovery/users/{user_id}/restore`  
**Authentication:** Required  
**Permission:** `data:restore`  
**Description:** Restore a soft-deleted user

**Path Parameters:**
- `user_id`: UUID of the deleted user

**Response:** `200 OK`
```json
{
  "success": true,
  "message": "User deleted@example.com has been restored",
  "resource_type": "user",
  "resource_id": "123e4567-e89b-12d3-a456-426614174000"
}
```

**Error Responses:**
- `404 Not Found` - Deleted user not found

---

### 5. Restore List

**Endpoint:** `POST /api/admin/recovery/lists/{list_id}/restore`  
**Authentication:** Required  
**Permission:** `data:restore`  
**Description:** Restore a soft-deleted todo list

**Path Parameters:**
- `list_id`: UUID of the deleted list

**Response:** `200 OK`
```json
{
  "success": true,
  "message": "List 'Deleted Shopping List' has been restored",
  "resource_type": "list",
  "resource_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

---

### 6. Restore Item

**Endpoint:** `POST /api/admin/recovery/items/{item_id}/restore`  
**Authentication:** Required  
**Permission:** `data:restore`  
**Description:** Restore a soft-deleted todo item

**Path Parameters:**
- `item_id`: UUID of the deleted item

**Response:** `200 OK`
```json
{
  "success": true,
  "message": "Item 'Deleted item' has been restored",
  "resource_type": "item",
  "resource_id": "770e8400-e29b-41d4-a716-446655440002"
}
```

---

### 7. Permanently Delete User

**Endpoint:** `DELETE /api/admin/recovery/users/{user_id}/permanent`  
**Authentication:** Required  
**Permission:** `data:purge`  
**Description:** Permanently delete a user (hard delete - cannot be undone)

**Path Parameters:**
- `user_id`: UUID of the deleted user

**Response:** `200 OK`
```json
{
  "success": true,
  "message": "User 123e4567-e89b-12d3-a456-426614174000 has been permanently deleted",
  "resource_type": "user",
  "resource_id": "123e4567-e89b-12d3-a456-426614174000"
}
```

**Warning:** This action cannot be undone!

---

### 8. Permanently Delete List

**Endpoint:** `DELETE /api/admin/recovery/lists/{list_id}/permanent`  
**Authentication:** Required  
**Permission:** `data:purge`  
**Description:** Permanently delete a todo list (hard delete - cannot be undone)

**Path Parameters:**
- `list_id`: UUID of the deleted list

**Response:** `200 OK`
```json
{
  "success": true,
  "message": "List 550e8400-e29b-41d4-a716-446655440000 has been permanently deleted",
  "resource_type": "list",
  "resource_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

---

### 9. Permanently Delete Item

**Endpoint:** `DELETE /api/admin/recovery/items/{item_id}/permanent`  
**Authentication:** Required  
**Permission:** `data:purge`  
**Description:** Permanently delete a todo item (hard delete - cannot be undone)

**Path Parameters:**
- `item_id`: UUID of the deleted item

**Response:** `200 OK`
```json
{
  "success": true,
  "message": "Item 770e8400-e29b-41d4-a716-446655440002 has been permanently deleted",
  "resource_type": "item",
  "resource_id": "770e8400-e29b-41d4-a716-446655440002"
}
```

---

## Admin - System Configuration

### 1. Get System Configuration

**Endpoint:** `GET /api/admin/config`  
**Authentication:** Required  
**Permission:** `config:read`  
**Description:** Get current system configuration

**Response:** `200 OK`
```json
{
  "maintenance_mode": false,
  "registration_enabled": true,
  "max_lists_per_user": 100,
  "max_items_per_list": 1000
}
```

**Notes:**
- This is currently a placeholder with hardcoded defaults
- Configuration is not persisted yet

---

### 2. Update System Configuration

**Endpoint:** `PUT /api/admin/config`  
**Authentication:** Required  
**Permission:** `config:update`  
**Description:** Update system configuration

**Request Body:**
```json
{
  "maintenance_mode": false,
  "registration_enabled": true,
  "max_lists_per_user": 150,
  "max_items_per_list": 2000
}
```

**Response:** `501 Not Implemented`
```json
{
  "detail": "Configuration updates are not implemented; no changes were saved"
}
```

**Notes:**
- Configuration persistence is not yet implemented
- Endpoint returns 501 instead of silently accepting values it won't save

---

## Error Responses

### Standard Error Format

All error responses follow this format:

```json
{
  "detail": "Error message describing what went wrong"
}
```

### HTTP Status Codes

- `200 OK` - Request successful
- `201 Created` - Resource created successfully
- `400 Bad Request` - Invalid request data or business logic error
- `401 Unauthorized` - Not authenticated or token expired
- `403 Forbidden` - Authenticated but insufficient permissions
- `404 Not Found` - Resource not found
- `409 Conflict` - Resource conflict (e.g., duplicate email)
- `422 Unprocessable Entity` - Validation error
- `429 Too Many Requests` - Rate limit exceeded
- `500 Internal Server Error` - Server error
- `501 Not Implemented` - Feature not yet implemented
- `503 Service Unavailable` - Service temporarily unavailable

### Common Error Scenarios

#### Validation Errors (422)
```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "value is not a valid email address",
      "type": "value_error.email"
    },
    {
      "loc": ["body", "password"],
      "msg": "Password must be at least 8 characters",
      "type": "value_error"
    }
  ]
}
```

#### Authentication Errors (401)
```json
{
  "detail": "Session expired. Please sign in again."
}
```

#### Permission Errors (403)
```json
{
  "detail": "Insufficient permissions"
}
```

---

## Rate Limiting

Certain endpoints have rate limiting to prevent abuse:

### Rate Limited Endpoints

1. **Register** - `5 requests/minute`
2. **Login** - `10 requests/minute`
3. **Resend Verification** - `3 requests/minute`
4. **Forgot Password** - `3 requests/minute`

### Rate Limit Response

**Status:** `429 Too Many Requests`

```json
{
  "detail": "Rate limit exceeded. Please try again later."
}
```

### Headers

Rate limit information is included in response headers:
- `X-RateLimit-Limit`: Maximum requests allowed
- `X-RateLimit-Remaining`: Requests remaining in current window
- `X-RateLimit-Reset`: Time when limit resets (Unix timestamp)

---

## Notes for Frontend Developers

### Authentication Flow

1. **Login:**
   ```javascript
   // POST /api/auth/login
   const response = await fetch('/api/auth/login', {
     method: 'POST',
     credentials: 'include', // Important for cookies
     headers: { 'Content-Type': 'application/json' },
     body: JSON.stringify({ email, password })
   })
   ```

2. **Automatic Cookie Handling:**
   - Cookies are set automatically by the server
   - Include `credentials: 'include'` in all fetch requests
   - Tokens are HttpOnly (not accessible via JavaScript)

3. **Token Refresh:**
   - On 401 response, call `/api/auth/refresh`
   - If refresh succeeds, retry original request
   - If refresh fails, redirect to login

4. **Logout:**
   ```javascript
   await fetch('/api/auth/logout', {
     method: 'POST',
     credentials: 'include'
   })
   ```

### CORS Configuration

For cross-origin requests:
- Include `credentials: 'include'` in fetch options
- Server allows credentials from configured origins
- Cookies will be sent automatically

### Date Handling

- All dates are in ISO 8601 format with timezone
- Example: `2026-12-13T18:00:00Z`
- Use `new Date().toISOString()` to format dates
- Server stores dates in UTC

### UUID Format

All IDs are UUIDs (version 4):
- Format: `550e8400-e29b-41d4-a716-446655440000`
- Always use the full UUID string
- Do not abbreviate or modify

### Pagination

For paginated endpoints:
- Use `skip` and `limit` query parameters
- Default: `skip=0`, `limit=100`
- Maximum limit varies by endpoint

### Error Handling

```javascript
try {
  const response = await fetch('/api/lists', {
    credentials: 'include'
  })
  
  if (!response.ok) {
    const error = await response.json()
    throw new Error(error.detail)
  }
  
  const data = await response.json()
  // Handle success
} catch (error) {
  // Handle error
  console.error(error.message)
}
```

---

## Changelog

### Version 1.0 (December 12, 2026)
- Initial API documentation
- Complete authentication flow with email verification
- Todo lists and items CRUD operations
- Due date support for todo items
- Admin panel with user management
- Statistics and analytics endpoints
- Data recovery system
- Role-based access control

---

## Support

For questions or issues:
- **Backend Team:** Contact backend team lead
- **API Issues:** Report via issue tracker
- **Feature Requests:** Submit through project management system
