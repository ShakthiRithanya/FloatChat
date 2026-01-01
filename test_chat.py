import requests
import json

url = "http://127.0.0.1:8000/api/query/natural-language"
payload = {
    "query": "Show active floats",
    "session_id": "test_session",
    "max_results": 10
}

try:
    print(f"Sending request to {url}...")
    response = requests.post(url, json=payload)
    print(f"Status: {response.status_code}")
    if response.status_code != 200:
        print(f"Error: {response.text}")
    else:
        print(json.dumps(response.json(), indent=2))
except Exception as e:
    print(f"Exception: {e}")
