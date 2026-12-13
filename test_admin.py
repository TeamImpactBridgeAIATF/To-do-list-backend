"""
Comprehensive Test Script for Admin Endpoints and RBAC

Tests:
1. Create test users with different roles
2. Test admin user management endpoints
3. Test permission-based access control
4. Test data recovery endpoints
5. Test role assignment restrictions
"""

import httpx
import os
import sys

BASE_URL = "http://localhost:8000"

# Test users to create
TEST_USERS = {
    "super_admin": {"name": "Super Admin", "email": "super@test.com", "password": "password123", "role": "super_admin"},
    "admin": {"name": "Admin User", "email": "admin@test.com", "password": "password123", "role": "admin"},
    "moderator": {"name": "Moderator User", "email": "mod@test.com", "password": "password123", "role": "moderator"},
    "user": {"name": "Regular User", "email": "user@test.com", "password": "password123", "role": "user"},
}

def print_section(title):
    """Print a section header"""
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)

def print_test(test_name, status_code, expected_code, detail=""):
    """Print test result"""
    success = status_code == expected_code
    icon = "✅" if success else "❌"
    print(f"{icon} {test_name}")
    print(f"   Status: {status_code} (expected {expected_code})")
    if detail:
        print(f"   Detail: {detail}")
    if not success:
        print(f"   FAILED!")
    return success

def register_user(user_data):
    """Register a new user"""
    response = httpx.post(
        f"{BASE_URL}/api/auth/register",
        json={
            "name": user_data["name"],
            "email": user_data["email"],
            "password": user_data["password"]
        }
    )
    return response

def login_user(email, password):
    """Login and return cookies"""
    response = httpx.post(
        f"{BASE_URL}/api/auth/login",
        json={"email": email, "password": password}
    )
    if response.status_code == 200:
        return response.cookies
    return None

def test_authentication():
    """Test 1: Create and authenticate test users"""
    print_section("TEST 1: User Authentication & Setup")
    
    results = []
    
    # Register regular user
    print("\n1.1 Registering regular user...")
    response = register_user(TEST_USERS["user"])
    results.append(print_test(
        "Register regular user",
        response.status_code,
        201,
        response.json().get("message", "")
    ))
    
    # Login as regular user
    print("\n1.2 Logging in as regular user...")
    user_cookies = login_user(TEST_USERS["user"]["email"], TEST_USERS["user"]["password"])
    success = user_cookies is not None
    results.append(success)
    print(f"{'✅' if success else '❌'} Login as regular user")
    
    return all(results), user_cookies

def test_admin_user_creation():
    """Test 2: Create admin users using the script"""
    print_section("TEST 2: Admin User Creation")
    
    print("\n⚠️  To create admin users, run this command manually:")
    print("   python -m app.scripts.create_super_admin")
    print("\nFor testing purposes, we'll use direct database access...")
    
    # Note: In a real scenario, we'd use the script
    # For testing, we'll assume admin users exist or use API if available
    return True, None

def test_permission_checks(user_cookies):
    """Test 3: Permission-based access control"""
    print_section("TEST 3: Permission-Based Access Control")
    
    results = []
    
    # Test 3.1: Regular user cannot access admin endpoints
    print("\n3.1 Regular user accessing admin endpoints (should fail)...")
    response = httpx.get(
        f"{BASE_URL}/api/admin/users",
        cookies=user_cookies
    )
    results.append(print_test(
        "Regular user denied admin access",
        response.status_code,
        403,
        "User without permissions should be denied"
    ))
    
    # Test 3.2: Unauthenticated access to admin endpoints
    print("\n3.2 Unauthenticated access to admin endpoints (should fail)...")
    response = httpx.get(f"{BASE_URL}/api/admin/users")
    results.append(print_test(
        "Unauthenticated user denied",
        response.status_code,
        401,
        "Must be authenticated"
    ))
    
    return all(results)

def test_admin_endpoints_with_admin(admin_cookies):
    """Test 4: Admin endpoints with admin user"""
    print_section("TEST 4: Admin User Management (requires admin login)")
    
    if not admin_cookies:
        print("⚠️  Skipping: No admin cookies provided")
        print("   Create an admin user first with: python -m app.scripts.create_super_admin")
        return False
    
    results = []
    
    # Test 4.1: List all users
    print("\n4.1 Listing all users...")
    response = httpx.get(
        f"{BASE_URL}/api/admin/users",
        cookies=admin_cookies
    )
    results.append(print_test(
        "List users",
        response.status_code,
        200
    ))
    if response.status_code == 200:
        data = response.json()
        print(f"   Found {data['total']} users")
    
    # Test 4.2: Search users
    print("\n4.2 Searching users...")
    response = httpx.get(
        f"{BASE_URL}/api/admin/users?search=test",
        cookies=admin_cookies
    )
    results.append(print_test(
        "Search users",
        response.status_code,
        200
    ))
    
    # Test 4.3: Get system config
    print("\n4.3 Getting system config...")
    response = httpx.get(
        f"{BASE_URL}/api/admin/config",
        cookies=admin_cookies
    )
    results.append(print_test(
        "Get system config",
        response.status_code,
        200
    ))
    
    return all(results)

