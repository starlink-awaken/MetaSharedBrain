"""
Hybrid Cortex: Model Adapter Interface.
Location: 08-infrastructure/02-systems/cortex/hybrid/adapter.py
Description: Abstract base class for model adapters. Supports Local and Remote providers.
"""

import json
import os
from abc import ABC, abstractmethod
from collections.abc import Iterator
from typing import Any

import requests

# Remote API SDKs
try:
    import anthropic
except ImportError:
    anthropic = None

try:
    import google.generativeai as genai
except ImportError:
    genai = None


class ModelAdapter(ABC):
    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> str:
        pass

    @abstractmethod
    def generate_stream(self, prompt: str, **kwargs) -> Iterator[str]:
        """Stream text generation, yielding chunks as they arrive."""
        pass

    @abstractmethod
    def get_metadata(self) -> dict[str, Any]:
        pass


class AnthropicAdapter(ModelAdapter):
    """Adapter for Anthropic Claude models."""
    def __init__(self, model_name: str, api_key: str | None = None):
        self.model_name = model_name
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not self.api_key:
            print(f"⚠️ [Anthropic] API Key missing for {model_name}")
        self.client = anthropic.Anthropic(api_key=self.api_key) if (anthropic and self.api_key) else None

    def generate(self, prompt: str, **kwargs) -> str:
        if not self.client:
            raise RuntimeError(f"Anthropic client not initialized for {self.model_name}. Check API Key.")

        try:
            message = self.client.messages.create(
                model=self.model_name,
                max_tokens=2048,
                messages=[{"role": "user", "content": prompt}]
            )
            return message.content[0].text
        except Exception as e:
            raise RuntimeError(f"Anthropic API call for {self.model_name} failed: {e}") from e


    def generate_stream(self, prompt: str, **kwargs) -> Iterator[str]:
        """Stream text generation from Anthropic Claude models."""
        if not self.client:
            raise RuntimeError(f"Anthropic client not initialized for {self.model_name}. Check API Key.")

        try:
            with self.client.messages.stream(
                model=self.model_name,
                max_tokens=kwargs.get("max_tokens", 2048),
                messages=[{"role": "user", "content": prompt}]
            ) as stream:
                yield from stream.text_stream
        except Exception as e:
            raise RuntimeError(f"Anthropic streaming for {self.model_name} failed: {e}") from e

    def get_metadata(self) -> dict[str, Any]:
        return {"name": self.model_name, "type": "remote", "provider": "anthropic"}


class GoogleGeminiAdapter(ModelAdapter):
    """Adapter for Google Gemini models."""
    def __init__(self, model_name: str, api_key: str | None = None):
        self.model_name = model_name
        self.api_key = api_key or os.environ.get("GOOGLE_API_KEY")
        if not self.api_key:
            print(f"⚠️ [Google] API Key missing for {model_name}")

        if genai and self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(model_name)
        else:
            self.model = None

    def generate(self, prompt: str, **kwargs) -> str:
        if not self.model:
            raise RuntimeError(f"Google Gemini model not initialized for {self.model_name}. Check API Key.")

        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            raise RuntimeError(f"Google Gemini API call for {self.model_name} failed: {e}") from e


    def generate_stream(self, prompt: str, **kwargs) -> Iterator[str]:
        """Stream text generation from Google Gemini models."""
        if not self.model:
            raise RuntimeError(f"Google Gemini model not initialized for {self.model_name}. Check API Key.")

        try:
            response = self.model.generate_content(prompt, stream=True)
            for chunk in response:
                if chunk.text:
                    yield chunk.text
        except Exception as e:
            raise RuntimeError(f"Google Gemini streaming for {self.model_name} failed: {e}") from e

    def get_metadata(self) -> dict[str, Any]:
        return {"name": self.model_name, "type": "remote", "provider": "google"}


class OllamaAdapter(ModelAdapter):
    def __init__(self, model_name: str, host: str = "localhost", port: int = 11434):
        self.model_name = model_name
        self.base_url = f"http://{host}:{port}/api/generate"

    def generate(self, prompt: str, **kwargs) -> str:
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False,
            "options": kwargs.get("options", {}),
        }
        try:
            response = requests.post(self.base_url, json=payload, timeout=30)
            response.raise_for_status()
            return response.json().get("response", "")
        except Exception as e:
            raise RuntimeError(f"Ollama call failed: {e}") from e


    def generate_stream(self, prompt: str, **kwargs) -> Iterator[str]:
        """Stream text generation from Ollama local models."""
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": True,
            "options": kwargs.get("options", {}),
        }
        try:
            response = requests.post(self.base_url, json=payload, stream=True, timeout=60)
            response.raise_for_status()
            for line in response.iter_lines():
                if line:
                    data = json.loads(line)
                    chunk = data.get("response", "")
                    if chunk:
                        yield chunk
        except Exception as e:
            raise RuntimeError(f"Ollama streaming failed: {e}") from e

    def get_metadata(self) -> dict[str, Any]:
        return {"name": self.model_name, "type": "local", "provider": "ollama"}


