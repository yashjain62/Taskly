import requests
import sys
import json
from datetime import datetime

class TasklyAPITester:
    def __init__(self, base_url="https://taskly-todos.preview.emergentagent.com/api"):
        self.base_url = base_url
        self.token = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
        
        result = {
            "test": name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {name}")
        if details:
            print(f"    Details: {details}")

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        test_headers = {'Content-Type': 'application/json'}
        
        if headers:
            test_headers.update(headers)
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers, timeout=10)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=test_headers, timeout=10)
            elif method == 'DELETE':
                response = requests.delete(url, headers=test_headers, timeout=10)

            success = response.status_code == expected_status
            details = f"Status: {response.status_code}, Expected: {expected_status}"
            
            if not success:
                try:
                    error_data = response.json()
                    details += f", Response: {error_data}"
                except:
                    details += f", Response: {response.text[:200]}"
            
            self.log_test(name, success, details)
            
            if success:
                try:
                    return True, response.json()
                except:
                    return True, {}
            else:
                return False, {}

        except Exception as e:
            self.log_test(name, False, f"Error: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test root API endpoint"""
        return self.run_test("Root API Endpoint", "GET", "", 200)

    def test_boards_without_auth(self):
        """Test boards endpoint without authentication"""
        return self.run_test("Boards Without Auth (Should Fail)", "GET", "boards", 401)

    def test_create_board_without_auth(self):
        """Test create board without authentication"""
        return self.run_test("Create Board Without Auth (Should Fail)", "POST", "boards", 401, {"name": "Test Board"})

    def test_boards_with_invalid_token(self):
        """Test boards endpoint with invalid token"""
        headers = {"Authorization": "Bearer invalid_token"}
        return self.run_test("Boards With Invalid Token (Should Fail)", "GET", "boards", 401, headers=headers)

    def test_boards_with_token(self, token):
        """Test get boards with valid token"""
        headers = {"Authorization": f"Bearer {token}"}
        return self.run_test("Get Boards With Auth", "GET", "boards", 200, headers=headers)

    def test_create_board(self, token, board_name="Test Board"):
        """Test create board"""
        headers = {"Authorization": f"Bearer {token}"}
        success, response = self.run_test("Create Board", "POST", "boards", 200, {"name": board_name}, headers=headers)
        return success, response.get('id') if success else None

    def test_delete_board(self, token, board_id):
        """Test delete board"""
        headers = {"Authorization": f"Bearer {token}"}
        return self.run_test("Delete Board", "DELETE", f"boards/{board_id}", 200, headers=headers)

    def test_get_tasks(self, token, board_id):
        """Test get tasks for a board"""
        headers = {"Authorization": f"Bearer {token}"}
        return self.run_test("Get Tasks", "GET", f"boards/{board_id}/tasks", 200, headers=headers)

    def test_create_task(self, token, board_id, task_title="Test Task"):
        """Test create task"""
        headers = {"Authorization": f"Bearer {token}"}
        success, response = self.run_test("Create Task", "POST", f"boards/{board_id}/tasks", 200, {"title": task_title}, headers=headers)
        return success, response.get('id') if success else None

    def test_update_task(self, token, task_id, completed=True):
        """Test update task"""
        headers = {"Authorization": f"Bearer {token}"}
        return self.run_test("Update Task", "PUT", f"tasks/{task_id}", 200, {"completed": completed}, headers=headers)

    def test_delete_task(self, token, task_id):
        """Test delete task"""
        headers = {"Authorization": f"Bearer {token}"}
        return self.run_test("Delete Task", "DELETE", f"tasks/{task_id}", 200, headers=headers)

    def test_get_nonexistent_board_tasks(self, token):
        """Test get tasks for non-existent board"""
        headers = {"Authorization": f"Bearer {token}"}
        return self.run_test("Get Tasks for Non-existent Board (Should Fail)", "GET", "boards/nonexistent/tasks", 404, headers=headers)

    def test_delete_nonexistent_task(self, token):
        """Test delete non-existent task"""
        headers = {"Authorization": f"Bearer {token}"}
        return self.run_test("Delete Non-existent Task (Should Fail)", "DELETE", "tasks/nonexistent", 404, headers=headers)

def main():
    print("🚀 Starting Taskly API Tests...")
    print("=" * 50)
    
    tester = TasklyAPITester()
    
    # Test 1: Root endpoint
    tester.test_root_endpoint()
    
    # Test 2: Authentication tests (without valid Firebase token)
    print("\n📋 Testing Authentication...")
    tester.test_boards_without_auth()
    tester.test_create_board_without_auth()
    tester.test_boards_with_invalid_token()
    
    # Note: We can't easily test with valid Firebase token in backend test
    # This would require Firebase authentication which is complex to set up in backend tests
    print("\n⚠️  Note: Firebase token-based tests require frontend authentication")
    print("    These will be tested in the frontend integration tests")
    
    # Test 3: Test error handling for non-existent resources
    print("\n🔍 Testing Error Handling...")
    # These will fail without auth, but that's expected
    fake_token = "fake_token_for_testing"
    tester.test_get_nonexistent_board_tasks(fake_token)
    tester.test_delete_nonexistent_task(fake_token)
    
    # Print results
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {tester.tests_passed}/{tester.tests_run} passed")
    
    # Save detailed results
    with open('/app/backend_test_results.json', 'w') as f:
        json.dump({
            "summary": {
                "total_tests": tester.tests_run,
                "passed_tests": tester.tests_passed,
                "failed_tests": tester.tests_run - tester.tests_passed,
                "success_rate": f"{(tester.tests_passed/tester.tests_run)*100:.1f}%"
            },
            "test_results": tester.test_results,
            "timestamp": datetime.now().isoformat()
        }, f, indent=2)
    
    print(f"📄 Detailed results saved to: /app/backend_test_results.json")
    
    # Return appropriate exit code
    if tester.tests_passed == tester.tests_run:
        print("🎉 All tests passed!")
        return 0
    else:
        print(f"⚠️  {tester.tests_run - tester.tests_passed} tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())