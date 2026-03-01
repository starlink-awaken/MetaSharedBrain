"""
🧠 ServiceGuard (Ring 2) — 认知引擎守护与自愈系统

负责本地认知服务（如 Ollama）的状态监控、按需启动及资源回收。
遵循 RFC-025 ACEA 协议。
使用 urllib 替代 requests 以减少核心依赖。
"""

import logging
import os
import subprocess
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

logger = logging.getLogger(__name__)

class ServiceGuard:
    _lock = threading.Lock()

    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.ollama_url = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
        self.ephemeral_services: set[str] = set()
        self.is_possessive_mode = os.environ.get("SHAREDBRAIN_POSSESSION", "0") == "1"

    def get_service_status(self, service_name: str = "ollama") -> str:
        """
        获取服务状态：DORMANT / READY / ACTIVE
        """
        if service_name == "ollama":
            try:
                # 使用 urllib 探测心跳
                url = f"{self.ollama_url}/api/tags"
                with urllib.request.urlopen(url, timeout=1) as response:
                    if response.status == 200:
                        return "READY"
            except (urllib.error.URLError, TimeoutError, ConnectionRefusedError):
                return "DORMANT"
            except Exception:
                return "DORMANT"
        return "UNKNOWN"

    def wake_up(self, service_name: str = "ollama", timeout: int = 15) -> bool:
        """
        按需唤醒服务（线程安全版）
        """
        with self._lock:
            current_status = self.get_service_status(service_name)
            if current_status != "DORMANT":
                return True

            print(f"🚀 [Sovereign] Service '{service_name}' is DORMANT. Initiating ACEA Cold Start...")

            if service_name == "ollama":
                try:
                    # 检查命令是否存在
                    subprocess.run(["ollama", "--version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

                    # 启动进程
                    subprocess.Popen(
                        ["ollama", "serve"],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        start_new_session=True
                    )

                    # 标记为瞬时服务，以便后续回收
                    self.ephemeral_services.add(service_name)

                    # 等待就绪
                    start_time = time.time()
                    while time.time() - start_time < timeout:
                        time.sleep(1)
                        if self.get_service_status("ollama") == "READY":
                            print(f"✅ [Sovereign] {service_name} is now READY.")
                            return True

                    print(f"❌ [Sovereign] {service_name} failed to start within {timeout}s.")
                except (subprocess.CalledProcessError, FileNotFoundError):
                    print("❌ [Sovereign] 'ollama' command not found in PATH. Please install it for cognitive features.")

        return False

    def recycle(self) -> None:
        """
        根据 RFC-025 规则回收资源
        """
        if not self.ephemeral_services:
            return

        print(f"♻️ [Sovereign] Recycling ephemeral services: {list(self.ephemeral_services)}")

        for service in list(self.ephemeral_services):
            if service == "ollama":
                try:
                    if os.name == 'posix':
                        # 尝试优雅关闭
                        subprocess.run(["pkill", "ollama"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    self.ephemeral_services.remove(service)
                    print(f"✅ [Sovereign] {service} recycled.")
                except Exception as e:
                    print(f"⚠️ [Sovereign] Failed to recycle {service}: {e}")

# 全局单例
_guard = None

def get_service_guard(root_dir: Path | None = None) -> ServiceGuard:
    global _guard
    if _guard is None:
        if root_dir is None:
            # 兼容性推导
            root_dir = Path(__file__).resolve().parent.parent.parent.parent
        _guard = ServiceGuard(root_dir)
    return _guard
