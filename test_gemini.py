import requests
import json
import time

url = "http://127.0.0.1:8000/api/query/natural-language"
payload = {
    "query": "Explain what 2900003 float is measuring",
    "session_id": "test_session_gemini",
    "max_results": 10
}

print("Waiting for backend to fully start...")
time.sleep(5)

try:
    print(f"Sending request to {url}...")
    # Longer timeout for first Gemini call
    response = requests.post(url, json=payload, timeout=30)
    print(f"Status: {response.status_code}")
    if response.status_code != 200:
        print(f"Error: {response.text}")
    else:
        print("Response received!")
        data = response.json()
        print(f"Answer: {data.get('answer')}")
        print("-" * 50)
        print(json.dumps(data, indent=2))
except Exception as e:
    print(f"Exception: {e}")
