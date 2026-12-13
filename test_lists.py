"""
Test script for to-do lists functionality (Phase 3)
"""
import httpx

BASE_URL = "http://localhost:8000"

def test_lists_flow():
    print("=" * 60)
    print("Testing IBList - To-Do Lists (Phase 3)")
    print("=" * 60)
    
    # Setup: Register and login
    print("\n[Setup] Registering and logging in...")
    register_data = {
        "name": "List Test User",
        "email": "listtest@example.com",
        "password": "password123"
    }
    httpx.post(f"{BASE_URL}/api/auth/register", json=register_data)
    
    login_response = httpx.post(
        f"{BASE_URL}/api/auth/login",
        json={"email": "listtest@example.com", "password": "password123"}
    )
    cookies = login_response.cookies
    print("   ✓ User authenticated")
    
    # Test 1: Create a list
    print("\n1. Creating a new list...")
    response = httpx.post(
        f"{BASE_URL}/api/lists",
        json={"name": "Groceries"},
        cookies=cookies
    )
    print(f"   Status: {response.status_code}")
    list_data = response.json()
    print(f"   List created: '{list_data['name']}' (ID: {list_data['id'][:8]}...)")
    print(f"   Open items: {list_data['open_items_count']}")
    assert response.status_code == 201
    list_id = list_data["id"]
    
    # Test 2: Create another list
    print("\n2. Creating another list...")
    response = httpx.post(
        f"{BASE_URL}/api/lists",
        json={"name": "Work Tasks"},
        cookies=cookies
    )
    assert response.status_code == 201
    list2_id = response.json()["id"]
    print(f"   ✓ Second list created: 'Work Tasks'")
    
    # Test 3: Create a third list
    print("\n3. Creating a third list...")
    response = httpx.post(
        f"{BASE_URL}/api/lists",
        json={"name": "Personal Projects"},
        cookies=cookies
    )
    assert response.status_code == 201
    list3_id = response.json()["id"]
    print(f"   ✓ Third list created: 'Personal Projects'")
    
    # Test 4: Get all lists
    print("\n4. Getting all lists...")
    response = httpx.get(f"{BASE_URL}/api/lists", cookies=cookies)
    lists = response.json()
    print(f"   Status: {response.status_code}")
    print(f"   Total lists: {len(lists)}")
    for idx, lst in enumerate(lists, 1):
        print(f"   {idx}. {lst['name']} (open items: {lst['open_items_count']})")
    assert response.status_code == 200
    assert len(lists) >= 3
    
    # Test 5: Get single list
    print("\n5. Getting single list details...")
    response = httpx.get(f"{BASE_URL}/api/lists/{list_id}", cookies=cookies)
    print(f"   Status: {response.status_code}")
    list_detail = response.json()
    print(f"   List: '{list_detail['name']}'")
    print(f"   Created: {list_detail['created_at']}")
    print(f"   Items count: {len(list_detail['items'])}")
    assert response.status_code == 200
    assert list_detail['name'] == 'Groceries'
    
    # Test 6: Update list name
    print("\n6. Updating list name...")
    response = httpx.put(
        f"{BASE_URL}/api/lists/{list_id}",
        json={"name": "Grocery Shopping - Updated"},
        cookies=cookies
    )
    print(f"   Status: {response.status_code}")
    updated_list = response.json()
    print(f"   Old name: 'Groceries'")
    print(f"   New name: '{updated_list['name']}'")
    assert response.status_code == 200
    assert updated_list["name"] == "Grocery Shopping - Updated"
    
    # Test 7: Try to access another user's list (should fail)
    print("\n7. Testing data isolation (accessing wrong user's list)...")
    # Create another user
    other_user = {
        "name": "Other User",
        "email": "other@example.com",
        "password": "password123"
    }
    httpx.post(f"{BASE_URL}/api/auth/register", json=other_user)
    other_login = httpx.post(
        f"{BASE_URL}/api/auth/login",
        json={"email": "other@example.com", "password": "password123"}
    )
    other_cookies = other_login.cookies
    
    # Try to access first user's list
    response = httpx.get(f"{BASE_URL}/api/lists/{list_id}", cookies=other_cookies)
    print(f"   Status: {response.status_code}")
    assert response.status_code == 404
    print("   ✓ Data isolation working - unauthorized access blocked")
    
    # Test 8: Try to update another user's list (should fail)
    print("\n8. Testing update isolation...")
    response = httpx.put(
        f"{BASE_URL}/api/lists/{list_id}",
        json={"name": "Hacked Name"},
        cookies=other_cookies
    )
    print(f"   Status: {response.status_code}")
    assert response.status_code == 404
    print("   ✓ Update isolation working - unauthorized update blocked")
    
    # Test 9: Try to delete another user's list (should fail)
    print("\n9. Testing delete isolation...")
    response = httpx.delete(f"{BASE_URL}/api/lists/{list_id}", cookies=other_cookies)
    print(f"   Status: {response.status_code}")
    assert response.status_code == 404
    print("   ✓ Delete isolation working - unauthorized delete blocked")
    
    # Test 10: Delete a list
    print("\n10. Deleting a list...")
    response = httpx.delete(f"{BASE_URL}/api/lists/{list2_id}", cookies=cookies)
    print(f"   Status: {response.status_code}")
    delete_response = response.json()
    print(f"   {delete_response['message']}")
    assert response.status_code == 200
    
    # Verify deletion
    response = httpx.get(f"{BASE_URL}/api/lists/{list2_id}", cookies=cookies)
    assert response.status_code == 404
    print("   ✓ List successfully deleted")
    
    # Test 11: Try to create list with empty name (should fail)
    print("\n11. Testing validation - empty list name...")
    response = httpx.post(
        f"{BASE_URL}/api/lists",
        json={"name": "   "},
        cookies=cookies
    )
    print(f"   Status: {response.status_code}")
    assert response.status_code == 422
    print("   ✓ Empty name validation working")
    
    # Test 12: Try to create list with very long name (should fail)
    print("\n12. Testing validation - name too long...")
    long_name = "A" * 300
    response = httpx.post(
        f"{BASE_URL}/api/lists",
        json={"name": long_name},
        cookies=cookies
    )
    print(f"   Status: {response.status_code}")
    assert response.status_code == 422
    print("   ✓ Name length validation working")
    
    # Test 13: Access lists without authentication (should fail)
    print("\n13. Testing authentication requirement...")
    response = httpx.get(f"{BASE_URL}/api/lists")
    print(f"   Status: {response.status_code}")
    assert response.status_code == 401
    print("   ✓ Authentication required - unauthenticated access blocked")
    
    # Test 14: Verify remaining lists
    print("\n14. Verifying final list count...")
    response = httpx.get(f"{BASE_URL}/api/lists", cookies=cookies)
    lists = response.json()
    print(f"   Remaining lists: {len(lists)}")
    for lst in lists:
        print(f"   - {lst['name']}")
    # Should have at least 2 lists: "Grocery Shopping - Updated" and "Personal Projects"
    # (may have more from previous test runs - soft delete is working correctly)
    assert len(lists) >= 2
    # Verify our specific test lists are present
    list_names = [lst['name'] for lst in lists]
    assert "Grocery Shopping - Updated" in list_names
    assert "Personal Projects" in list_names
    print(f"   ✓ Test lists verified ({len(lists)} total lists, including test data)")
    
    print("\n" + "=" * 60)
    print("✅ All list tests passed!")
    print("=" * 60)
    print("\nSummary:")
    print("  • List creation: ✅")
    print("  • List retrieval: ✅")
    print("  • List update: ✅")
    print("  • List deletion: ✅")
    print("  • User isolation: ✅")
    print("  • Input validation: ✅")
    print("  • Authentication: ✅")

if __name__ == "__main__":
    try:
        test_lists_flow()
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
