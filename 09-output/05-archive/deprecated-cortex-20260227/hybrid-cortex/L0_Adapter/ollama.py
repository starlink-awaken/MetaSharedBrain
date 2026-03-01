from .base import LLMAdapter

try:
    import requests
except ImportError:
    requests = None

import json
import os


class OllamaAdapter(LLMAdapter):
    def __init__(self, model: str = "llama3"):
        self.model = model
        self.base_url = os.getenv("OLLAMA_HOST", "http://localhost:11434")
        self.api_url = f"{self.base_url}/api/generate"
        if not requests:
            print("[OllamaAdapter] Warning: requests library not found.")

    def generate(self, prompt: str, system_prompt: str = None, **kwargs) -> str:
        if not requests:
            return "Error: requests library not found."

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": kwargs.get("options", {}),
        }
        if system_prompt:
            payload["system"] = system_prompt

        try:
            response = requests.post(self.api_url, json=payload)
            response.raise_for_status()
            return response.json().get("response", "")
        except Exception as e:
            print(f"[OllamaAdapter] Error: {e}")
            return f"Error generating response: {e}"

    def stream(self, prompt: str, system_prompt: str = None, **kwargs):
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": True,
            "options": kwargs.get("options", {}),
        }
        if system_prompt:
            payload["system"] = system_prompt

        try:
            with requests.post(self.api_url, json=payload, stream=True) as response:
                response.raise_for_status()
                for line in response.iter_lines():
                    if line:
                        data = json.loads(line)
                        yield data.get("response", "")
        except Exception as e:
            print(f"[OllamaAdapter] Error streaming: {e}")
            yield f"Error streaming response: {e}"

    def count_tokens(self, text: str) -> int:
        return len(text) // 4
