# IBList User Acceptance Testing (UAT) Scenarios

**Version:** 1.0  
**Last Updated:** December 12, 2026  
**Purpose:** Complete testing scenarios for QA team and design reference for UI/UX team

---

## Table of Contents

1. [Testing Overview](#testing-overview)
2. [Test Environment Setup](#test-environment-setup)
3. [User Registration & Authentication](#user-registration--authentication)
4. [Email Verification](#email-verification)
5. [Password Management](#password-management)
6. [Todo Lists Management](#todo-lists-management)
7. [Todo Items Management](#todo-items-management)
8. [Due Date Functionality](#due-date-functionality)
9. [Admin Dashboard](#admin-dashboard)
10. [User Management (Admin)](#user-management-admin)
11. [Data Recovery (Admin)](#data-recovery-admin)
12. [Security & Permissions](#security--permissions)
13. [Error Handling](#error-handling)
14. [Performance & Load Testing](#performance--load-testing)

---

## Testing Overview

### Test Objectives
- Verify all functional requirements are met
- Ensure data integrity and security
- Validate user experience flows
- Confirm role-based access control
- Test error handling and edge cases

### Test Coverage
- ✅ Authentication & Authorization
- ✅ Email Verification System
- ✅ CRUD Operations (Lists & Items)
- ✅ Due Date Management
- ✅ Admin Features
- ✅ Data Recovery
- ✅ Security & Permissions
- ✅ Error Scenarios

### Pass/Fail Criteria
- **Pass:** Feature works as specified, no data loss, proper error messages
- **Fail:** Feature broken, data corruption, security vulnerability, poor UX

---

## Test Environment Setup

### Prerequisites
1. **Backend Server Running:** `http://localhost:8000`
2. **Database:** PostgreSQL with fresh migrations applied
3. **Email Service:** SMTP configured or console logging enabled
4. **Test Users:** At least 1 super_admin, 1 admin, 2 regular users

### Test Data Preparation

**Create Super Admin:**
```bash
python -m app.scripts.create_super_admin
# Email: admin@iblist.com
# Password: Admin@123
```

**Test Users to Create:**
1. **Regular User 1:** `user1@test.com` / `Password123`
2. **Regular User 2:** `user2@test.com` / `Password123`
3. **Admin User:** `admin2@test.com` / `Admin@456`

---

## User Registration & Authentication

### UAT-AUTH-001: New User Registration

**Objective:** Verify new users can register successfully

**Prerequisites:** None

**Test Steps:**
1. Navigate to registration page
2. Enter the following details:
   - Name: `Test User`
   - Email: `testuser@example.com`
   - Password: `SecurePass123`
3. Click "Register" button
4. Observe success message

**Expected Results:**
- ✅ Registration form validates all fields
- ✅ Success message: "Registration successful. Please check your email to verify your account."
- ✅ User is NOT logged in automatically
- ✅ Verification email is sent (check email or server logs)
- ✅ User record created in database with `email_verified = NULL`

**UI/UX Notes:**
- Show clear validation errors inline
- Disable submit button while processing
- Show loading spinner during submission
- Display success message prominently
- Provide link to resend verification email

---

### UAT-AUTH-002: User Registration with Duplicate Email

**Objective:** Verify system prevents duplicate email registration

**Prerequisites:** User `testuser@example.com` already registered

**Test Steps:**
1. Attempt to register again with:
   - Email: `testuser@example.com`
   - Any name and password
2. Submit registration form

**Expected Results:**
- ✅ Error message: "Email already registered"
- ✅ HTTP Status: 400 Bad Request
- ✅ User is NOT created in database
- ✅ No verification email sent

**UI/UX Notes:**
- Show error message near email field
- Keep form data intact (don't clear fields)
- Suggest login or password reset options

---

### UAT-AUTH-003: User Registration with Weak Password

**Objective:** Verify password strength validation

**Test Steps:**
1. Attempt to register with:
   - Email: `newuser@example.com`
   - Password: `weak` (less than 8 characters)
2. Submit form

**Expected Results:**
- ✅ Error message: "Password must be at least 8 characters"
- ✅ HTTP Status: 422 Unprocessable Entity
- ✅ Registration does not proceed

**UI/UX Notes:**
- Show password strength indicator
- Display requirements: "Minimum 8 characters"
- Real-time validation as user types

---

### UAT-AUTH-004: User Login with Verified Account

**Objective:** Verify verified users can log in successfully

**Prerequisites:** User account exists and is verified

**Test Steps:**
1. Navigate to login page
2. Enter:
   - Email: `verified@example.com`
   - Password: `CorrectPassword123`
3. Click "Login"

**Expected Results:**
- ✅ Login successful
- ✅ Cookies set: `access_token` and `refresh_token`
- ✅ Redirect to dashboard/home page
- ✅ User information displayed (name, email, role)
- ✅ HTTP Status: 200 OK

**UI/UX Notes:**
- Show loading state on button
- Smooth transition to dashboard
- Welcome message with user's name
- Clear indication of logged-in state

---

### UAT-AUTH-005: Login with Unverified Email

**Objective:** Verify unverified users cannot log in

**Prerequisites:** User registered but email not verified

**Test Steps:**
1. Attempt to login with unverified account credentials
2. Submit login form

**Expected Results:**
- ✅ Login blocked
- ✅ Error message: "Please verify your email address before logging in. Check your inbox for the verification link."
- ✅ HTTP Status: 403 Forbidden
- ✅ User NOT logged in

**UI/UX Notes:**
- Clear error message explaining why login failed
- Provide "Resend verification email" link
- Link to email support/help

---

### UAT-AUTH-006: Login with Incorrect Password

**Objective:** Verify invalid credentials are rejected

**Test Steps:**
1. Enter:
   - Email: `verified@example.com`
   - Password: `WrongPassword123`
2. Submit login form

**Expected Results:**
- ✅ Login failed
- ✅ Error message: "Invalid email or password"
- ✅ HTTP Status: 401 Unauthorized
- ✅ Generic error (don't reveal which field is wrong for security)

**UI/UX Notes:**
- Generic error message (don't specify email vs password)
- Provide "Forgot password?" link
- Limit login attempts (rate limiting active)

---

### UAT-AUTH-007: Login with Banned Account

**Objective:** Verify banned users cannot access system

**Prerequisites:** User account is banned by admin

**Test Steps:**
1. Attempt to login with banned account credentials
2. Submit form

**Expected Results:**
- ✅ Login blocked
- ✅ Error message: "Account suspended"
- ✅ HTTP Status: 403 Forbidden
- ✅ No cookies set

**UI/UX Notes:**
- Clear message about account suspension
- Provide contact support information
- No retry option (account must be unbanned first)

---

### UAT-AUTH-008: Logout

**Objective:** Verify users can log out successfully

**Prerequisites:** User is logged in

**Test Steps:**
1. Click logout button
2. Observe behavior

**Expected Results:**
- ✅ User logged out
- ✅ Cookies cleared (`access_token` and `refresh_token` deleted)
- ✅ Redirect to login/home page
- ✅ All active sessions revoked
- ✅ Subsequent API calls return 401

**UI/UX Notes:**
- Confirmation prompt (optional)
- Smooth transition to logged-out state
- Clear indication user is no longer logged in

---

### UAT-AUTH-009: Session Persistence

**Objective:** Verify user sessions persist across page refreshes

**Prerequisites:** User is logged in

**Test Steps:**
1. Login successfully
2. Navigate to different pages
3. Refresh browser (F5)
4. Close and reopen browser tab (within 15 minutes)

**Expected Results:**
- ✅ User remains logged in after refresh
- ✅ User remains logged in after tab close/reopen
- ✅ Access token auto-refreshes when expired
- ✅ User data loads correctly

**UI/UX Notes:**
- Show loading state while checking authentication
- Smooth re-authentication (no flash of login screen)

---

### UAT-AUTH-010: Token Auto-Refresh

**Objective:** Verify access tokens refresh automatically

**Prerequisites:** User logged in with expired access token

**Test Steps:**
1. Login and wait for access token to expire (15 minutes)
2. Make any API request (e.g., fetch lists)
3. Observe behavior

**Expected Results:**
- ✅ Request fails with 401
- ✅ Frontend automatically calls `/api/auth/refresh`
- ✅ New tokens issued
- ✅ Original request retried and succeeds
- ✅ User experience is seamless (no login prompt)

**UI/UX Notes:**
- No visible interruption to user
- Loading states during refresh
- Only redirect to login if refresh token expired (7 days)

---

## Email Verification

### UAT-EMAIL-001: Verification Email Delivery

**Objective:** Verify verification email is sent on registration

**Prerequisites:** SMTP configured or console logging enabled

**Test Steps:**
1. Register new user
2. Check email inbox or server console logs

**Expected Results:**
- ✅ Email sent to registered email address
- ✅ Email contains verification link with token
- ✅ Email has proper formatting and branding
- ✅ Link format: `http://frontend.com/verify-email?token=...`
- ✅ Token is valid and not expired

**Email Content Checklist:**
- Subject line clear and professional
- Welcome message with user's name
- Clear call-to-action button/link
- Token expires in 24 hours (mentioned)
- Contact support information
- Professional design

---

### UAT-EMAIL-002: Email Verification Success

**Objective:** Verify email verification works correctly

**Prerequisites:** User registered, verification email received

**Test Steps:**
1. Click verification link in email OR
2. Navigate to `/verify-email?token=<TOKEN>`
3. Observe result

**Expected Results:**
- ✅ Success message: "Email verified successfully. You can now log in."
- ✅ User redirected to login page
- ✅ Database updated: `email_verified` set to current timestamp
- ✅ Verification token deleted from database (single-use)

**UI/UX Notes:**
- Large success icon/checkmark
- Clear success message
- "Login Now" button prominently displayed
- No need to resend verification

---

### UAT-EMAIL-003: Expired Verification Token

**Objective:** Verify expired tokens are rejected

**Prerequisites:** Verification token older than 24 hours

**Test Steps:**
1. Use expired verification token
2. Navigate to verification URL

**Expected Results:**
- ✅ Error message: "Invalid or expired verification token"
- ✅ HTTP Status: 400 Bad Request
- ✅ Email NOT verified in database
- ✅ Provide link to resend verification

**UI/UX Notes:**
- Clear error message
- Explanation that token expired
- Prominent "Resend verification email" button
- Support contact information

---

### UAT-EMAIL-004: Resend Verification Email

**Objective:** Verify users can request new verification email

**Prerequisites:** User registered but not verified

**Test Steps:**
1. Navigate to "Resend verification" page
2. Enter email: `unverified@example.com`
3. Submit form
4. Check email/logs

**Expected Results:**
- ✅ Success message (even if email doesn't exist - security)
- ✅ New verification email sent if account exists and unverified
- ✅ Old token invalidated (if exists)
- ✅ New token generated
- ✅ Rate limit: 3 requests/minute

**UI/UX Notes:**
- Generic success message (don't confirm email exists)
- Show "Check your email" message
- Disable button temporarily to prevent spam
- Show countdown or rate limit message

---

### UAT-EMAIL-005: Already Verified Account

**Objective:** Verify behavior when already-verified user tries to verify again

**Test Steps:**
1. Use verification token for already-verified account
2. Navigate to verification URL

**Expected Results:**
- ✅ Error or success message (graceful handling)
- ✅ No duplicate verification
- ✅ Suggest user to login

**UI/UX Notes:**
- Friendly message: "Email already verified"
- Direct link to login page
- No error state (not user's fault)

---

## Password Management

### UAT-PASS-001: Forgot Password Request

**Objective:** Verify password reset email is sent

**Prerequisites:** User account exists

**Test Steps:**
1. Navigate to "Forgot password" page
2. Enter email: `user@example.com`
3. Submit form
4. Check email/logs

**Expected Results:**
- ✅ Generic success message (always, even if email doesn't exist)
- ✅ Reset email sent if account exists
- ✅ Email contains reset link with token
- ✅ Token expires after configured time (default: 1 hour)
- ✅ Rate limit: 3 requests/minute

**Email Content:**
- Clear subject: "Password Reset Request"
- Reset link with token
- Expiry time mentioned
- Security note (didn't request? ignore email)
- Support contact

---

### UAT-PASS-002: Password Reset Success

**Objective:** Verify user can reset password successfully

**Prerequisites:** Reset email received with valid token

**Test Steps:**
1. Click reset link in email
2. Enter new password: `NewSecurePass789`
3. Confirm new password: `NewSecurePass789`
4. Submit form

**Expected Results:**
- ✅ Success message: "Password reset successfully. You can now log in with your new password."
- ✅ Password updated in database (hashed)
- ✅ Reset token deleted (single-use)
- ✅ All existing sessions invalidated
- ✅ User can login with new password
- ✅ Old password no longer works

**UI/UX Notes:**
- Password strength indicator
- Show/hide password toggle
- Confirm password field matches
- Clear success message
- Direct "Login now" button

---

### UAT-PASS-003: Expired Reset Token

**Objective:** Verify expired reset tokens are rejected

**Prerequisites:** Reset token older than 1 hour

**Test Steps:**
1. Use expired reset token
2. Attempt to reset password

**Expected Results:**
- ✅ Error message: "Invalid or expired reset token"
- ✅ HTTP Status: 400 Bad Request
- ✅ Password NOT changed
- ✅ Link to request new reset email

**UI/UX Notes:**
- Clear error about expiration
- "Request new reset link" button
- Explanation of time limit

---

### UAT-PASS-004: Change Password (Logged In User)

**Objective:** Verify authenticated users can change password

**Prerequisites:** User is logged in

**Test Steps:**
1. Navigate to account/settings page
2. Click "Change password"
3. Enter:
   - Current password: `OldPassword123`
   - New password: `NewPassword456`
   - Confirm new password: `NewPassword456`
4. Submit form

**Expected Results:**
- ✅ Success message: "Password changed successfully"
- ✅ Password updated in database
- ✅ User remains logged in (session valid)
- ✅ Can login with new password in future
- ✅ Old password no longer works

**UI/UX Notes:**
- Current password required (security)
- Password strength indicator
- Show/hide password toggles
- Confirmation before submitting
- Success confirmation

---

### UAT-PASS-005: Change Password with Incorrect Current Password

**Objective:** Verify current password validation

**Test Steps:**
1. Attempt to change password
2. Enter incorrect current password
3. Submit form

**Expected Results:**
- ✅ Error message: "Current password is incorrect"
- ✅ HTTP Status: 400 Bad Request
- ✅ Password NOT changed
- ✅ User remains logged in

**UI/UX Notes:**
- Error shown near current password field
- Form data not cleared (allow retry)
- Security note about password requirement

---

## Todo Lists Management

### UAT-LIST-001: Create New Todo List

**Objective:** Verify users can create new todo lists

**Prerequisites:** User is logged in

**Test Steps:**
1. Navigate to dashboard/lists page
2. Click "Create new list" button
3. Enter list name: `My Shopping List`
4. Submit form

**Expected Results:**
- ✅ List created successfully
- ✅ Success message or toast notification
- ✅ List appears in user's lists
- ✅ List ID generated (UUID)
- ✅ `open_items_count` = 0 (new list)
- ✅ `created_at` and `updated_at` timestamps set

**UI/UX Notes:**
- Modal or inline form for creation
- Auto-focus on name input
- Real-time character count (1-200 chars)
- Smooth animation when list added
- Navigate to list detail on creation (optional)

---

### UAT-LIST-002: Create List with Empty Name

**Objective:** Verify validation prevents empty list names

**Test Steps:**
1. Attempt to create list with empty name
2. Submit form

**Expected Results:**
- ✅ Validation error shown
- ✅ List NOT created
- ✅ Clear error message

**UI/UX Notes:**
- Disable submit button when name is empty
- Show validation error inline
- Minimum 1 character required

---

### UAT-LIST-003: View All Todo Lists

**Objective:** Verify users can view their lists

**Prerequisites:** User has multiple lists created

**Test Steps:**
1. Navigate to dashboard/lists page
2. Observe displayed lists

**Expected Results:**
- ✅ All user's lists displayed
- ✅ Each list shows:
  - List name
  - Open items count
  - Created date
- ✅ Lists sorted by most recent first (or user preference)
- ✅ Empty state shown if no lists

**UI/UX Notes:**
- Card or list view layout
- Clear visual hierarchy
- Loading skeleton during fetch
- Empty state: "No lists yet. Create your first list!"
- Pagination if many lists (100+ per page)

---

### UAT-LIST-004: View Single List Details

**Objective:** Verify users can view list with all items

**Prerequisites:** List exists with items

**Test Steps:**
1. Click on a list from dashboard
2. Observe list detail page

**Expected Results:**
- ✅ List name displayed prominently
- ✅ Open items count shown
- ✅ All items in list displayed
- ✅ Add item form visible
- ✅ Filter tabs (All, Open, Done) working

**UI/UX Notes:**
- Breadcrumb navigation (Dashboard > List Name)
- Back button to dashboard
- List name editable inline (optional)
- Items sorted by due date (upcoming first, then overdue)

---

### UAT-LIST-005: Update List Name

**Objective:** Verify users can rename lists

**Prerequisites:** List exists

**Test Steps:**
1. Navigate to list detail page
2. Click edit icon or inline edit
3. Change name to: `Updated List Name`
4. Save changes

**Expected Results:**
- ✅ List name updated
- ✅ Success confirmation
- ✅ `updated_at` timestamp changed
- ✅ Change reflected immediately in UI

**UI/UX Notes:**
- Inline editing (click to edit)
- Save on Enter, cancel on Escape
- Character limit indicator
- Auto-save or explicit save button

---

### UAT-LIST-006: Delete Todo List

**Objective:** Verify users can delete lists

**Prerequisites:** List exists

**Test Steps:**
1. Click delete button on list
2. Confirm deletion in modal/dialog
3. Observe result

**Expected Results:**
- ✅ Confirmation prompt shown
- ✅ List soft-deleted (not permanently removed)
- ✅ All items in list also soft-deleted
- ✅ List removed from user's view
- ✅ Success message shown
- ✅ Redirect to dashboard

**UI/UX Notes:**
- Clear warning: "Delete list and all items?"
- Number of items shown in warning
- Cancel button prominent (prevent accidental deletion)
- Undo option (optional, within time window)
- Smooth removal animation

---

### UAT-LIST-007: Delete List - Cancel Operation

**Objective:** Verify canceling delete operation

**Test Steps:**
1. Click delete button
2. Click "Cancel" in confirmation dialog

**Expected Results:**
- ✅ Delete operation canceled
- ✅ List NOT deleted
- ✅ User returns to previous view
- ✅ No data changed

**UI/UX Notes:**
- Cancel button clear and accessible
- Dialog closes smoothly
- No data loss

---

### UAT-LIST-008: Pagination for Many Lists

**Objective:** Verify pagination works correctly

**Prerequisites:** User has 100+ lists

**Test Steps:**
1. Navigate to lists page
2. Scroll to bottom or click "Load more"
3. Observe behavior

**Expected Results:**
- ✅ Initial 100 lists loaded
- ✅ Pagination controls visible
- ✅ Next page loads additional lists
- ✅ Performance remains good
- ✅ Query parameters: `skip=0&limit=100`

**UI/UX Notes:**
- Infinite scroll OR pagination buttons
- Loading indicators during fetch
- "Load more" button at bottom
- Performance: lazy loading recommended

---

## Todo Items Management

### UAT-ITEM-001: Create New Todo Item

**Objective:** Verify users can add items to lists

**Prerequisites:** List exists, user is logged in

**Test Steps:**
1. Navigate to list detail page
2. Enter item text: `Buy milk and bread`
3. Click "Add" button

**Expected Results:**
- ✅ Item created successfully
- ✅ Item appears at top of list (or bottom, depending on design)
- ✅ Item marked as not done (`is_done = false`)
- ✅ `open_items_count` incremented by 1
- ✅ Success feedback (toast or animation)

**UI/UX Notes:**
- Input field always visible at top
- Auto-clear input after adding
- Smooth add animation
- Focus remains on input for quick multiple entries
- Character count (1-1000 chars)

---

### UAT-ITEM-002: Create Item with Due Date

**Objective:** Verify items can be created with due dates

**Test Steps:**
1. Enter item text: `Submit report`
2. Select due date: Tomorrow at 5:00 PM
3. Click "Add"

**Expected Results:**
- ✅ Item created with due date
- ✅ Due date badge displayed
- ✅ Badge shows "Due in 1 day" (time calculated correctly)
- ✅ Badge color: orange (warning - upcoming)

**UI/UX Notes:**
- Date picker inline or expandable
- Current date/time as minimum (optional)
- Clear date format in picker
- Badge shows relative time (not absolute date)

---

### UAT-ITEM-003: Create Item without Due Date

**Objective:** Verify due date is optional

**Test Steps:**
1. Enter item text: `General task`
2. Leave due date empty
3. Click "Add"

**Expected Results:**
- ✅ Item created successfully
- ✅ No due date badge shown
- ✅ Item works normally

**UI/UX Notes:**
- Due date clearly marked as optional
- No validation error for empty date

---

### UAT-ITEM-004: Toggle Item Completion

**Objective:** Verify users can mark items as done/undone

**Prerequisites:** Item exists in list

**Test Steps:**
1. Click checkbox next to item
2. Observe changes
3. Click checkbox again

**Expected Results:**
- ✅ First click: Item marked as done
  - Checkbox checked
  - Text struck through
  - Item opacity reduced
  - `open_items_count` decremented
- ✅ Second click: Item marked as undone
  - Checkbox unchecked
  - Text normal
  - `open_items_count` incremented

**UI/UX Notes:**
- Smooth transition animation
- Clear visual distinction between done/undone
- Instant feedback (no delay)
- Optimistic UI update

---

### UAT-ITEM-005: Edit Item Text

**Objective:** Verify users can edit item text

**Prerequisites:** Item exists

**Test Steps:**
1. Click edit icon or double-click item
2. Change text to: `Buy milk, bread, and eggs`
3. Save changes (Enter key or save button)

**Expected Results:**
- ✅ Item switches to edit mode
- ✅ Text editable
- ✅ Save updates text successfully
- ✅ `updated_at` timestamp changed
- ✅ Edit mode closes after save

**UI/UX Notes:**
- Inline editing (no modal needed)
- Cancel on Escape key
- Save on Enter key
- Cancel and Save buttons visible
- Auto-focus input field

---

### UAT-ITEM-006: Edit Item Due Date

**Objective:** Verify users can change due dates

**Prerequisites:** Item exists with due date

**Test Steps:**
1. Click edit on item
2. Change due date to new date
3. Save changes

**Expected Results:**
- ✅ Due date updated
- ✅ Badge shows new date/time
- ✅ Badge color updates (overdue vs upcoming)

**UI/UX Notes:**
- Date picker in edit mode
- Clear button to remove date
- Changes preview before saving (optional)

---

### UAT-ITEM-007: Remove Due Date from Item

**Objective:** Verify due dates can be removed

**Test Steps:**
1. Edit item with due date
2. Clear/remove due date
3. Save changes

**Expected Results:**
- ✅ Due date removed
- ✅ No badge shown
- ✅ Item updated successfully

**UI/UX Notes:**
- Clear "X" button in date picker
- Or option to set to null/empty

---

### UAT-ITEM-008: Delete Todo Item

**Objective:** Verify users can delete items

**Prerequisites:** Item exists

**Test Steps:**
1. Click delete icon on item
2. Confirm deletion (if prompted)

**Expected Results:**
- ✅ Item soft-deleted
- ✅ Item removed from view
- ✅ `open_items_count` updated (if item was not done)
- ✅ Success feedback shown

**UI/UX Notes:**
- Delete icon on hover (not always visible)
- Confirmation prompt (optional, based on UX decision)
- Undo option within time window (optional)
- Smooth removal animation

---

### UAT-ITEM-009: Filter Items by Status

**Objective:** Verify filter tabs work correctly

**Prerequisites:** List has mix of done and undone items

**Test Steps:**
1. Click "All" tab → see all items
2. Click "Open" tab → see only undone items
3. Click "Done" tab → see only completed items

**Expected Results:**
- ✅ All tab: Shows all items
- ✅ Open tab: Shows only `is_done = false`
- ✅ Done tab: Shows only `is_done = true`
- ✅ Tab active state clearly visible
- ✅ Empty state shown if no items in filter

**UI/UX Notes:**
- Tabs horizontal at top of items list
- Active tab highlighted
- Smooth transition when switching
- Item count on each tab (optional)

---

### UAT-ITEM-010: Reorder Items

**Objective:** Verify users can reorder items (drag & drop)

**Prerequisites:** List has multiple items

**Test Steps:**
1. Drag item from position 1
2. Drop at position 3
3. Observe changes

**Expected Results:**
- ✅ Items reordered visually
- ✅ Position saved to database
- ✅ Order persists on refresh
- ✅ All items have correct positions

**UI/UX Notes:**
- Drag handle visible (6 dots icon)
- Smooth drag animation
- Drop zones clearly indicated
- Works on touch devices (mobile)

---

## Due Date Functionality

### UAT-DUE-001: Display Due Date Badge - Upcoming

**Objective:** Verify upcoming due dates display correctly

**Prerequisites:** Item with future due date

**Test Steps:**
1. Create item with due date in 2 hours
2. Observe badge

**Expected Results:**
- ✅ Badge shows: "Due in 2 hrs"
- ✅ Badge color: Orange (warning)
- ✅ Clock icon visible
- ✅ Time accurate

**UI/UX Notes:**
- Badge inline with item text
- Clear contrast
- Readable font size

---

### UAT-DUE-002: Display Due Date Badge - Overdue

**Objective:** Verify overdue items show correct badge

**Prerequisites:** Item with past due date

**Test Steps:**
1. Create item with due date 3 hours ago
2. Observe badge

**Expected Results:**
- ✅ Badge shows: "Overdue by 3 hrs"
- ✅ Badge color: Red (error)
- ✅ Clock icon visible
- ✅ Time accurate

**UI/UX Notes:**
- Red badge stands out
- Clear "overdue" indicator
- Urgent feeling conveyed

---

### UAT-DUE-003: Real-Time Due Date Updates

**Objective:** Verify due date times update automatically

**Prerequisites:** Item with due date in 30 minutes

**Test Steps:**
1. Observe initial badge: "Due in 30 mins"
2. Wait 1 minute
3. Observe updated badge: "Due in 29 mins"

**Expected Results:**
- ✅ Badge updates every 60 seconds
- ✅ Countdown decreases correctly
- ✅ When due date passes, badge changes to overdue

**UI/UX Notes:**
- No page refresh needed
- Smooth updates (no flicker)
- Times stay accurate

---

### UAT-DUE-004: Due Date Sorting - Open Tab

**Objective:** Verify items sorted by due date in Open tab

**Prerequisites:** List with items having various due dates

**Test Data:**
- Item A: Due in 1 hour
- Item B: Overdue by 2 hours
- Item C: Due in 3 days
- Item D: Overdue by 1 day
- Item E: No due date

**Test Steps:**
1. Navigate to list
2. Click "Open" tab
3. Observe item order

**Expected Results:**
✅ Order should be:
1. Item A (Due in 1 hour) - upcoming, soonest
2. Item C (Due in 3 days) - upcoming, later
3. Item B (Overdue by 2 hrs) - overdue, least overdue
4. Item D (Overdue by 1 day) - overdue, most overdue
5. Item E (No due date) - no urgency

**UI/UX Notes:**
- Clear visual grouping (optional)
- Upcoming section
- Overdue section
- No due date section

---

### UAT-DUE-005: Due Date Format for Far Dates

**Objective:** Verify dates far in future show absolute date

**Test Steps:**
1. Create item with due date 6 months from now
2. Observe badge

**Expected Results:**
- ✅ Badge shows: "Jun 12, 2027, 3:00 PM"
- ✅ Not relative time (too far away)

**UI/UX Notes:**
- Readable date format
- Includes time
- Clear distinction from relative times

---

### UAT-DUE-006: Multiple Time Units Display

**Objective:** Verify complex time differences show correctly

**Test Steps:**
1. Create item due in 2 days and 5 hours
2. Observe badge

**Expected Results:**
- ✅ Badge shows: "Due in 2 days 5 hrs"
- ✅ Both units displayed
- ✅ Accurate calculation

**UI/UX Notes:**
- Multiple units for precision
- Not too verbose
- Clear and readable

---

## Admin Dashboard

### UAT-ADMIN-001: Access Admin Dashboard

**Objective:** Verify only authorized users can access admin

**Test Cases:**

**Case A: Super Admin Access**
1. Login as super_admin
2. Navigate to `/admin`
3. Expected: Access granted, dashboard loads

**Case B: Regular User Access**
1. Login as regular user
2. Attempt to navigate to `/admin`
3. Expected: 403 Forbidden OR redirect to dashboard

**UI/UX Notes:**
- Admin link visible only for authorized users
- Clear "Access Denied" message if unauthorized
- Redirect to appropriate page

---

### UAT-ADMIN-002: View System Statistics

**Objective:** Verify system stats display correctly

**Prerequisites:** Logged in as super_admin or admin

**Test Steps:**
1. Navigate to admin dashboard
2. Observe statistics cards

**Expected Results:**
✅ Statistics displayed:
- Total Users
- Verified Users
- Unverified Users
- Banned Users
- Deleted Users
- Total Lists
- Total Items
- Completed Items
- Pending Items
- Items with Due Date
- Overdue Items

✅ All numbers accurate (verify against database)
✅ Cards styled clearly
✅ Loading states shown while fetching

**UI/UX Notes:**
- Grid layout for stats cards
- Icons for each stat
- Color coding (green for good, red for issues)
- Trend indicators (optional: up/down arrows)
- Click to drill down (optional)

---

### UAT-ADMIN-003: View User Role Statistics

**Objective:** Verify role breakdown displayed

**Test Steps:**
1. Navigate to admin dashboard
2. View user role statistics

**Expected Results:**
✅ Counts shown:
- Super Admins: X
- Admins: Y
- Moderators: Z
- Users: N

✅ Accurate counts
✅ Visual representation (chart optional)

**UI/UX Notes:**
- Bar chart or pie chart
- Clear labels
- Percentages shown
- Total count displayed

---

## User Management (Admin)

### UAT-ADMIN-USER-001: List All Users

**Objective:** Verify admin can view all users

**Prerequisites:** Logged in as admin or super_admin

**Test Steps:**
1. Navigate to admin users page
2. Observe user list

**Expected Results:**
- ✅ All users displayed in table
- ✅ Columns: Name, Email, Role, Status, Created Date
- ✅ Pagination working (100 users per page)
- ✅ Loading states shown

**UI/UX Notes:**
- Table layout with sortable columns
- Search bar at top
- Filter dropdowns (by role, status)
- Pagination controls
- User count shown

---

### UAT-ADMIN-USER-002: Search Users

**Objective:** Verify user search functionality

**Test Steps:**
1. Enter "john" in search box
2. Submit search
3. Observe results

**Expected Results:**
- ✅ Filtered list shows only matching users
- ✅ Matches name OR email
- ✅ Case-insensitive search
- ✅ Clear search to reset

**UI/UX Notes:**
- Real-time search (debounced)
- Clear "X" button in search
- Result count shown
- Empty state if no matches

---

### UAT-ADMIN-USER-003: Filter Users by Role

**Objective:** Verify role filter works

**Test Steps:**
1. Select "Admin" from role filter dropdown
2. Observe filtered list

**Expected Results:**
- ✅ Only admins shown
- ✅ Other roles hidden
- ✅ Count accurate

**UI/UX Notes:**
- Dropdown or radio buttons
- "All" option to clear filter
- Active filter clearly indicated

---

### UAT-ADMIN-USER-004: View User Details

**Objective:** Verify admin can view user details

**Test Steps:**
1. Click on a user in list
2. View detail page/modal

**Expected Results:**
✅ Details shown:
- Name
- Email
- Role
- Status (active/banned)
- Email verified status
- Created date
- Updated date
- Lists count (optional)
- Items count (optional)

**UI/UX Notes:**
- Modal or detail page
- Clean layout
- Action buttons (edit role, ban, delete)

---

### UAT-ADMIN-USER-005: Change User Role

**Objective:** Verify admin can change user roles

**Prerequisites:** Logged in as admin or super_admin

**Test Steps:**
1. Select a user
2. Click "Change role" button
3. Select new role: "moderator"
4. Confirm change

**Expected Results:**
- ✅ Role updated successfully
- ✅ Success message shown
- ✅ User list refreshed
- ✅ User record updated in database
- ✅ Cannot change own role (validation)

**Role Assignment Rules:**
- Super admins: Can assign ANY role
- Admins: Can assign user, moderator (NOT admin/super_admin)
- Moderators: Cannot assign roles

**UI/UX Notes:**
- Dropdown with valid roles only
- Confirmation prompt
- Warning if assigning higher privilege
- Clear permission error if not allowed

---

### UAT-ADMIN-USER-006: Ban User

**Objective:** Verify admin can ban users

**Test Steps:**
1. Select a user
2. Click "Ban" button
3. Optionally enter reason: "Spam"
4. Confirm ban

**Expected Results:**
- ✅ User status changed to "banned"
- ✅ Success message shown
- ✅ User immediately logged out (all sessions)
- ✅ User cannot log in
- ✅ Cannot ban yourself (validation)

**UI/UX Notes:**
- Clear warning: "User will be immediately logged out"
- Reason field (optional but recommended)
- Confirmation required
- Red/danger button styling

---

### UAT-ADMIN-USER-007: Unban User

**Objective:** Verify admin can unban users

**Test Steps:**
1. Select a banned user
2. Click "Unban" button
3. Confirm action

**Expected Results:**
- ✅ User status changed to "active"
- ✅ Success message shown
- ✅ User can now log in

**UI/UX Notes:**
- Green/success button for unban
- Simple confirmation
- Clear success feedback

---

### UAT-ADMIN-USER-008: Delete User (Soft Delete)

**Objective:** Verify admin can soft delete users

**Test Steps:**
1. Select a user
2. Click "Delete" button
3. Confirm deletion

**Expected Results:**
- ✅ User soft deleted (`deleted_at` set)
- ✅ User removed from active users list
- ✅ User data preserved (not destroyed)
- ✅ Can be restored via recovery endpoints
- ✅ Cannot delete yourself (validation)

**UI/UX Notes:**
- Strong warning: "This will remove the user. Data can be restored."
- Confirmation with user email shown
- Red/danger button
- Link to recovery page (to restore later)

---

## Data Recovery (Admin)

### UAT-ADMIN-RECOVERY-001: View Deleted Users

**Objective:** Verify admin can view soft-deleted users

**Prerequisites:** Some users soft-deleted

**Test Steps:**
1. Navigate to admin recovery page
2. Click "Deleted Users" tab
3. Observe list

**Expected Results:**
- ✅ All soft-deleted users shown
- ✅ Columns: Name, Email, Deleted Date
- ✅ Restore and Permanent Delete buttons visible

**UI/UX Notes:**
- Separate tab/page for recovery
- Clear indication of deleted status
- Deleted date prominent

---

### UAT-ADMIN-RECOVERY-002: Restore Deleted User

**Objective:** Verify user restoration works

**Test Steps:**
1. View deleted users list
2. Click "Restore" on a user
3. Confirm restoration

**Expected Results:**
- ✅ User restored (`deleted_at` set to NULL)
- ✅ User appears in active users list
- ✅ User can log in again
- ✅ All data intact

**UI/UX Notes:**
- Green "Restore" button
- Confirmation: "Restore user and their data?"
- Success message with link to user

---

### UAT-ADMIN-RECOVERY-003: Permanently Delete User

**Objective:** Verify hard delete works

**Test Steps:**
1. View deleted users list
2. Click "Permanently Delete" button
3. Confirm with extra warning

**Expected Results:**
- ✅ Strong confirmation required
- ✅ User completely removed from database
- ✅ Cannot be restored
- ✅ All related data deleted (cascading)

**UI/UX Notes:**
- Red "Permanently Delete" button
- Strong warning: "CANNOT BE UNDONE!"
- Type user email to confirm (extra safety)
- Clear about consequences

---

### UAT-ADMIN-RECOVERY-004: View Deleted Lists and Items

**Objective:** Verify deleted lists and items can be viewed

**Test Steps:**
1. Navigate to recovery page
2. View "Deleted Lists" and "Deleted Items" tabs

**Expected Results:**
- ✅ All soft-deleted lists shown
- ✅ All soft-deleted items shown
- ✅ Restore options available
- ✅ Pagination working

**UI/UX Notes:**
- Tabbed interface
- Search/filter available
- Shows which user owned the data

---

## Security & Permissions

### UAT-SEC-001: Unauthorized API Access

**Objective:** Verify API rejects unauthenticated requests

**Test Steps:**
1. Logout completely
2. Make API request directly (e.g., GET /api/lists)
3. Observe response

**Expected Results:**
- ✅ HTTP Status: 401 Unauthorized
- ✅ Error message returned
- ✅ No data leaked

---

### UAT-SEC-002: Permission Enforcement

**Objective:** Verify role permissions enforced

**Test Cases:**

**Case A: Regular user accessing admin endpoint**
1. Login as regular user
2. Attempt: GET /api/admin/users
3. Expected: 403 Forbidden

**Case B: Admin assigning super_admin role**
1. Login as admin (not super_admin)
2. Attempt to assign super_admin role
3. Expected: 403 Forbidden with error

**Case C: User accessing another user's lists**
1. Login as user1
2. Attempt to access user2's list directly (by ID)
3. Expected: 404 Not Found OR 403 Forbidden

---

### UAT-SEC-003: SQL Injection Prevention

**Objective:** Verify system is protected against SQL injection

**Test Steps:**
1. Attempt injection in search: `' OR '1'='1`
2. Attempt injection in email: `admin'--`
3. Submit forms

**Expected Results:**
- ✅ Inputs sanitized
- ✅ No SQL errors
- ✅ No unauthorized access
- ✅ Parameterized queries used

---

### UAT-SEC-004: XSS Prevention

**Objective:** Verify cross-site scripting prevention

**Test Steps:**
1. Create list with name: `<script>alert('XSS')</script>`
2. Create item with text: `<img src=x onerror=alert('XSS')>`
3. View list and items

**Expected Results:**
- ✅ Scripts not executed
- ✅ HTML tags escaped/sanitized
- ✅ Displayed as plain text

---

### UAT-SEC-005: CSRF Protection

**Objective:** Verify CSRF protection via cookies

**Expected Results:**
- ✅ Cookies are HttpOnly
- ✅ Cookies have SameSite=Strict
- ✅ Cross-origin requests blocked

---

## Error Handling

### UAT-ERROR-001: Network Failure

**Objective:** Verify graceful handling of network errors

**Test Steps:**
1. Disconnect internet
2. Attempt to create/load data

**Expected Results:**
- ✅ Error message: "Network error. Please check your connection."
- ✅ Retry button available
- ✅ No data loss in forms

**UI/UX Notes:**
- Offline indicator
- Clear error message
- Form data preserved
- Automatic retry when online

---

### UAT-ERROR-002: Server Error (500)

**Objective:** Verify handling of server errors

**Test Steps:**
1. Trigger server error (if possible in test environment)

**Expected Results:**
- ✅ Generic error message shown
- ✅ Error logged (for debugging)
- ✅ No sensitive info leaked
- ✅ User can continue using app

**UI/UX Notes:**
- Friendly error message
- Contact support info
- Error boundary catches crashes

---

### UAT-ERROR-003: Validation Errors

**Objective:** Verify validation errors display correctly

**Test Steps:**
1. Submit forms with invalid data
2. Observe error messages

**Expected Results:**
- ✅ Errors shown inline near fields
- ✅ Clear, helpful messages
- ✅ Form not cleared
- ✅ Focus on first error field

**UI/UX Notes:**
- Red border on invalid fields
- Error icon visible
- Scroll to first error
- Preserve valid inputs

---

## Performance & Load Testing

### UAT-PERF-001: Page Load Time

**Objective:** Verify acceptable page load times

**Test Steps:**
1. Clear cache
2. Navigate to dashboard
3. Measure load time

**Expected Results:**
- ✅ Initial load: < 3 seconds
- ✅ Subsequent loads: < 1 second
- ✅ Smooth rendering (no flash of unstyled content)

---

### UAT-PERF-002: Large Lists Performance

**Objective:** Verify performance with many items

**Test Steps:**
1. Create list with 500+ items
2. Navigate to list
3. Test scroll, filter, search

**Expected Results:**
- ✅ List loads in < 2 seconds
- ✅ Smooth scrolling (60fps)
- ✅ Filter instant (< 100ms)
- ✅ No browser freeze

**Optimization:**
- Virtual scrolling for 100+ items
- Pagination or lazy loading

---

### UAT-PERF-003: Concurrent Users

**Objective:** Verify system handles multiple users

**Test Steps:**
1. Simulate 50+ concurrent users
2. Perform various operations
3. Monitor response times

**Expected Results:**
- ✅ Response times < 500ms
- ✅ No database deadlocks
- ✅ No data corruption
- ✅ Rate limiting works

---

## Test Summary Template

For each UAT scenario, record:

| Field | Value |
|-------|-------|
| **Test ID** | UAT-XXX-NNN |
| **Test Date** | YYYY-MM-DD |
| **Tester** | Name |
| **Status** | ✅ Pass / ❌ Fail |
| **Notes** | Any observations |
| **Issues Found** | Link to bug tickets |
| **Screenshots** | Attach if relevant |

---

## Sign-Off

After all tests pass:

**QA Lead:** _________________ Date: _______

**Product Owner:** _________________ Date: _______

**Development Lead:** _________________ Date: _______

---

## Appendix: Test Data

### Sample Users
```
Super Admin: admin@iblist.com / Admin@123
Regular User 1: user1@test.com / Password123
Regular User 2: user2@test.com / Password123
Unverified User: unverified@test.com / Password123
Banned User: banned@test.com / Password123
```

### Sample Lists
```
Shopping List (5 items)
Work Tasks (12 items, some with due dates)
Personal Goals (3 items)
Empty List (0 items)
```

### Sample Items
```
Upcoming: Due in 2 hours
Upcoming: Due tomorrow
Overdue: 3 hours ago
Overdue: 2 days ago
No due date
Completed item
```

---

**End of UAT Document**
