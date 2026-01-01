import requests
import json
import os

API_KEY = "AIzaSyA4o93uf1OSFmHNJJoJkA4qiXlNqHF7Y4I"
URL = f"https://generativelanguage.googleapis.com/v1beta/models?key={API_KEY}"

with open("gemini_models_list.txt", "w") as f:
    f.write(f"Fetching models from: {URL}\n")
    try:
        response = requests.get(URL)
        f.write(f"Status: {response.status_code}\n")
        if response.status_code == 200:
            models = response.json().get('models', [])
            f.write(f"Found {len(models)} models:\n")
            for m in models:
                if "generateContent" in m.get("supportedGenerationMethods", []):
                    f.write(f" - {m['name']}\n")
        else:
            f.write(f"Error: {response.text}\n")

    except Exception as e:
        f.write(f"Exception: {e}\n")
