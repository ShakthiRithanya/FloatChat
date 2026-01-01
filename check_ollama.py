import requests
try:
    response = requests.get("http://localhost:11434/api/tags")
    print(f"Ollama Status Code: {response.status_code}")
except Exception as e:
    print(f"Ollama Error: {e}")
