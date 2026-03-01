#!/usr/bin/env python3
"""
统一约束框架 CLI 入口

支持以下子命令:
- check: 执行约束检查
- derive: 形式化推导
- report: 生成报告
- stats: 图谱统计
- rules: 列出规则
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

# 添加当前目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from engine.derive import Deriver
from engine.evaluator import RuleEvaluator
from engine.loader import GraphLoader
from engine.parser import PrimitivesParser


def cmd_check(args):
    """执行约束检查"""
    brain_dir = Path(args.brain_dir) if args.brain_dir else Path(".brain")
    rules_dir = Path(args.rules_dir) if args.rules_dir else Path(__file__).parent / "rules"

    # 初始化组件
    loader = GraphLoader(brain_dir)
    evaluator = RuleEvaluator(rules_dir, loader)

    # 执行检查
    result = evaluator.evaluate(
        target=args.target,
        rule_filter=args.rules
    )

    # 输出结果
    print("=" * 50)
    print("约束检查结果")
    print("=" * 50)
    print(f"总规则数: {result.total_rules}")
    print(f"违规数: {result.violation_count}")
    print(f"状态: {'✅ PASS' if result.passed else '❌ FAIL'}")
    print(f"阻断: {'⚠️ 是' if result.blocked else '否'}")

    if result.violations:
        print("\n违规详情:")
        for v in result.violations:
            icon = "🔴" if v.severity == "critical" else "🟠" if v.severity == "high" else "🟡"
            print(f"  {icon} [{v.severity.upper()}] {v.rule_id}: {v.rule_name}")
            print(f"     消息: {v.message}")
            if v.source:
                print(f"     源: {v.source}")
            if v.target:
                print(f"     目标: {v.target}")

    # JSON 输出
    if args.json:
        output = {
            "timestamp": datetime.now().isoformat(),
            "total_rules": result.total_rules,
            "violation_count": result.violation_count,
            "passed": result.passed,
            "blocked": result.blocked,
            "violations": [
                {
                    "rule_id": v.rule_id,
                    "rule_name": v.rule_name,
                    "message": v.message,
                    "severity": v.severity,
                    "source": v.source,
                    "target": v.target
                }
                for v in result.violations
            ]
        }
        print("\n" + json.dumps(output, indent=2, ensure_ascii=False))

    return 1 if result.blocked else 0


def cmd_derive(args):
    """执行形式化推导"""
    brain_dir = Path(args.brain_dir) if args.brain_dir else Path(".brain")

    loader = GraphLoader(brain_dir)
    parser = PrimitivesParser()
    deriver = Deriver(loader, parser)

    result = deriver.derive(args.expression)

    print("=" * 50)
    print("形式化推导结果")
    print("=" * 50)
    print(f"输入: {result.input_expression}")
    print(f"操作: {result.operation}")
    print(f"结果: {'✅ True' if result.result else '❌ False'}")

    if result.path:
        print(f"路径: {' → '.join(result.path)}")

    if result.error:
        print(f"错误: {result.error}")

    if result.details and args.verbose:
        print(f"详情: {result.details}")

    return 0 if result.result else 1


def cmd_stats(args):
    """图谱统计"""
    brain_dir = Path(args.brain_dir) if args.brain_dir else Path(".brain")

    loader = GraphLoader(brain_dir)
    stats = loader.get_statistics()

    print("=" * 50)
    print("图谱统计")
    print("=" * 50)
    print(f"总节点数: {stats['total_nodes']}")
    print(f"总边数: {stats['total_edges']}")
    print(f"孤岛数: {stats['islands']} ({stats['island_rate']:.1%})")
    print(f"平均入度: {stats['avg_in_degree']:.2f}")
    print(f"平均出度: {stats['avg_out_degree']:.2f}")

    print("\n层级分布:")
    for layer, count in sorted(stats['layer_distribution'].items()):
        print(f"  {layer}: {count}")

    if args.islands:
        islands = loader.find_islands()
        print(f"\n孤岛文件 ({len(islands)}):")
        for island in islands[:20]:
            print(f"  - {island}")
        if len(islands) > 20:
            print(f"  ... 还有 {len(islands) - 20} 个")


def cmd_rules(args):
    """列出规则"""
    rules_dir = Path(args.rules_dir) if args.rules_dir else Path(__file__).parent / "rules"

    evaluator = RuleEvaluator(rules_dir)
    rules = evaluator.get_available_rules()

    print("=" * 50)
    print("可用规则")
    print("=" * 50)

    # 按文件分组
    by_file = {}
    for r in rules:
        file = r['file']
        if file not in by_file:
            by_file[file] = []
        by_file[file].append(r)

    for file, rule_list in by_file.items():
        print(f"\n📁 {file}.yaml")
        for r in rule_list:
            status = "✅" if r['enabled'] else "❌"
            print(f"  {status} [{r['severity']}] {r['id']}: {r['name']}")


def cmd_violations(args):
    """查找层级违规"""
    brain_dir = Path(args.brain_dir) if args.brain_dir else Path(".brain")

    loader = GraphLoader(brain_dir)
    violations = loader.find_layer_violations()

    print("=" * 50)
    print("层级违规")
    print("=" * 50)

    if violations:
        for v in violations:
            print(f"  🔴 {v['source']} → {v['target']}")
            print(f"      流向: {v['flow']} ({v['type']})")
    else:
        print("  ✅ 无层级违规")


def main():
    parser = argparse.ArgumentParser(
        description="统一约束框架 CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s check                           # 执行全量检查
  %(prog)s check --rules meta-rules        # 只检查元规则
  %(prog)s check --target L0/xxx          # 检查特定节点
  %(prog)s check --json                    # JSON 输出
  %(prog)s derive "Being ⊢ Dynamics"      # 形式化推导
  %(prog)s stats                           # 图谱统计
  %(prog)s stats --islands                # 显示孤岛
  %(prog)s rules                          # 列出规则
  %(prog)s violations                     # 查找层级违规
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="子命令")

    # check 子命令
    check_parser = subparsers.add_parser("check", help="执行约束检查")
    check_parser.add_argument("--brain-dir", help=".brain 目录路径")
    check_parser.add_argument("--rules-dir", help="规则目录路径")
    check_parser.add_argument("--target", help="目标节点")
    check_parser.add_argument("--rules", nargs="+", help="指定规则文件")
    check_parser.add_argument("--json", action="store_true", help="JSON 输出")
    check_parser.set_defaults(func=cmd_check)

    # derive 子命令
    derive_parser = subparsers.add_parser("derive", help="形式化推导")
    derive_parser.add_argument("--brain-dir", help=".brain 目录路径")
    derive_parser.add_argument("expression", help="推导表达式")
    derive_parser.add_argument("--verbose", "-v", action="store_true", help="详细输出")
    derive_parser.set_defaults(func=cmd_derive)

    # stats 子命令
    stats_parser = subparsers.add_parser("stats", help="图谱统计")
    stats_parser.add_argument("--brain-dir", help=".brain 目录路径")
    stats_parser.add_argument("--islands", action="store_true", help="显示孤岛")
    stats_parser.set_defaults(func=cmd_stats)

    # rules 子命令
    rules_parser = subparsers.add_parser("rules", help="列出规则")
    rules_parser.add_argument("--rules-dir", help="规则目录路径")
    rules_parser.set_defaults(func=cmd_rules)

    # violations 子命令
    violations_parser = subparsers.add_parser("violations", help="查找层级违规")
    violations_parser.add_argument("--brain-dir", help=".brain 目录路径")
    violations_parser.set_defaults(func=cmd_violations)

    args = parser.parse_args()

    if hasattr(args, "func"):
        try:
            exit_code = args.func(args)
            sys.exit(exit_code)
        except FileNotFoundError as e:
            print(f"错误: {e}")
            print("提示: 请确保 .brain/graph.json 存在")
            sys.exit(1)
        except Exception as e:
            print(f"错误: {e}")
            sys.exit(1)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