class OpenAICompatibleAdapter(ModelAdapter):
    def __init__(self, model_name: str, base_url: str, api_key: str = "lm-studio"):
        self.model_name = model_name
        self.base_url = base_url
        self.api_key = api_key

    def generate(self, prompt: str, **kwargs) -> str:
        payload = {
            "model": self.model_name,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": kwargs.get("temperature", 0.7),
        }
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions", json=payload, headers=headers, timeout=60
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"]
        except Exception as e:
            raise RuntimeError(f"OpenAI-compatible call failed: {e}") from e


    def generate_stream(self, prompt: str, **kwargs) -> Iterator[str]:
        """Stream text generation from OpenAI-compatible endpoints."""
        payload = {
            "model": self.model_name,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": kwargs.get("temperature", 0.7),
            "stream": True,
        }
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions", json=payload, headers=headers, stream=True, timeout=120
            )
            response.raise_for_status()
            for line in response.iter_lines():
                if line:
                    line_str = line.decode("utf-8") if isinstance(line, bytes) else line
                    if line_str.startswith("data: "):
                        data_str = line_str[6:]
                        if data_str.strip() == "[DONE]":
                            break
                        data = json.loads(data_str)
                        content = data["choices"][0]["delta"].get("content", "")
                        if content:
                            yield content
        except Exception as e:
            raise RuntimeError(f"OpenAI-compatible streaming failed: {e}") from e

    def get_metadata(self) -> dict[str, Any]:
        return {"name": self.model_name, "type": "compatible", "url": self.base_url}


class GroupAdapter(ModelAdapter):
    def __init__(self, tier_name: str, config_path: str):
        self.tier_name = tier_name
        self.config = self._load_config(config_path)
        self.adapters = self._init_adapters()

    def _load_config(self, path: str) -> dict:
        import yaml

        with open(path, encoding="utf-8") as f:
            docs = list(yaml.safe_load_all(f))
            return docs[-1] if docs else {}

    def _init_adapters(self) -> list[dict]:
        group = self.config["tiers"][self.tier_name]["group"]
        adapters = []
        for item in sorted(group, key=lambda x: x["priority"]):
            adapter = None
            provider = item["provider"]

            # 1. Local Providers
            if "ollama" in provider:
                host = "localhost" if "mac" in provider else "192.168.1.100"
                adapter = OllamaAdapter(item["id"], host=host)
            elif "lmstudio" in provider:
                host = "localhost" if "mac" in provider else "192.168.1.100"
                port = item.get("port", 1234)
                adapter = OpenAICompatibleAdapter(item["id"], base_url=f"http://{host}:{port}/v1")

            # 2. Remote Providers (Realized)
            elif provider == "anthropic":
                adapter = AnthropicAdapter(item["id"])
            elif provider == "google":
                adapter = GoogleGeminiAdapter(item["id"])
            elif provider == "openai":
                # Fallback to compatible adapter for real OpenAI too
                api_key = os.environ.get("OPENAI_API_KEY")
                adapter = OpenAICompatibleAdapter(item["id"], base_url="https://api.openai.com/v1", api_key=api_key)
            elif provider == "deepseek-cloud":
                api_key = os.environ.get("DEEPSEEK_API_KEY")
                adapter = OpenAICompatibleAdapter(item["id"], base_url="https://api.deepseek.com/v1", api_key=api_key)

            if adapter:
                adapters.append({"id": item["id"], "instance": adapter})
        return adapters

    def generate(self, prompt: str, **kwargs) -> str:
        errors = []
        for entry in self.adapters:
            try:
                return entry["instance"].generate(prompt, **kwargs)
            except Exception as e:
                errors.append(f"{entry['id']}: {e}")
                continue
        raise RuntimeError(f"All models in tier {self.tier_name} failed: {errors}")


    def generate_stream(self, prompt: str, **kwargs) -> Iterator[str]:
        """Stream text generation with failover across tier adapters."""
        errors = []
        for entry in self.adapters:
            try:
                yield from entry["instance"].generate_stream(prompt, **kwargs)
                return
            except Exception as e:
                errors.append(f"{entry['id']}: {e}")
                continue
        raise RuntimeError(f"All models in tier {self.tier_name} failed streaming: {errors}")

    def get_metadata(self) -> dict[str, Any]:
        return {"tier": self.tier_name, "active_models": [a["id"] for a in self.adapters]}
