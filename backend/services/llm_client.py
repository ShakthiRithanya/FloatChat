"""
LLM Client for Ollama integration
"""
import httpx
from typing import Optional, Dict, Any
from core.config import settings


class LLMClient:
    """
    Universal Client for interacting with LLMs (Ollama, OpenAI, Groq)
    """
    
    def __init__(self):
        self.provider = settings.LLM_PROVIDER.lower()
        self.api_key = settings.LLM_API_KEY
        self.model = settings.LLM_MODEL
        self.temperature = settings.LLM_TEMPERATURE
        self.max_tokens = settings.LLM_MAX_TOKENS
        
        # Configure Base URL
        if self.provider == "ollama":
            self.base_url = settings.OLLAMA_BASE_URL
        elif self.provider == "groq":
            self.base_url = "https://api.groq.com/openai/v1"
        elif self.provider == "gemini":
            self.base_url = settings.GEMINI_BASE_URL
        else: # openai or compatible
            self.base_url = settings.OPENAI_BASE_URL

    async def generate(
        self,
        prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        system_prompt: Optional[str] = None
    ) -> str:
        """
        Generate text using configured provider
        """
        if not settings.ENABLE_LLM:
            return ""

        # Router
        if self.provider == "ollama":
            return await self._generate_ollama(prompt, temperature, max_tokens, system_prompt)
        elif self.provider == "gemini":
            return await self._generate_gemini(prompt, temperature, max_tokens, system_prompt)
        else:
            return await self._generate_openai_compatible(prompt, temperature, max_tokens, system_prompt)

    async def _generate_ollama(self, prompt, temperature, max_tokens, system_prompt):
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature or self.temperature,
                "num_predict": max_tokens or self.max_tokens
            }
        }
        if system_prompt:
            payload["system"] = system_prompt
            
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                return response.json().get("response", "")
        except Exception as e:
            print(f"Ollama error: {e}")
            return ""

    async def _generate_gemini(self, prompt, temperature, max_tokens, system_prompt):
        # Gemini REST API
        url = f"{self.base_url}/{self.model}:generateContent?key={self.api_key}"
        
        contents = []
        if system_prompt:
            contents.append({
                "role": "user", # Gemini doesn't have strict 'system' role in basic API, treat as user or model 
                "parts": [{"text": "System Instruction: " + system_prompt}] 
            })
            contents.append({
                "role": "model",
                "parts": [{"text": "Understood."}]
            })
            
        contents.append({
            "role": "user",
            "parts": [{"text": prompt}]
        })

        payload = {
            "contents": contents,
            "generationConfig": {
                "temperature": temperature or self.temperature,
                "maxOutputTokens": max_tokens or self.max_tokens
            }
        }
        
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                result = response.json()
                return result['candidates'][0]['content']['parts'][0]['text']
        except Exception as e:
            error_msg = f"Gemini API error: {e}"
            print(error_msg)
            if "response" in locals():
                print(f"Response: {response.text}")
            
            # Log to debug file
            try:
                with open("gemini_debug_error.log", "a") as f:
                    f.write(f"Error: {e}\n")
                    if "response" in locals():
                        f.write(f"Response: {response.text}\n")
            except:
                pass
            return ""

    async def _generate_openai_compatible(self, prompt, temperature, max_tokens, system_prompt):
        url = f"{self.base_url}/chat/completions"
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature or self.temperature,
            "max_tokens": max_tokens or self.max_tokens,
            "stream": False
        }
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                return response.json()['choices'][0]['message']['content']
        except Exception as e:
            print(f"{self.provider} API error: {e}")
            return ""
    
    async def chat(self, messages: list, temperature: Optional[float] = None) -> str:
        """Chat completion"""
        if not settings.ENABLE_LLM:
            return ""
            
        if self.provider == "ollama":
            url = f"{self.base_url}/api/chat"
            payload = {
                "model": self.model,
                "messages": messages,
                "stream": False,
                "options": {"temperature": temperature or self.temperature}
            }
            try:
                async with httpx.AsyncClient(timeout=60.0) as client:
                    resp = await client.post(url, json=payload)
                    resp.raise_for_status()
                    return resp.json()['message']['content']
            except Exception as e:
                print(f"Ollama chat error: {e}")
                return ""
                
        elif self.provider == "gemini":
            # Convert generic messages to Gemini format
            gemini_contents = []
            for m in messages:
                role = "user" if m["role"] == "user" else "model"
                if m["role"] == "system":
                    # Prepend system prompt to next user message or handle separately
                    # For simplicity, sending as user prompt
                    gemini_contents.append({"role": "user", "parts": [{"text": "System: " + m["content"]}]})
                    gemini_contents.append({"role": "model", "parts": [{"text": "Ok"}]})
                    continue
                    
                gemini_contents.append({
                    "role": role,
                    "parts": [{"text": m["content"]}]
                })
                
            url = f"{self.base_url}/{self.model}:generateContent?key={self.api_key}"
            payload = {
                "contents": gemini_contents,
                "generationConfig": {
                    "temperature": temperature or self.temperature
                }
            }
            try:
                async with httpx.AsyncClient(timeout=60.0) as client:
                    resp = await client.post(url, json=payload)
                    resp.raise_for_status()
                    return resp.json()['candidates'][0]['content']['parts'][0]['text']
            except Exception as e:
                print(f"Gemini chat error: {e}")
                return ""
                
        else:
            # OpenAI/Groq format
            url = f"{self.base_url}/chat/completions"
            payload = {
                "model": self.model,
                "messages": messages,
                "stream": False,
                "temperature": temperature or self.temperature
            }
            headers = {"Authorization": f"Bearer {self.api_key}"}
            try:
                async with httpx.AsyncClient(timeout=60.0) as client:
                    resp = await client.post(url, json=payload, headers=headers)
                    resp.raise_for_status()
                    return resp.json()['choices'][0]['message']['content']
            except Exception as e:
                print(f"{self.provider} chat error: {e}")
                return ""

    async def check_health(self) -> bool:
        if not settings.ENABLE_LLM:
            return False
            
        if self.provider == "ollama":
            try:
                async with httpx.AsyncClient(timeout=5.0) as client:
                    resp = await client.get(f"{self.base_url}/api/tags")
                    return resp.status_code == 200
            except:
                return False
        elif self.provider == "gemini":
             # Test minimal generation
             try:
                 # Just check if we can generate "hi"
                 await self.generate("hi", max_tokens=1)
                 return True
             except:
                 return False
        else:
            return bool(self.api_key)


# Global LLM client instance
llm_client = LLMClient()
