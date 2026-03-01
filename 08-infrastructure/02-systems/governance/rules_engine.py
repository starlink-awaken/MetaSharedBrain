"""
L0 层规则引擎

负责定义、加载和评估天道层 (L0) 规则。
规则覆盖:
- 02-heaven/ - 天道层
- 00-origin/ - 起源层
- 01-philosophy/ - 哲学层
- */prime-axiom.md - 元公理
- */constitution.md - 宪法
"""

import hashlib
import logging
import re
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


class RuleSeverity(Enum):
    """规则严重程度"""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class RuleAction(Enum):
    """规则动作"""
    ALLOW = "ALLOW"      # 允许
    DENY = "DENY"        # 拒绝
    AUDIT = "AUDIT"      # 审计 (允许但记录)
    ROLLBACK = "ROLLBACK"  # 回滚


class OperationType(Enum):
    """操作类型"""
    READ = "READ"
    WRITE = "WRITE"
    MODIFY = "MODIFY"
    DELETE = "DELETE"
    RENAME = "RENAME"


@dataclass
class Rule:
    """规则定义"""
    id: str
    name: str
    description: str
    pattern: str
    action: RuleAction
    severity: RuleSeverity
    allowed_actors: list[str] = field(default_factory=list)
    requires_approval: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)

    def matches(self, path: str) -> bool:
        """检查路径是否匹配规则"""
        return bool(re.match(self.pattern, path))

    def evaluate(self, operation: 'FileOperation') -> 'RuleEvaluation':
        """评估操作是否符合规则"""
        if not self.matches(operation.path):
            return None

        is_authorized = (
            not self.allowed_actors or
            operation.actor in self.allowed_actors
        )

        return RuleEvaluation(
            rule_id=self.id,
            rule_name=self.name,
            allowed=self.action != RuleAction.DENY or is_authorized,
            action=self.action,
            severity=self.severity,
            message=f"Rule {self.id} [{self.name}]: {self.description}",
            requires_approval=self.requires_approval
        )


@dataclass
class RuleEvaluation:
    """规则评估结果"""
    rule_id: str
    rule_name: str
    allowed: bool
    action: RuleAction
    severity: RuleSeverity
    message: str
    requires_approval: bool = False
    evaluation_id: str = field(default_factory=lambda: datetime.utcnow().isoformat())


@dataclass
class FileOperation:
    """文件操作定义"""
    id: str
    actor: str
    path: str
    operation: OperationType
    timestamp: datetime
    content_hash: str | None = None
    previous_hash: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_event(cls, event: dict[str, Any]) -> 'FileOperation':
        """从事件字典创建操作对象"""
        payload = event.get('payload', {})
        return cls(
            id=event.get('id', datetime.utcnow().isoformat()),
            actor=payload.get('actor', event.get('sender', 'unknown')),
            path=payload.get('path', payload.get('target', '')),
            operation=OperationType[payload.get('operation', payload.get('intent', 'READ'))],
            timestamp=datetime.fromisoformat(payload['timestamp']) if 'timestamp' in payload else datetime.utcnow(),
            content_hash=payload.get('content_hash'),
            previous_hash=payload.get('previous_hash'),
            metadata=payload.get('metadata', {})
        )


@dataclass
class L0Violation:
    """L0 违规记录"""
    id: str
    timestamp: datetime
    actor: str
    action: str
    target: str
    rule_id: str
    severity: RuleSeverity
    event_id: str
    description: str
    rollback_status: str = "PENDING"
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """转换为字典"""
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'actor': self.actor,
            'action': self.action,
            'target': self.target,
            'rule_id': self.rule_id,
            'severity': self.severity.value,
            'event_id': self.event_id,
            'description': self.description,
            'rollback_status': self.rollback_status,
            'metadata': self.metadata
        }


