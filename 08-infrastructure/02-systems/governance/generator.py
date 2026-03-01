"""
Worker Generator
Worker 自动生成器 - 基于 RFC-20260216-DYNAMIC-WORKER

功能:
- 从模板生成 Worker 配置
- 应用平台覆盖
- 生成 YAML 配置文件
"""

import argparse
from pathlib import Path

import yaml


class WorkerGenerator:
    """Worker 自动生成器"""

    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.templates = self._load_templates()
        self.platforms = self._load_platforms()
        self.base_config = self._load_base()

    def _load_base(self) -> dict:
        """加载基础配置"""
        base_path = self.base_dir / "_base" / "base.yaml"
        if base_path.exists():
            with open(base_path, encoding='utf-8') as f:
                return yaml.safe_load(f) or {}
        return {}

    def _load_platforms(self) -> dict:
        """加载平台配置"""
        platforms = {}
        platforms_dir = self.base_dir / "_platforms"

        if platforms_dir.exists():
            for yaml_file in platforms_dir.glob("*.yaml"):
                with open(yaml_file, encoding='utf-8') as f:
                    platform_name = yaml_file.stem
                    platforms[platform_name] = yaml.safe_load(f) or {}

        return platforms

    def _load_templates(self) -> dict:
        """加载模板配置"""
        # 预留模板加载接口
        return {}

    def _merge(self, base: dict, override: dict) -> dict:
        """深度合并配置 - override 覆盖 base"""
        result = base.copy()
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                # 递归合并嵌套字典
                result[key] = self._merge(result[key], value)
            else:
                result[key] = value
        return result

    def generate(
        self,
        name: str,
        platform: str,
        capabilities: list[str],
        task_scales: list[str] | None = None,
        trust_score: int = 50,
        archetype: str = "通用角色",
        reports_to: str = "@CTO"
    ) -> dict:
        """生成 Worker 配置"""

        # 1. 加载基础配置
        config = self.base_config.copy()

        # 2. 应用平台覆盖
        if platform.lower() in self.platforms:
            config = self._merge(config, self.platforms[platform.lower()])

        # 3. 设置独特配置
        config["worker_id"] = f"@Worker-{name}"
        config["carrier"] = platform
        config["capabilities"] = dict.fromkeys(capabilities, 3)
        config["trust_score"] = trust_score
        config["archetype"] = archetype
        config["reports_to"] = reports_to

        if task_scales:
            config["task_scales"] = task_scales

        return config

    def generate_file(
        self,
        output_path: Path,
        name: str,
        platform: str,
        capabilities: list[str],
        **kwargs
    ):
        """生成 Profile 文件"""
        config = self.generate(
            name=name,
            platform=platform,
            capabilities=capabilities,
            **kwargs
        )

        # 生成 YAML frontmatter
        frontmatter = {
            "Status": "ACTIVE",
            "Version": "1.0",
            "Owner": "@Worker-Generated",
            "Layer": "L3",
            "Constraint": "REQUIRED",
            "Created": "2026-02-16"
        }

        # 构建完整内容
        content = "---\n"
        for key, value in frontmatter.items():
            content += f"{key}: {value}\n"
        content += "---\n\n"
        content += yaml.dump(config, default_flow_style=False, allow_unicode=True)

        # 写入文件
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(content, encoding="utf-8")
        return output_path


def main():
    parser = argparse.ArgumentParser(description="Worker 自动生成器")
    parser.add_argument("--name", "-n", required=True, help="Worker 名称")
    parser.add_argument("--platform", "-p", required=True, help="平台类型")
    parser.add_argument("--capabilities", "-c", required=True, help="能力列表 (逗号分隔)")
    parser.add_argument("--scales", "-s", default="S,M", help="任务规模 (逗号分隔)")
    parser.add_argument("--trust", "-t", type=int, default=50, help="信任等级")
    parser.add_argument("--output", "-o", help="输出路径")
    parser.add_argument(
        "--root",
        "-r",
        default="05-actors/03-workers",
        help="Worker 目录路径"
    )

    args = parser.parse_args()

    # 初始化生成器
    base_dir = Path(args.root)
    generator = WorkerGenerator(base_dir)

    # 解析参数
    capabilities = [c.strip() for c in args.capabilities.split(",")]
    scales = [s.strip() for s in args.scales.split(",")]

    # 确定输出路径
    if args.output:
        output_path = Path(args.output)
    else:
        output_path = base_dir / f"@worker-{args.name.lower()}.yaml"

    # 生成配置
    generator.generate_file(
        output_path=output_path,
        name=args.name,
        platform=args.platform,
        capabilities=capabilities,
        task_scales=scales,
        trust_score=args.trust
    )

    print(f"✅ Worker 配置已生成: {output_path}")


if __name__ == "__main__":
    main()
