import requests
import json

url = "http://127.0.0.1:8000/api/query/natural-language"
payload = {
    "query": "Hello there",
    "session_id": "test_greeting",
    "max_results": 10
}

try:
    print(f"Sending greeting to {url}...")
    response = requests.post(url, json=payload)
    if response.status_code == 200:
        print(f"Greeting Answer: {response.json().get('answer')}")
    else:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Exception: {e}")
