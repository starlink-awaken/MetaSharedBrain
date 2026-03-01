import time

from .base import LLMAdapter


class MockAdapter(LLMAdapter):
    def generate(self, prompt: str, system_prompt: str = None, **kwargs) -> str:
        print(f"[MockAdapter] Generating response for: {prompt[:50]}...")
        return f"Mock response to: {prompt}"

    def stream(self, prompt: str, system_prompt: str = None, **kwargs):
        print(f"[MockAdapter] Streaming response for: {prompt[:50]}...")
        yield "Mock "
        time.sleep(0.1)
        yield "response "
        time.sleep(0.1)
        yield "stream."

    def count_tokens(self, text: str) -> int:
        return len(text.split())
