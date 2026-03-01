import sys
from pathlib import Path

# 添加 10-support/02-tools 到路径
tools_dir = str(Path(__file__).parent / "10-support/02-tools")
if tools_dir not in sys.path:
    sys.path.insert(0, tools_dir)

from llm_router.router import LLMRouter  # noqa: E402


def test_siliconflow():
    print("--- Testing SiliconFlow (硅基流动) ---")
    try:
        from dotenv import load_dotenv
        load_dotenv()

        router = LLMRouter()
        print("Available providers:", list(router.providers.keys()))

        # 尝试调用 DeepSeek-V3
        response = router.chat(
            prompt="你好，请用一句话解释什么是‘硅基流动’。",
            provider="siliconflow",
            model="deepseek-ai/DeepSeek-V3"
        )

        print("\nResponse from SiliconFlow:")
        print(response["content"])
        print(f"\nModel used: {response['model']}")
        print(f"Tokens used: {response['tokens_used']}")
        print(f"Latency: {response['latency']:.2f}s")

    except Exception as e:
        print(f"\nError: {e}")

if __name__ == "__main__":
    test_siliconflow()
