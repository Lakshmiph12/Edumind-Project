"""
Quick test of the clear chat API
Run this after starting the Flask app
"""

import requests

# Test the API endpoint
url = "http://localhost:5000/api/chat/clear"

print("Testing /api/chat/clear endpoint...")
print("="*50)

# Test 1: POST with no body (should work now)
print("\nTest 1: POST with no JSON body")
try:
    response = requests.post(url)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
except Exception as e:
    print(f"Error: {e}")

# Test 2: POST with empty JSON
print("\nTest 2: POST with empty JSON")
try:
    response = requests.post(url, json={})
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
except Exception as e:
    print(f"Error: {e}")

# Test 3: POST with session_id
print("\nTest 3: POST with session_id")
try:
    response = requests.post(url, json={"session_id": "chat_1"})
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
except Exception as e:
    print(f"Error: {e}")

print("\n" + "="*50)
print("Note: All tests will return 401 (Not logged in) unless you have a session cookie")
print("That's expected! The important thing is NO 400 errors.")
