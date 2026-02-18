"""Test script to debug chat completion API."""

import requests
import json

base_url = "http://192.168.1.139:52415"

# Test 1: Simple chat completion (non-streaming)
print("Test 1: Non-streaming chat completion")
print("=" * 50)

payload = {
    "model": "mlx-community/Llama-3.2-1B-Instruct-4bit",
    "messages": [
        {"role": "user", "content": "Say hello"}
    ],
    "stream": False,
    "temperature": 0.7,
    "max_tokens": 100
}

try:
    response = requests.post(
        f"{base_url}/v1/chat/completions",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    if response.status_code == 200:
        print("✅ Non-streaming works!")
    else:
        print(f"❌ Error: {response.status_code}")
        print(f"Response body: {response.text}")
except Exception as e:
    print(f"❌ Exception: {e}")

print("\n")

# Test 2: Streaming chat completion
print("Test 2: Streaming chat completion")
print("=" * 50)

payload["stream"] = True

try:
    response = requests.post(
        f"{base_url}/v1/chat/completions",
        json=payload,
        headers={"Content-Type": "application/json"},
        stream=True
    )
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        print("Response chunks:")
        for line in response.iter_lines():
            if line:
                print(f"  {line.decode('utf-8')}")
        print("✅ Streaming works!")
    else:
        print(f"❌ Error: {response.status_code}")
        print(f"Response body: {response.text}")
except Exception as e:
    print(f"❌ Exception: {e}")