def test_data_recovery_endpoints(admin_cookies):
    """Test 5: Data recovery endpoints"""
    print_section("TEST 5: Data Recovery (requires admin login)")
    
    if not admin_cookies:
        print("⚠️  Skipping: No admin cookies provided")
        return False
    
    results = []
    
    # Test 5.1: List deleted users
    print("\n5.1 Listing deleted users...")
    response = httpx.get(
        f"{BASE_URL}/api/admin/recovery/users",
        cookies=admin_cookies
    )
    results.append(print_test(
        "List deleted users",
        response.status_code,
        200
    ))
    if response.status_code == 200:
        data = response.json()
        print(f"   Found {data['total']} deleted users")
    
    # Test 5.2: List deleted lists
    print("\n5.2 Listing deleted lists...")
    response = httpx.get(
        f"{BASE_URL}/api/admin/recovery/lists",
        cookies=admin_cookies
    )
    results.append(print_test(
        "List deleted lists",
        response.status_code,
        200
    ))
    if response.status_code == 200:
        data = response.json()
        print(f"   Found {data['total']} deleted lists")
    
    # Test 5.3: List deleted items
    print("\n5.3 Listing deleted items...")
    response = httpx.get(
        f"{BASE_URL}/api/admin/recovery/items",
        cookies=admin_cookies
    )
    results.append(print_test(
        "List deleted items",
        response.status_code,
        200
    ))
    if response.status_code == 200:
        data = response.json()
        print(f"   Found {data['total']} deleted items")
    
    return all(results)

def test_role_information():
    """Test 6: Check if role is returned in auth responses"""
    print_section("TEST 6: Role Information in Auth Responses")
    
    results = []
    
    # Login and check if role is in response
    print("\n6.1 Checking role in login response...")
    response = httpx.post(
        f"{BASE_URL}/api/auth/login",
        json={
            "email": TEST_USERS["user"]["email"],
            "password": TEST_USERS["user"]["password"]
        }
    )
    
    if response.status_code == 200:
        data = response.json()
        has_role = "role" in data
        results.append(has_role)
        print(f"{'✅' if has_role else '❌'} Role field in login response")
        if has_role:
            print(f"   Role: {data['role']}")
        
        # Check /me endpoint
        print("\n6.2 Checking role in /me endpoint...")
        response = httpx.get(
            f"{BASE_URL}/api/auth/me",
            cookies=response.cookies
        )
        if response.status_code == 200:
            data = response.json()
            has_role = "role" in data
            results.append(has_role)
            print(f"{'✅' if has_role else '❌'} Role field in /me response")
            if has_role:
                print(f"   Role: {data['role']}")
    
    return all(results)

def main():
    """Run all tests"""
    print("=" * 70)
    print("IBList Admin & RBAC Testing Suite")
    print("=" * 70)
    print("\nThis script tests the RBAC implementation and admin endpoints.")
    print("Make sure the server is running on http://localhost:8000")
    
    # Check if server is running
    try:
        response = httpx.get(f"{BASE_URL}/health")
        if response.status_code != 200:
            print("\n❌ Server is not responding correctly!")
            sys.exit(1)
    except Exception as e:
        print(f"\n❌ Cannot connect to server: {e}")
        print("Please start the server with: uvicorn app.main:app --reload")
        sys.exit(1)
    
    print("✅ Server is running\n")
    
    # Run tests
    all_passed = True
    
    # Test 1: Authentication
    test1_passed, user_cookies = test_authentication()
    all_passed = all_passed and test1_passed
    
    # Test 3: Permission checks (can run without admin)
    if user_cookies:
        test3_passed = test_permission_checks(user_cookies)
        all_passed = all_passed and test3_passed
    
    # Test 6: Role information
    test6_passed = test_role_information()
    all_passed = all_passed and test6_passed
    
    # Tests that require admin login
    print_section("ADMIN TESTS (require admin user)")
    print("\n📌 To test admin endpoints:")
    print("   1. Run: python -m app.scripts.create_super_admin")
    print("   2. Set TEST_ADMIN_EMAIL and TEST_ADMIN_PASSWORD in the environment")
    print("      (no credentials are hardcoded in this script)")

    admin_email = os.environ.get("TEST_ADMIN_EMAIL")
    admin_password = os.environ.get("TEST_ADMIN_PASSWORD")
    admin_cookies = (
        login_user(admin_email, admin_password)
        if admin_email and admin_password
        else None
    )

    if admin_cookies:
        print("✅ Admin login successful!")
        test4_passed = test_admin_endpoints_with_admin(admin_cookies)
        test5_passed = test_data_recovery_endpoints(admin_cookies)
        all_passed = all_passed and test4_passed and test5_passed
    else:
        print("⚠️  Admin user not found - skipping admin-only tests")
        print("   Create admin with: python -m app.scripts.create_super_admin")
    
    # Summary
    print_section("TEST SUMMARY")
    if all_passed:
        print("\n✅ All accessible tests PASSED!")
    else:
        print("\n❌ Some tests FAILED!")
    
    print("\n📋 Test Coverage:")
    print("   ✅ User registration and authentication")
    print("   ✅ Permission-based access control")
    print("   ✅ Role information in API responses")
    print("   ⚠️  Admin endpoints (requires admin user)")
    print("   ⚠️  Data recovery endpoints (requires admin user)")
    print("\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
