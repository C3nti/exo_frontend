"""Direct test of the exact API call being made."""

import requests
import json

base_url = "http://192.168.1.139:52415"

# Test with EXACT parameters that Streamlit would send
print("Testing with typical Streamlit parameters")
print("=" * 50)

# This simulates what the chat interface sends
payload = {
    "model": "mlx-community/Llama-3.2-1B-Instruct-4bit",
    "messages": [
        {"role": "user", "content": "Hello"}
    ],
    "stream": True,  # Note: Python True, not true
    "temperature": 0.7,
    "max_tokens": 2048
}

print("Payload being sent:")
print(json.dumps(payload, indent=2))
print()

try:
    response = requests.post(
        f"{base_url}/v1/chat/completions",
        json=payload,
        headers={"Content-Type": "application/json"},
        stream=True
    )
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        print("✅ Success! Streaming response:")
        count = 0
        for line in response.iter_lines():
            if line:
                decoded = line.decode('utf-8')
                print(f"  {decoded}")
                count += 1
                if count > 10:  # Limit output
                    print("  ... (truncated)")
                    break
    else:
        print(f"❌ Error {response.status_code}")
        print("Response headers:", dict(response.headers))
        print("Response body:", response.text)
        
except Exception as e:
    print(f"❌ Exception: {type(e).__name__}: {e}")

print("\n" + "=" * 50)
print("Testing with stream=False (lowercase)")
print("=" * 50)

# Test if the issue is with boolean capitalization
payload2 = {
    "model": "mlx-community/Llama-3.2-1B-Instruct-4bit",
    "messages": [
        {"role": "user", "content": "Hello"}
    ],
    "stream": False,
    "temperature": 0.7,
    "max_tokens": 2048
}

try:
    response = requests.post(
        f"{base_url}/v1/chat/completions",
        json=payload2,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        print("✅ Non-streaming works!")
        data = response.json()
        print("Response:", json.dumps(data, indent=2)[:500])
    else:
        print(f"❌ Error {response.status_code}")
        print("Response body:", response.text)
        
except Exception as e:
    print(f"❌ Exception: {type(e).__name__}: {e}")
