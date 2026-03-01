import sys
from pathlib import Path

# 添加 10-support/02-tools 到路径
tools_dir = str(Path(__file__).parent / "10-support/02-tools")
if tools_dir not in sys.path:
    sys.path.insert(0, tools_dir)

from llm_router.router import LLMRouter  # noqa: E402


def test_nvidia():
    print("--- Testing NVIDIA NIM API Catalog ---")
    try:
        # 显式加载环境变量
        from dotenv import load_dotenv
        load_dotenv()

        router = LLMRouter()
        print("Available providers:", list(router.providers.keys()))

        # 尝试调用 NVIDIA 上的 Llama 3.1 405B (或 70B，视权限而定)
        response = router.chat(
            prompt="请用简洁的语言解释什么是‘计算主权’。",
            provider="nvidia",
            model="meta/llama-3.1-405b-instruct"
        )

        print("\nResponse from NVIDIA NIM:")
        print(response["content"])
        print(f"\nModel used: {response['model']}")
        print(f"Tokens used: {response['tokens_used']}")
        print(f"Latency: {response['latency']:.2f}s")

    except Exception as e:
        print(f"\nError: {e}")

if __name__ == "__main__":
    test_nvidia()
