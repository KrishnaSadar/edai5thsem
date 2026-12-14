import requests
import json

url = "http://localhost:8000/analyze-file-with-prompt/"
payload = {
    "file_path": ".\\files\\1764395069111-indian-national-level-election.csv",
    "prompt": "Show me top 10 parties who got most votes"
}

print("Sending request...")
try:
    response = requests.post(url, json=payload, timeout=60)
    print(f"Status Code: {response.status_code}")
    print(f"\nResponse:")
    print(response.text[:1000])
except Exception as e:
    print(f"Error: {e}")