class L0RulesEngine:
    """
    L0 层规则引擎

    定义和验证天道规则，保护核心文件免受未授权修改。
    """

    # 默认规则集
    DEFAULT_RULES = [
        # 元公理保护 - 最严格保护
        {
            "id": "L0-R1",
            "name": "Prime Axiom Immutability",
            "description": "元公理文件不可修改",
            "pattern": r".*prime-axiom\.md$",
            "action": "DENY",
            "severity": "CRITICAL",
            "allowed_actors": ["@Prime"],
            "requires_approval": True
        },
        # 宪法保护 - 需要特殊流程
        {
            "id": "L0-R2",
            "name": "Constitution Amendment Process",
            "description": "宪法修改必须通过 RFC 流程",
            "pattern": r".*constitution\.md$",
            "action": "AUDIT",
            "severity": "HIGH",
            "allowed_actors": ["@Prime", "@Sage", "ConstitutionGuardian"],
            "requires_approval": True
        },
        # 天道层保护
        {
            "id": "L0-R3",
            "name": "Heaven Layer Protection",
            "description": "天道层文件修改需要 L0 授权",
            "pattern": r"02-heaven/.*",
            "action": "AUDIT",
            "severity": "HIGH",
            "allowed_actors": ["@Prime", "@Sage", "HeavenKeeper"],
            "requires_approval": False
        },
        # 起源层保护
        {
            "id": "L0-R4",
            "name": "Origin Layer Protection",
            "description": "起源层文件修改需要授权",
            "pattern": r"00-origin/.*",
            "action": "AUDIT",
            "severity": "HIGH",
            "allowed_actors": ["@Prime", "@Sage", "OriginKeeper"],
            "requires_approval": False
        },
        # 哲学层保护
        {
            "id": "L0-R5",
            "name": "Philosophy Layer Protection",
            "description": "哲学层核心文件保护",
            "pattern": r"01-philosophy/.*",
            "action": "AUDIT",
            "severity": "MEDIUM",
            "allowed_actors": ["@Prime", "@Sage", "PhilosophyKeeper"],
            "requires_approval": False
        },
        # 核心元数据保护
        {
            "id": "L0-R6",
            "name": "Meta Rules Protection",
            "description": "元规则文件保护",
            "pattern": r".*meta-rules\.md$",
            "action": "DENY",
            "severity": "CRITICAL",
            "allowed_actors": ["@Prime"],
            "requires_approval": True
        },
        # 伦理法律文件保护
        {
            "id": "L0-R7",
            "name": "Ethics Law Protection",
            "description": "伦理法律文件保护",
            "pattern": r".*ethics-law\.md$",
            "action": "AUDIT",
            "severity": "HIGH",
            "allowed_actors": ["@Prime", "@Sage", "EthicsGuardian"],
            "requires_approval": True
        },
        # 治理法律文件保护
        {
            "id": "L0-R8",
            "name": "Governance Law Protection",
            "description": "治理法律文件保护",
            "pattern": r".*governance-law\.md$",
            "action": "AUDIT",
            "severity": "HIGH",
            "allowed_actors": ["@Prime", "@Sage", "GovernanceGuardian"],
            "requires_approval": True
        },
    ]

    def __init__(self, custom_rules: list[dict] = None, base_path: str = None):
        """
        初始化规则引擎

        Args:
            custom_rules: 自定义规则列表，将添加到默认规则
            base_path: 项目根路径，用于规则路径解析
        """
        self.base_path = Path(base_path) if base_path else Path.cwd()
        self.rules: list[Rule] = []
        self.violations: list[L0Violation] = []
        self.file_hashes: dict[str, str] = {}
        self._load_rules(custom_rules)
        logger.info(f"L0RulesEngine initialized with {len(self.rules)} rules")

    def _load_rules(self, custom_rules: list[dict] = None):
        """加载规则"""
        # 加载默认规则
        for rule_data in self.DEFAULT_RULES:
            rule = Rule(
                id=rule_data['id'],
                name=rule_data['name'],
                description=rule_data['description'],
                pattern=rule_data['pattern'],
                action=RuleAction[rule_data['action']],
                severity=RuleSeverity[rule_data['severity']],
                allowed_actors=rule_data.get('allowed_actors', []),
                requires_approval=rule_data.get('requires_approval', False),
                metadata=rule_data.get('metadata', {})
            )
            self.rules.append(rule)

        # 加载自定义规则
        if custom_rules:
            for rule_data in custom_rules:
                rule = Rule(
                    id=rule_data.get('id', f"CUSTOM-{len(self.rules)+1}"),
                    name=rule_data.get('name', 'Custom Rule'),
                    description=rule_data.get('description', ''),
                    pattern=rule_data['pattern'],
                    action=RuleAction[rule_data.get('action', 'AUDIT')],
                    severity=RuleSeverity[rule_data.get('severity', 'MEDIUM')],
                    allowed_actors=rule_data.get('allowed_actors', []),
                    requires_approval=rule_data.get('requires_approval', False),
                    metadata=rule_data.get('metadata', {})
                )
                self.rules.append(rule)

    def evaluate(self, operation: FileOperation) -> list[RuleEvaluation]:
        """
        评估操作是否符合所有规则

        Args:
            operation: 文件操作对象

        Returns:
            规则评估结果列表
        """
        evaluations = []
        for rule in self.rules:
            if rule.matches(operation.path):
                evaluation = rule.evaluate(operation)
                if evaluation:
                    evaluations.append(evaluation)
                    logger.debug(
                        f"Rule {rule.id} evaluated for {operation.path}: "
                        f"allowed={evaluation.allowed}, severity={evaluation.severity.value}"
                    )

        if not evaluations:
            # 没有匹配规则，默认允许
            evaluations.append(RuleEvaluation(
                rule_id="NONE",
                rule_name="Default",
                allowed=True,
                action=RuleAction.ALLOW,
                severity=RuleSeverity.LOW,
                message=f"No rules matched for {operation.path}"
            ))

        return evaluations

    def is_allowed(self, operation: FileOperation) -> bool:
        """
        检查操作是否被允许

        Args:
            operation: 文件操作对象

        Returns:
            True 如果所有匹配规则都允许该操作
        """
        evaluations = self.evaluate(operation)
        return all(e.allowed for e in evaluations)

    def get_max_severity(self, evaluations: list[RuleEvaluation]) -> RuleSeverity:
        """获取评估结果中的最高严重程度"""
        severity_order = {
            RuleSeverity.LOW: 0,
            RuleSeverity.MEDIUM: 1,
            RuleSeverity.HIGH: 2,
            RuleSeverity.CRITICAL: 3
        }
        return max(evaluations, key=lambda e: severity_order.get(e.severity, 0)).severity

    def record_violation(self, operation: FileOperation, evaluations: list[RuleEvaluation]) -> L0Violation:
        """
        记录违规行为

        Args:
            operation: 文件操作对象
            evaluations: 规则评估结果

        Returns:
            违规记录对象
        """
        denied_evaluations = [e for e in evaluations if not e.allowed]
        if not denied_evaluations:
            # 没有拒绝的规则，但可能是 AUDIT 类型需要记录
            audit_evaluations = [e for e in evaluations if e.action == RuleAction.AUDIT]
            if not audit_evaluations:
                return None

            # 记录审计类型违规 (需要审批但未获得)
            needs_approval = [e for e in audit_evaluations if e.requires_approval]
            if not needs_approval:
                return None

        # 获取最严重的违规
        max_severity = self.get_max_severity(denied_evaluations or evaluations)
        denied_rules = denied_evaluations or evaluations

        violation = L0Violation(
            id=f"VIO-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{operation.id[:8]}",
            timestamp=datetime.utcnow(),
            actor=operation.actor,
            action=operation.operation.value,
            target=operation.path,
            rule_id=denied_rules[0].rule_id,
            severity=max_severity,
            event_id=operation.id,
            description="; ".join(e.message for e in denied_rules),
            rollback_status="PENDING" if any(e.action == RuleAction.DENY for e in denied_rules) else "NOT_REQUIRED"
        )

        self.violations.append(violation)
        logger.warning(f"L0 Violation recorded: {violation.id} by {operation.actor} on {operation.path}")

        return violation

    def compute_file_hash(self, file_path: Path) -> str:
        """计算文件 SHA256 哈希"""
        if not file_path.exists():
            return ""

        with open(file_path, 'rb') as f:
            content = f.read()
            return hashlib.sha256(content).hexdigest()

    def snapshot_l0_files(self) -> dict[str, str]:
        """
        对所有 L0 文件进行哈希快照

        Returns:
            文件路径到哈希值的映射
        """
        snapshots = {}
        l0_dirs = ['02-heaven', '00-origin', '01-philosophy']

        for l0_dir in l0_dirs:
            dir_path = self.base_path / l0_dir
            if dir_path.exists():
                for file_path in dir_path.rglob('*.md'):
                    rel_path = str(file_path.relative_to(self.base_path))
                    snapshots[rel_path] = self.compute_file_hash(file_path)

        # 查找所有 prime-axiom.md 和 constitution.md
        for pattern in ['**/prime-axiom.md', '**/constitution.md']:
            for file_path in self.base_path.glob(pattern):
                rel_path = str(file_path.relative_to(self.base_path))
                snapshots[rel_path] = self.compute_file_hash(file_path)

        self.file_hashes = snapshots
        logger.info(f"L0 file snapshot: {len(snapshots)} files hashed")
        return snapshots

    def detect_changes(self, current_snapshot: dict[str, str]) -> list[dict[str, Any]]:
        """
        检测 L0 文件变化

        Args:
            current_snapshot: 当前文件哈希快照

        Returns:
            变化列表
        """
        changes = []
        for path, current_hash in current_snapshot.items():
            previous_hash = self.file_hashes.get(path)
            if previous_hash and previous_hash != current_hash:
                changes.append({
                    'path': path,
                    'previous_hash': previous_hash,
                    'current_hash': current_hash,
                    'change_type': 'MODIFIED'
                })
            elif not previous_hash:
                changes.append({
                    'path': path,
                    'previous_hash': None,
                    'current_hash': current_hash,
                    'change_type': 'NEW'
                })

        # 检测删除的文件
        for path in self.file_hashes:
            if path not in current_snapshot:
                changes.append({
                    'path': path,
                    'previous_hash': self.file_hashes[path],
                    'current_hash': None,
                    'change_type': 'DELETED'
                })

        if changes:
            logger.warning(f"Detected {len(changes)} L0 file changes")

        return changes

    def export_rules(self) -> dict[str, Any]:
        """导出规则配置"""
        return {
            'rules_count': len(self.rules),
            'rules': [
                {
                    'id': r.id,
                    'name': r.name,
                    'description': r.description,
                    'pattern': r.pattern,
                    'action': r.action.value,
                    'severity': r.severity.value,
                    'allowed_actors': r.allowed_actors,
                    'requires_approval': r.requires_approval
                }
                for r in self.rules
            ],
            'violations_count': len(self.violations),
            'exported_at': datetime.utcnow().isoformat()
        }

    def get_violations_report(self) -> dict[str, Any]:
        """获取违规报告"""
        severity_counts = {}
        actor_counts = {}
        for v in self.violations:
            severity_counts[v.severity.value] = severity_counts.get(v.severity.value, 0) + 1
            actor_counts[v.actor] = actor_counts.get(v.actor, 0) + 1

        return {
            'total_violations': len(self.violations),
            'by_severity': severity_counts,
            'by_actor': actor_counts,
            'recent_violations': [v.to_dict() for v in self.violations[-10:]],
            'generated_at': datetime.utcnow().isoformat()
        }
