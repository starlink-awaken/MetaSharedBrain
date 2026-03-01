"""
Cold Start Handler
冷启动处理器 - 基于 RFC-20260216-DYNAMIC-WORKER

功能:
- 智能 Worker 匹配
- Generic Fallback 处理
- 动态生成建议
"""

from pathlib import Path


class ColdStartHandler:
    """冷启动处理器"""

    def __init__(self, workers_dir: Path):
        self.workers_dir = workers_dir
        self.generic_worker = "@Worker-Generic"
        self.worker_index = self._build_index()

    def _build_index(self) -> dict:
        """构建 Worker 索引"""
        index = {
            "by_platform": {},
            "by_capability": {},
            "by_task": {}
        }

        # 扫描现有 Worker 配置
        for worker_file in self.workers_dir.glob("@worker-*.yaml"):
            # 简化版：只读取文件名
            worker_name = worker_file.stem.replace("@worker-", "")

            # 平台分类
            if "claude" in worker_name.lower():
                index["by_platform"].setdefault("CLI", []).append(worker_name)
            elif "kiro" in worker_name.lower():
                index["by_platform"].setdefault("IDE", []).append(worker_name)
            elif "qwen" in worker_name.lower():
                index["by_platform"].setdefault("CHAT", []).append(worker_name)
            else:
                index["by_platform"].setdefault("ANY", []).append(worker_name)

        return index

    def match_worker(self, request: dict) -> dict:
        """
        匹配最佳 Worker
        返回: {
            "worker_id": str,
            "match_type": "exact | similar | generated | fallback",
            "confidence": float,
            "reason": str
        }
        """

        # 1. 精确匹配 (by worker_id)
        requested_id = request.get("worker_id")
        if requested_id:
            worker_path = self.workers_dir / f"@{requested_id.lower().replace('@worker-', '')}.yaml"
            if worker_path.exists():
                return {
                    "worker_id": requested_id,
                    "match_type": "exact",
                    "confidence": 1.0,
                    "reason": "精确匹配 Worker ID"
                }

        # 2. 平台匹配
        platform = request.get("platform", "").upper()
        if platform and platform in self.worker_index["by_platform"]:
            candidates = self.worker_index["by_platform"][platform]
            if candidates:
                return {
                    "worker_id": f"@Worker-{candidates[0]}",
                    "match_type": "similar",
                    "confidence": 0.7,
                    "reason": f"平台匹配: {platform}"
                }

        # 3. 能力匹配 (简化版)
        required_caps = request.get("required_capabilities", [])
        if required_caps:
            # 简化匹配逻辑
            for cap in required_caps:
                if "推理" in cap or "分析" in cap:
                    return {
                        "worker_id": "@Worker-Claude",
                        "match_type": "similar",
                        "confidence": 0.6,
                        "reason": "能力匹配: 深度推理"
                    }
                elif "代码" in cap:
                    return {
                        "worker_id": "@Worker-Cursor",
                        "match_type": "similar",
                        "confidence": 0.6,
                        "reason": "能力匹配: 代码生成"
                    }

        # 4. 使用 Generic Fallback
        return {
            "worker_id": self.generic_worker,
            "match_type": "fallback",
            "confidence": 0.3,
            "reason": "无法精确匹配，使用通用兜底 Worker"
        }

    def handle_unmatched(self, request: dict) -> str:
        """处理未匹配情况，返回用户提示"""

        self._generate_suggestion(request)

        prompt = f"""
⚠️ 未找到完全匹配的 Worker

请求特征:
- 平台: {request.get('platform', '未知')}
- 能力需求: {', '.join(request.get('required_capabilities', []))}
- 任务类型: {request.get('task_type', '未知')}

【建议操作】

1. 使用现有 Worker: @{self.generic_worker} (能力有限)

2. 创建专属 Worker (推荐):
   python 08-infrastructure/02-systems/governance/generator.py \\
     --name {request.get('preferred_name', 'MyWorker')} \\
     --platform {request.get('platform', 'CLI')} \\
     --capabilities "{','.join(request.get('required_capabilities', ['通用']))}"

3. 或者告诉我你的具体需求，让我帮你匹配
"""
        return prompt

    def _generate_suggestion(self, request: dict) -> dict:
        """生成创建专属 Worker 的建议"""
        return {
            "suggested_name": request.get("preferred_name", "TempWorker"),
            "suggested_platform": request.get("platform", "CLI"),
            "suggested_capabilities": request.get("required_capabilities", []),
            "action": "create_dedicated_worker"
        }


# ===== CLI 接口 =====
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="冷启动处理器")
    parser.add_argument("--platform", "-p", help="平台类型")
    parser.add_argument("--capabilities", "-c", help="能力需求 (逗号分隔)")
    parser.add_argument("--worker-id", "-w", help="指定的 Worker ID")
    parser.add_argument(
        "--workers-dir",
        "-d",
        default="05-actors/03-workers",
        help="Worker 目录"
    )

    args = parser.parse_args()

    # 构建请求
    request = {
        "platform": args.platform or "",
        "required_capabilities": args.capabilities.split(",") if args.capabilities else [],
        "worker_id": args.worker_id
    }

    # 匹配 Worker
    handler = ColdStartHandler(Path(args.workers_dir))
    result = handler.match_worker(request)

    print(f"\n{'='*50}")
    print("🎯 匹配结果")
    print(f"{'='*50}")
    print(f"Worker ID: @{result['worker_id'].replace('@Worker-', '')}")
    print(f"匹配类型: {result['match_type']}")
    print(f"置信度: {result['confidence']:.0%}")
    print(f"原因: {result['reason']}")
    print(f"{'='*50}")

    # 如果是 fallback，提示用户
    if result["match_type"] == "fallback":
        print(handler.handle_unmatched(request))
