"""
Simple script to test the LMS API
Run this after starting the server to verify everything is working
"""
import requests
import json

BASE_URL = "http://localhost:8000"


def print_response(title, response):
    """Pretty print API response"""
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(f"Status Code: {response.status_code}")
    try:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except:
        print(f"Response: {response.text}")


def test_health_check():
    """Test health check endpoint"""
    response = requests.get(f"{BASE_URL}/health")
    print_response("Health Check", response)
    return response.status_code == 200


def test_register_user(email, password, full_name, role):
    """Test user registration"""
    data = {
        "email": email,
        "password": password,
        "full_name": full_name,
        "role": role
    }
    response = requests.post(f"{BASE_URL}/api/auth/register", json=data)
    print_response(f"Register {role}", response)
    return response.status_code in [200, 201]


def test_login(email, password):
    """Test user login"""
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        params={"email": email, "password": password}
    )
    print_response("Login", response)
    
    if response.status_code == 200:
        return response.json().get("access_token")
    return None


def test_create_course(token, title):
    """Test course creation"""
    data = {
        "title": title,
        "description": "Test course description",
        "level": "beginner",
        "status": "published"
    }
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(f"{BASE_URL}/api/courses", json=data, headers=headers)
    print_response("Create Course", response)
    
    if response.status_code in [200, 201]:
        return response.json().get("id")
    return None


def test_list_courses():
    """Test listing courses"""
    response = requests.get(f"{BASE_URL}/api/courses")
    print_response("List Courses", response)
    return response.status_code == 200


def test_enroll_in_course(token, course_id):
    """Test course enrollment"""
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(
        f"{BASE_URL}/api/courses/{course_id}/enroll",
        headers=headers
    )
    print_response("Enroll in Course", response)
    return response.status_code in [200, 201]


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("LMS API Test Suite")
    print("="*60)
    print("\nMake sure the server is running at http://localhost:8000")
    print("Press Enter to continue...")
    input()
    
    results = []
    
    # Test 1: Health Check
    print("\n\n TEST 1: Health Check")
    results.append(("Health Check", test_health_check()))
    
    # Test 2: Register Instructor
    print("\n\n TEST 2: Register Instructor")
    instructor_email = "test_instructor@example.com"
    instructor_password = "password123"
    results.append(("Register Instructor", test_register_user(
        instructor_email, 
        instructor_password,
        "Test Instructor",
        "instructor"
    )))
    
    # Test 3: Register Student
    print("\n\n TEST 3: Register Student")
    student_email = "test_student@example.com"
    student_password = "password123"
    results.append(("Register Student", test_register_user(
        student_email,
        student_password,
        "Test Student",
        "student"
    )))
    
    # Test 4: Login as Instructor
    print("\n\n TEST 4: Login as Instructor")
    instructor_token = test_login(instructor_email, instructor_password)
    results.append(("Login Instructor", instructor_token is not None))
    
    # Test 5: Login as Student
    print("\n\n TEST 5: Login as Student")
    student_token = test_login(student_email, student_password)
    results.append(("Login Student", student_token is not None))
    
    if instructor_token:
        # Test 6: Create Course
        print("\n\n TEST 6: Create Course")
        course_id = test_create_course(instructor_token, "Test Python Course")
        results.append(("Create Course", course_id is not None))
        
        # Test 7: List Courses
        print("\n\n TEST 7: List Courses")
        results.append(("List Courses", test_list_courses()))
        
        if student_token and course_id:
            # Test 8: Enroll in Course
            print("\n\n TEST 8: Enroll in Course")
            results.append(("Enroll in Course", test_enroll_in_course(student_token, course_id)))
    
    # Print Summary
    print("\n\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status} - {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Your LMS API is working correctly!")
    else:
        print("\n⚠️  Some tests failed. Check the output above for details.")
        print("Note: Registration failures are normal if users already exist.")


if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Could not connect to the API server.")
        print("Make sure the server is running at http://localhost:8000")
        print("\nStart the server with: uvicorn app.main:app --reload")
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()

