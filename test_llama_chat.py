"""Test the llama_chat module directly"""
from llama_chat import llama_chat

print("Testing llama_chat module...")
print("="*50)

# Test 1: Load model
print("\n1. Testing load_model()...")
result = llama_chat.load_model()
print(f"Result: {result}")

# Test 2: Generate response
print("\n2. Testing generate_response()...")
response = llama_chat.generate_response("What is Python?")
print(f"Response: {response}")

print("\n" + "="*50)
print("Test complete!")
