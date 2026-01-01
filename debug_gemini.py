import asyncio
import os
import sys

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), "backend"))

from services.llm_client import llm_client
from core.config import settings

async def test():
    print(f"LLM Enabled: {settings.ENABLE_LLM}")
    print(f"Provider: {settings.LLM_PROVIDER}")
    print(f"Model: {settings.LLM_MODEL}")
    print(f"Key set: {bool(settings.LLM_API_KEY)}")
    
    print("Testing Gemini connection directly...")
    try:
        response = await llm_client.generate("Explain 'ocean' in 5 words.", temperature=0.7)
        print(f"Response: {response}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test())
