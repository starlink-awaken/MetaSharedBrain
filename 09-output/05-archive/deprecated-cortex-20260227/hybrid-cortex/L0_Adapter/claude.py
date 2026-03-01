import os

from .base import LLMAdapter

try:
    import anthropic
except ImportError:
    anthropic = None


class ClaudeAdapter(LLMAdapter):
    def __init__(self, api_key: str = None, model: str = "claude-3-opus-20240229"):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.model = model
        if anthropic and self.api_key:
            self.client = anthropic.Anthropic(api_key=self.api_key)
        else:
            self.client = None
            if not anthropic:
                print("[ClaudeAdapter] Warning: anthropic library not found.")
            elif not self.api_key:
                print("[ClaudeAdapter] Warning: No API key provided.")

    def generate(self, prompt: str, system_prompt: str = None, **kwargs) -> str:
        if not self.client:
            if not anthropic:
                return "Error: anthropic library not found."
            return "Error: No API key provided."

        try:
            messages = [{"role": "user", "content": prompt}]
            response = self.client.messages.create(
                model=self.model,
                max_tokens=kwargs.get("max_tokens", 1024),
                system=system_prompt or "",
                messages=messages,
            )
            return response.content[0].text
        except Exception as e:
            print(f"[ClaudeAdapter] Error: {e}")
            return f"Error generating response: {e}"

    def stream(self, prompt: str, system_prompt: str = None, **kwargs):
        if not self.client:
            yield "Error: No API key provided."
            return

        try:
            messages = [{"role": "user", "content": prompt}]
            with self.client.messages.stream(
                model=self.model,
                max_tokens=kwargs.get("max_tokens", 1024),
                system=system_prompt or "",
                messages=messages,
            ) as stream:
                yield from stream.text_stream
        except Exception as e:
            print(f"[ClaudeAdapter] Error streaming: {e}")
            yield f"Error streaming response: {e}"

    def count_tokens(self, text: str) -> int:
        if not self.client:
            return len(text) // 4
        return self.client.count_tokens(text)
