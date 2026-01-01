import requests
import json
import time

url = "http://127.0.0.1:8000/api/query/natural-language"
payload = {
    "query": "Show me salinity in the Indian Ocean",
    "session_id": "test_speed",
    "max_results": 10
}

# Priming run (initialize models)
print("Priming request (might be slow)...")
try:
    requests.post(url, json=payload, timeout=30)
except:
    pass

# Timing run
print("Timing request...")
start_time = time.time()
try:
    response = requests.post(url, json=payload, timeout=30)
    end_time = time.time()
    
    if response.status_code == 200:
        data = response.json()
        print(f"Time: {end_time - start_time:.4f}s")
        print(f"Answer: {data.get('answer')[:100]}...")
    else:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Exception: {e}")
