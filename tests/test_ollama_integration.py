import sys
from pathlib import Path

# 添加 10-support/02-tools 到路径
tools_dir = str(Path(__file__).parent / "10-support/02-tools")
if tools_dir not in sys.path:
    sys.path.insert(0, tools_dir)

from llm_router.router import LLMRouter  # noqa: E402


def test_ollama_local():
    print("--- Testing LOCAL Ollama: DeepSeek-R1:8b ---")
    try:
        router = LLMRouter()
        print("Available providers:", list(router.providers.keys()))

        print("\nSending query to Local DeepSeek-R1...")
        response = router.chat(
            prompt="请用一句话解释什么是‘蜂巢主权架构’。",
            provider="ollama",
            model="deepseek-r1:8b"
        )

        print("\nResponse from Ollama:")
        print(response["content"])
        print(f"\nTokens used: {response['tokens_used']}")
        print(f"Latency: {response['latency']:.2f}s")

    except Exception as e:
        print(f"\nError: {e}")

if __name__ == "__main__":
    test_ollama_local()
