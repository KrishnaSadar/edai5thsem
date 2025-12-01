import requests
import json

# Test the LLM service directly
print("=" * 60)
print("Testing RAG + Agentic Workflow System")
print("=" * 60)

# Test 1: Check if LLM server is running
print("\n1. Checking LLM Server Status...")
try:
    response = requests.get("http://localhost:8000/")
    print(f"   ✅ LLM Server is running")
except Exception as e:
    print(f"   ❌ LLM Server error: {e}")
    exit(1)

# Test 2: Check if Backend server is running
print("\n2. Checking Backend Server Status...")
try:
    response = requests.get("http://localhost:5000/")
    print(f"   ✅ Backend Server is running")
    print(f"   Response: {response.text}")
except Exception as e:
    print(f"   ❌ Backend Server error: {e}")
    exit(1)

# Test 3: Test the RAG endpoint with sample_sales_data.csv
print("\n3. Testing RAG Pipeline with sample_sales_data.csv...")
try:
    payload = {
        "file_path": ".\\files\\sample_sales_data.csv",
        "prompt": "What products are in this dataset? Give me a summary."
    }
    
    print(f"   Sending request to: http://localhost:8000/analyze-file-with-prompt/")
    print(f"   Payload: {json.dumps(payload, indent=2)}")
    
    response = requests.post(
        "http://localhost:8000/analyze-file-with-prompt/",
        json=payload,
        timeout=60
    )
    
    if response.status_code == 200:
        print(f"   ✅ Request successful!")
        result = response.json()
        print(f"\n   Response:")
        print(f"   {json.dumps(result, indent=2)}")
    else:
        print(f"   ❌ Request failed with status {response.status_code}")
        print(f"   Error: {response.text}")
        
except Exception as e:
    print(f"   ❌ Error: {e}")

print("\n" + "=" * 60)
print("Test Complete")
print("=" * 60)
