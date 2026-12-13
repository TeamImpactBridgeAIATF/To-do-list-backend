"""
Quick test script for authentication endpoints
"""
import httpx

BASE_URL = "http://localhost:8000"

def test_auth_flow():
    print("=" * 60)
    print("Testing IBList Authentication Flow")
    print("=" * 60)
    
    # Test 1: Register a new user
    print("\n1. Testing user registration...")
    register_data = {
        "name": "Test User",
        "email": "test@example.com",
        "password": "password123"
    }
    
    response = httpx.post(f"{BASE_URL}/api/auth/register", json=register_data)
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")
    assert response.status_code == 201, "Registration should succeed"
    
    # Test 2: Try to register same email (should fail)
    print("\n2. Testing duplicate registration (should fail)...")
    response = httpx.post(f"{BASE_URL}/api/auth/register", json=register_data)
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")
    assert response.status_code == 400, "Duplicate email should be rejected"
    
    # Test 3: Login with correct credentials
    print("\n3. Testing login with correct credentials...")
    login_data = {
        "email": "test@example.com",
        "password": "password123"
    }
    
    response = httpx.post(f"{BASE_URL}/api/auth/login", json=login_data)
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")
    assert response.status_code == 200, "Login should succeed"
    
    # Store cookies for authenticated requests
    cookies = response.cookies
    access_token = cookies.get("access_token")
    print(f"   Access token received: {access_token[:30]}...")
    
    # Test 4: Get current user info (authenticated)
    print("\n4. Testing /me endpoint (authenticated)...")
    response = httpx.get(f"{BASE_URL}/api/auth/me", cookies=cookies)
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")
    assert response.status_code == 200, "Should get user info"
    
    # Test 5: Try to access /me without authentication
    print("\n5. Testing /me endpoint (unauthenticated - should fail)...")
    response = httpx.get(f"{BASE_URL}/api/auth/me")
    print(f"   Status: {response.status_code}")
    assert response.status_code == 401, "Should be unauthorized"
    
    # Test 6: Login with wrong password
    print("\n6. Testing login with wrong password (should fail)...")
    wrong_login = {
        "email": "test@example.com",
        "password": "wrongpassword"
    }
    response = httpx.post(f"{BASE_URL}/api/auth/login", json=wrong_login)
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")
    assert response.status_code == 401, "Wrong password should be rejected"
    
    # Test 7: Logout
    print("\n7. Testing logout...")
    response = httpx.post(f"{BASE_URL}/api/auth/logout", cookies=cookies)
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")
    assert response.status_code == 200, "Logout should succeed"
    
    print("\n" + "=" * 60)
    print("✅ All authentication tests passed!")
    print("=" * 60)

if __name__ == "__main__":
    try:
        test_auth_flow()
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
    except Exception as e:
        print(f"\n❌ Error: {e}")
