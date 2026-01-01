# 🧠 How to Enable AI Features in FloatChat

You are currently running in **Offline Mode**. To enable the AI chatbot ("Normal Mode"), you need to provide an LLM (Large Language Model) backend. We support two easy ways to do this.

---

## Option 1: Use an API Key (Easiest)
If you have an API key for **OpenAI**, **Groq**, or **DeepSeek**, you can use it directly without installing anything.

1.  Open `backend/core/config.py`
2.  Change `ENABLE_LLM = True`
3.  Set `LLM_PROVIDER = "groq"` (or "openai")
4.  Set `LLM_API_KEY = "your-api-key-here"`
5.  Set `LLM_MODEL = "llama3-70b-8192"` (for Groq) or `"gpt-4o"` (for OpenAI)

**Example Configuration for Groq (Fast & Free Tier):**
```python
ENABLE_LLM = True
LLM_PROVIDER = "groq"
LLM_API_KEY = "gsk_..."  # Get free key from console.groq.com
LLM_MODEL = "llama3-70b-8192"
```

---

## Option 2: Install Ollama (Local & Free)
If you want to run everything locally without internet/API keys.

1.  **Download Ollama**: [https://ollama.com](https://ollama.com)
2.  **Install & Run**: Follow the installer instructions.
3.  **Pull a Model**: Open a terminal and run:
    ```bash
    ollama pull qwen2.5:7b
    ```
4.  **Configure FloatChat**:
    *   Open `backend/core/config.py`
    *   Set `ENABLE_LLM = True`
    *   Set `LLM_PROVIDER = "ollama"`

---

## restart
After making changes to `config.py`, run `.\START_ALL.ps1` to restart the application.
