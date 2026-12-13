"""
Test suite for Items API endpoints
Tests all CRUD operations, item reordering, toggling, and data isolation.
"""

import os
import sys
import requests
from typing import Optional

# Add the app directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "app"))

# Configuration
BASE_URL = "http://localhost:8000/api"
TEST_EMAIL = "itemtest@example.com"
TEST_PASSWORD = "SecurePass123!"


class TestRunner:
    """Test runner for items endpoints"""
    
    def __init__(self):
        self.session = requests.Session()
        self.user_id: Optional[str] = None
        self.list_id: Optional[str] = None
        self.item_ids: list[str] = []
        self.tests_passed = 0
        self.tests_failed = 0
    
    def log(self, message: str):
        """Print test log message"""
        print(f"  {message}")
    
    def assert_equal(self, actual, expected, message: str):
        """Assert two values are equal"""
        if actual == expected:
            self.log(f"✓ {message}")
            self.tests_passed += 1
        else:
            self.log(f"✗ {message}")
            self.log(f"  Expected: {expected}")
            self.log(f"  Actual:   {actual}")
            self.tests_failed += 1
    
    def assert_true(self, condition: bool, message: str):
        """Assert condition is true"""
        if condition:
            self.log(f"✓ {message}")
            self.tests_passed += 1
        else:
            self.log(f"✗ {message}")
            self.tests_failed += 1
    
    def setup(self):
        """Setup: Register user and create a test list"""
        print("\n" + "="*60)
        print("SETUP: Creating test user and list")
        print("="*60)
        
        # Register user
        response = self.session.post(
            f"{BASE_URL}/auth/register",
            json={
                "email": TEST_EMAIL,
                "password": TEST_PASSWORD,
                "name": "Item Test User"
            }
        )
        
        if response.status_code == 201:
            self.log(f"✓ User registered")
            # Login to get user_id
            response = self.session.post(
                f"{BASE_URL}/auth/login",
                json={"email": TEST_EMAIL, "password": TEST_PASSWORD}
            )
            data = response.json()
            self.user_id = data["user_id"]
            self.log(f"✓ User logged in: {self.user_id}")
        elif response.status_code == 400 and "already registered" in response.text:
            # Login if already exists
            response = self.session.post(
                f"{BASE_URL}/auth/login",
                json={"email": TEST_EMAIL, "password": TEST_PASSWORD}
            )
            self.user_id = response.json()["user_id"]
            self.log(f"✓ User logged in: {self.user_id}")
        else:
            self.log(f"✗ Failed to setup user: {response.text}")
            return False
        
        # Create test list
        response = self.session.post(
            f"{BASE_URL}/lists",
            json={"name": "Items Test List"}
        )
        
        if response.status_code == 201:
            self.list_id = response.json()["id"]
            self.log(f"✓ List created: {self.list_id}")
            return True
        else:
            self.log(f"✗ Failed to create list: {response.text}")
            return False
    
    def test_create_item(self):
        """Test creating a new item"""
        print("\n" + "="*60)
        print("TEST: Create Item")
        print("="*60)
        
        response = self.session.post(
            f"{BASE_URL}/lists/{self.list_id}/items",
            json={"text": "First test item", "position": 0}
        )
        
        self.assert_equal(response.status_code, 201, "Status code is 201")
        
        data = response.json()
        self.assert_true("id" in data, "Response contains item ID")
        self.assert_equal(data["text"], "First test item", "Item text matches")
        self.assert_equal(data["is_done"], False, "Item is not done by default")
        self.assert_equal(data["position"], 0, "Item position is correct")
        self.assert_equal(data["list_id"], self.list_id, "List ID matches")
        
        self.item_ids.append(data["id"])
    
    def test_create_multiple_items(self):
        """Test creating multiple items"""
        print("\n" + "="*60)
        print("TEST: Create Multiple Items")
        print("="*60)
        
        items_to_create = [
            "Second test item",
            "Third test item",
            "Fourth test item"
        ]
        
        for text in items_to_create:
            response = self.session.post(
                f"{BASE_URL}/lists/{self.list_id}/items",
                json={"text": text}
            )
            
            self.assert_equal(response.status_code, 201, f"Created: {text}")
            self.item_ids.append(response.json()["id"])
        
        self.log(f"Total items created: {len(self.item_ids)}")
    
    def test_get_list_items(self):
        """Test retrieving all items in a list"""
        print("\n" + "="*60)
        print("TEST: Get List Items")
        print("="*60)
        
        response = self.session.get(f"{BASE_URL}/lists/{self.list_id}/items")
        
        self.assert_equal(response.status_code, 200, "Status code is 200")
        
        data = response.json()
        self.assert_true("items" in data, "Response contains items array")
        self.assert_equal(data["total_count"], 4, "Total count is 4")
        self.assert_equal(data["done_count"], 0, "Done count is 0")
        self.assert_equal(data["pending_count"], 4, "Pending count is 4")
        self.assert_equal(len(data["items"]), 4, "Items array has 4 items")
    
    def test_get_item_by_id(self):
        """Test retrieving a specific item"""
        print("\n" + "="*60)
        print("TEST: Get Item by ID")
        print("="*60)
        
        item_id = self.item_ids[0]
        response = self.session.get(
            f"{BASE_URL}/lists/{self.list_id}/items/{item_id}"
        )
        
        self.assert_equal(response.status_code, 200, "Status code is 200")
        
        data = response.json()
        self.assert_equal(data["id"], item_id, "Item ID matches")
        self.assert_equal(data["text"], "First test item", "Item text matches")
    
    def test_update_item(self):
        """Test updating an item"""
        print("\n" + "="*60)
        print("TEST: Update Item")
        print("="*60)
        
        item_id = self.item_ids[0]
        response = self.session.put(
            f"{BASE_URL}/lists/{self.list_id}/items/{item_id}",
            json={"text": "Updated first item", "is_done": True}
        )
        
        self.assert_equal(response.status_code, 200, "Status code is 200")
        
        data = response.json()
        self.assert_equal(data["text"], "Updated first item", "Item text updated")
        self.assert_equal(data["is_done"], True, "Item marked as done")
    
    def test_toggle_item(self):
        """Test toggling item completion status"""
        print("\n" + "="*60)
        print("TEST: Toggle Item")
        print("="*60)
        
        item_id = self.item_ids[1]
        
        # Toggle to done
        response = self.session.patch(
            f"{BASE_URL}/lists/{self.list_id}/items/{item_id}/toggle",
            json={"is_done": True}
        )
        
        self.assert_equal(response.status_code, 200, "Status code is 200 (toggle on)")
        self.assert_equal(response.json()["is_done"], True, "Item toggled to done")
        
        # Toggle back to not done
        response = self.session.patch(
            f"{BASE_URL}/lists/{self.list_id}/items/{item_id}/toggle",
            json={"is_done": False}
        )
        
        self.assert_equal(response.status_code, 200, "Status code is 200 (toggle off)")
        self.assert_equal(response.json()["is_done"], False, "Item toggled to not done")
    
    def test_reorder_items(self):
        """Test reordering items in a list"""
        print("\n" + "="*60)
        print("TEST: Reorder Items")
        print("="*60)
        
        # Reverse the order
        new_order = list(reversed(self.item_ids))
        
        response = self.session.post(
            f"{BASE_URL}/lists/{self.list_id}/items/reorder",
            json={"item_ids": new_order}
        )
        
        self.assert_equal(response.status_code, 200, "Status code is 200")
        
        data = response.json()
        returned_ids = [item["id"] for item in data["items"]]
        self.assert_equal(returned_ids, new_order, "Items returned in new order")
        
        # Verify positions are updated
        for i, item in enumerate(data["items"]):
            self.assert_equal(item["position"], i, f"Item {i} has correct position")
    
    def test_delete_item(self):
        """Test deleting an item"""
        print("\n" + "="*60)
        print("TEST: Delete Item")
        print("="*60)
        
        item_id = self.item_ids[-1]
        response = self.session.delete(
            f"{BASE_URL}/lists/{self.list_id}/items/{item_id}"
        )
        
        self.assert_equal(response.status_code, 200, "Status code is 200")
        self.assert_true(
            "deleted successfully" in response.json()["message"],
            "Success message received"
        )
        
        # Verify item is deleted
        response = self.session.get(
            f"{BASE_URL}/lists/{self.list_id}/items/{item_id}"
        )
        self.assert_equal(response.status_code, 404, "Deleted item returns 404")
        
        # Remove from our list
        self.item_ids.remove(item_id)
    
    def test_data_isolation(self):
        """Test that users can't access each other's items"""
        print("\n" + "="*60)
        print("TEST: Data Isolation")
        print("="*60)
        
        # Create second user
        second_session = requests.Session()
        response = second_session.post(
            f"{BASE_URL}/auth/register",
            json={
                "email": "itemtest2@example.com",
                "password": TEST_PASSWORD,
                "name": "Second Item Test User"
            }
        )
        
        if response.status_code != 201:
            # Try login if already exists
            second_session.post(
                f"{BASE_URL}/auth/login",
                json={"email": "itemtest2@example.com", "password": TEST_PASSWORD}
            )
        
        # Try to access first user's items
        response = second_session.get(
            f"{BASE_URL}/lists/{self.list_id}/items"
        )
        
        self.assert_true(
            response.status_code in [401, 404],
            "Second user cannot access first user's list items (401 or 404)"
        )
        
        # Try to access specific item
        response = second_session.get(
            f"{BASE_URL}/lists/{self.list_id}/items/{self.item_ids[0]}"
        )
        
        self.assert_true(
            response.status_code in [401, 404],
            "Second user cannot access first user's specific item (401 or 404)"
        )
    
    def test_validation(self):
        """Test input validation"""
        print("\n" + "="*60)
        print("TEST: Input Validation")
        print("="*60)
        
        # Test empty text
        response = self.session.post(
            f"{BASE_URL}/lists/{self.list_id}/items",
            json={"text": "   "}
        )
        self.assert_equal(
            response.status_code, 422,
            "Empty text rejected (whitespace only)"
        )
        
        # Test text too long
        response = self.session.post(
            f"{BASE_URL}/lists/{self.list_id}/items",
            json={"text": "x" * 1001}
        )
        self.assert_equal(
            response.status_code, 422,
            "Text exceeding 1000 characters rejected"
        )
        
        # Test negative position
        response = self.session.post(
            f"{BASE_URL}/lists/{self.list_id}/items",
            json={"text": "Test", "position": -1}
        )
        self.assert_equal(
            response.status_code, 422,
            "Negative position rejected"
        )
    
    def test_authentication_required(self):
        """Test that authentication is required"""
        print("\n" + "="*60)
        print("TEST: Authentication Required")
        print("="*60)
        
        unauthenticated_session = requests.Session()
        
        # Try to create item without auth
        response = unauthenticated_session.post(
            f"{BASE_URL}/lists/{self.list_id}/items",
            json={"text": "Test"}
        )
        self.assert_equal(
            response.status_code, 401,
            "Creating item requires authentication"
        )
        
        # Try to get items without auth
        response = unauthenticated_session.get(
            f"{BASE_URL}/lists/{self.list_id}/items"
        )
        self.assert_equal(
            response.status_code, 401,
            "Getting items requires authentication"
        )
    
    def test_counts_after_changes(self):
        """Test that counts update correctly after item changes"""
        print("\n" + "="*60)
        print("TEST: Counts After Changes")
        print("="*60)
        
        # Mark all items as done
        for item_id in self.item_ids:
            self.session.patch(
                f"{BASE_URL}/lists/{self.list_id}/items/{item_id}/toggle",
                json={"is_done": True}
            )
        
        # Get items and check counts
        response = self.session.get(f"{BASE_URL}/lists/{self.list_id}/items")
        data = response.json()
        
        self.assert_equal(
            data["done_count"], len(self.item_ids),
            f"All {len(self.item_ids)} items marked as done"
        )
        self.assert_equal(data["pending_count"], 0, "No pending items")
        
        # Test include_done filter
        response = self.session.get(
            f"{BASE_URL}/lists/{self.list_id}/items?include_done=false"
        )
        data = response.json()
        
        self.assert_equal(
            len(data["items"]), 0,
            "No items returned when include_done=false"
        )
    
    def cleanup(self):
        """Cleanup: Delete test list"""
        print("\n" + "="*60)
        print("CLEANUP: Removing test data")
        print("="*60)
        
        response = self.session.delete(f"{BASE_URL}/lists/{self.list_id}")
        
        if response.status_code == 200:
            self.log("✓ Test list deleted (items cascade-deleted)")
        else:
            self.log(f"✗ Failed to delete list: {response.text}")
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*60)
        print("TEST SUMMARY")
        print("="*60)
        total = self.tests_passed + self.tests_failed
        print(f"Total tests: {total}")
        print(f"Passed: {self.tests_passed}")
        print(f"Failed: {self.tests_failed}")
        
        if self.tests_failed == 0:
            print("\n✓ ALL TESTS PASSED!")
        else:
            print(f"\n✗ {self.tests_failed} TEST(S) FAILED")
        print("="*60)
    
    def run_all_tests(self):
        """Run all tests in sequence"""
        if not self.setup():
            print("\n✗ Setup failed. Cannot proceed with tests.")
            return
        
        try:
            self.test_create_item()
            self.test_create_multiple_items()
            self.test_get_list_items()
            self.test_get_item_by_id()
            self.test_update_item()
            self.test_toggle_item()
            self.test_reorder_items()
            self.test_delete_item()
            self.test_data_isolation()
            self.test_validation()
            self.test_authentication_required()
            self.test_counts_after_changes()
        finally:
            self.cleanup()
            self.print_summary()


if __name__ == "__main__":
    print("\n" + "="*60)
    print("IBList Items API Test Suite")
    print("="*60)
    print(f"Testing against: {BASE_URL}")
    print("Make sure the server is running on http://localhost:8000")
    print("="*60)
    
    runner = TestRunner()
    runner.run_all_tests()
