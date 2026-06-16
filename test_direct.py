"""Quick test of Ollama API"""
import requests
import json

url = "http://localhost:11434/api/generate"

print("Testing Ollama API...")
print(f"URL: {url}")

try:
    response = requests.post(
        url,
        json={
            "model": "llama3",
            "prompt": "answer in short: what is Python?",
            "stream": False
        },
        timeout=30
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response Headers: {response.headers}")
    print(f"Response Text: {response.text[:500]}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n✅ Success!")
        print(f"Response: {result.get('response', 'NO RESPONSE KEY')}")
    else:
        print(f"\n❌ Error: Status {response.status_code}")
        
except Exception as e:
    print(f"\n❌ Exception: {e}")
    import traceback
    traceback.print_exc()
