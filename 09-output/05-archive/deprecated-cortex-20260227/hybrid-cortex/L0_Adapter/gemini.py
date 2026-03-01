import os

from .base import LLMAdapter

try:
    import google.generativeai as genai
except ImportError:
    genai = None


class GeminiAdapter(LLMAdapter):
    def __init__(self, api_key: str = None, model: str = "gemini-pro"):
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        self.model = model
        if not genai:
            print("[GeminiAdapter] Warning: google-generativeai library not found.")
        elif not self.api_key:
            print("[GeminiAdapter] Warning: No API key provided.")

    def generate(self, prompt: str, system_prompt: str = None, **kwargs) -> str:
        if not genai:
            print(f"[GeminiAdapter] Mocking Gemini call for: {prompt[:50]}...")
            return f"Gemini response to: {prompt}"

        if not self.api_key:
            print(f"[GeminiAdapter] Mocking Gemini call for: {prompt[:50]}...")
            return f"Gemini response to: {prompt}"

        try:
            genai.configure(api_key=self.api_key)
            model = genai.GenerativeModel(self.model)
            response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"[GeminiAdapter] Error: {e}")
            return f"Error generating response: {e}"

    def stream(self, prompt: str, system_prompt: str = None, **kwargs):
        if not self.api_key:
            yield "Gemini "
            yield "stream."
            return

        try:
            import google.generativeai as genai

            genai.configure(api_key=self.api_key)
            model = genai.GenerativeModel(self.model)
            response = model.generate_content(prompt, stream=True)
            for chunk in response:
                yield chunk.text
        except Exception as e:
            print(f"[GeminiAdapter] Error streaming: {e}")
            yield f"Error streaming response: {e}"

    def count_tokens(self, text: str) -> int:
        return len(text) // 4
