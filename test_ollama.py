"""
Test script to verify Ollama integration with Llama3
Run this to check if Ollama is working correctly
"""

import requests
import json

def test_ollama_connection():
    """Test if Ollama is running and accessible"""
    print("Testing Ollama connection...")
    
    ollama_url = "http://localhost:11434/api/generate"
    
    try:
        # Test with a simple prompt
        response = requests.post(
            ollama_url,
            json={
                "model": "llama3",
                "prompt": "answer in short: What is 2+2?",
                "stream": False
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            ai_response = result.get('response', '').strip()
            
            print("✅ Ollama is working!")
            print(f"Model: llama3")
            print(f"Response: {ai_response}")
            return True
        else:
            print(f"❌ Ollama returned status code: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to Ollama. Make sure Ollama is running.")
        print("   Start Ollama with: ollama serve")
        return False
    except requests.exceptions.Timeout:
        print("❌ Request timed out. Ollama might be slow or unresponsive.")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_chat_scenario():
    """Test a typical chat scenario"""
    print("\n" + "="*50)
    print("Testing chat scenario...")
    print("="*50)
    
    ollama_url = "http://localhost:11434/api/generate"
    
    test_messages = [
        "What is Python?",
        "Explain machine learning",
        "What is the capital of France?"
    ]
    
    for msg in test_messages:
        print(f"\n👤 User: {msg}")
        
        try:
            response = requests.post(
                ollama_url,
                json={
                    "model": "llama3",
                    "prompt": f"answer in short: {msg}",
                    "stream": False
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                ai_response = result.get('response', '').strip()
                print(f"🤖 AI: {ai_response}")
            else:
                print(f"❌ Error: Status {response.status_code}")
                
        except Exception as e:
            print(f"❌ Error: {e}")
            break

if __name__ == "__main__":
    print("="*50)
    print("Ollama + Llama3 Integration Test")
    print("="*50)
    
    if test_ollama_connection():
        test_chat_scenario()
    else:
        print("\n⚠️  Please ensure:")
        print("   1. Ollama is installed (https://ollama.ai)")
        print("   2. Ollama is running: ollama serve")
        print("   3. Llama3 model is pulled: ollama pull llama3")
