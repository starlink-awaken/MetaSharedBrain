"""
PrimitivesParser - 形式化符号解析器

解析 primitives 形式化符号
支持 ⊢⊕⟲⇸→∈∀∃ 等符号的解析和规范化
"""

from dataclasses import dataclass
from enum import Enum


class SymbolCategory(Enum):
    """符号类别"""
    SET_THEORY = "set_theory"      # 集合论
    LOGIC = "logic"                # 逻辑
    RELATION = "relation"          # 关系
    MODAL = "modal"                # 模态
    TEMPORAL = "temporal"          # 时序
    TYPE = "type"                  # 类型


# 符号映射表
SYMBOL_MAPPING = {
    # 集合论 (Set Theory)
    '∈': ('member_of', SymbolCategory.SET_THEORY, '属于'),
    '∉': ('not_member_of', SymbolCategory.SET_THEORY, '不属于'),
    '⊆': ('subset_of', SymbolCategory.SET_THEORY, '包含于'),
    '⊇': ('superset_of', SymbolCategory.SET_THEORY, '包含'),
    '⊂': ('proper_subset', SymbolCategory.SET_THEORY, '真包含于'),
    '⊃': ('proper_superset', SymbolCategory.SET_THEORY, '真包含'),
    '∪': ('union', SymbolCategory.SET_THEORY, '并集'),
    '∩': ('intersection', SymbolCategory.SET_THEORY, '交集'),
    '∅': ('empty_set', SymbolCategory.SET_THEORY, '空集'),

    # 逻辑 (Logic)
    '¬': ('not', SymbolCategory.LOGIC, '非'),
    '∧': ('and', SymbolCategory.LOGIC, '且'),
    '∨': ('or', SymbolCategory.LOGIC, '或'),
    '→': ('implies', SymbolCategory.LOGIC, '蕴含'),
    '↔': ('iff', SymbolCategory.LOGIC, '等价'),
    '∀': ('for_all', SymbolCategory.LOGIC, '任意'),
    '∃': ('exists', SymbolCategory.LOGIC, '存在'),
    '⊤': ('true', SymbolCategory.LOGIC, '真'),
    '⊥': ('false', SymbolCategory.LOGIC, '假'),

    # 关系 (Relation) - 核心符号
    '⊢': ('derives', SymbolCategory.RELATION, '推导'),
    '⊣': ('depends_on', SymbolCategory.RELATION, '依赖'),
    '⊕': ('conflicts', SymbolCategory.RELATION, '冲突'),
    '⟲': ('bootstrap', SymbolCategory.RELATION, '闭环'),
    '⇸': ('validates', SymbolCategory.RELATION, '验证'),
    '↝': ('leads_to', SymbolCategory.RELATION, '导致'),

    # 模态 (Modal)
    '□': ('necessarily', SymbolCategory.MODAL, '必然'),
    '◇': ('possibly', SymbolCategory.MODAL, '可能'),
    '◻': ('obligatory', SymbolCategory.MODAL, '应当'),
    '◇̷': ('permitted', SymbolCategory.MODAL, '允许'),

    # 时序 (Temporal)
    '◁': ('precedes', SymbolCategory.TEMPORAL, '先于'),
    '▷': ('follows', SymbolCategory.TEMPORAL, '后于'),
    '⟹': ('eventually', SymbolCategory.TEMPORAL, '最终'),
    '⚡': ('immediately', SymbolCategory.TEMPORAL, '立即'),

    # 类型 (Type)
    ':': ('has_type', SymbolCategory.TYPE, '类型'),
    '::': ('instance_of', SymbolCategory.TYPE, '实例'),
    'λ': ('lambda', SymbolCategory.TYPE, 'lambda'),
}

# 层级符号
LAYER_SYMBOLS = {
    'L-2': 'origin',
    'L-1': 'philosophy',
    'L0': 'heaven',
    'L1': 'vision',
    'L2': 'governance',
    'L3': 'actors',
    'L4': 'operations',
    'L5': 'output',
    'L6': 'support',
}


@dataclass
class ParsedSymbol:
    """解析后的符号"""
    symbol: str
    name: str
    category: SymbolCategory
    chinese: str


@dataclass
class ParsedExpression:
    """解析后的表达式"""
    raw: str
    operation: str | None
    left: str | None
    right: str | None
    symbols: list[ParsedSymbol]
    is_valid: bool = True
    error: str | None = None


class PrimitivesParser:
    """形式化符号解析器"""

    def __init__(self):
        self.symbol_mapping = SYMBOL_MAPPING
        self.relation_symbols = {'⊢', '⊣', '⊕', '⟲', '⇸', '↝'}
        self.operator_symbols = {'→', '↔', '∧', '∨', '¬'}

    def parse(self, expression: str) -> ParsedExpression:
        """
        解析表达式

        Args:
            expression: 原始表达式，如 "Being ⊢ Dynamics"

        Returns:
            ParsedExpression 对象
        """
        if not expression or not expression.strip():
            return ParsedExpression(
                raw=expression,
                operation=None,
                left=None,
                right=None,
                symbols=[],
                is_valid=False,
                error="Empty expression"
            )

        # 提取所有符号
        symbols = self._extract_symbols(expression)

        # 查找关系运算符
        for rel_symbol in self.relation_symbols:
            if rel_symbol in expression:
                parts = expression.split(rel_symbol)
                if len(parts) == 2:
                    return ParsedExpression(
                        raw=expression,
                        operation=self.symbol_mapping.get(rel_symbol, (rel_symbol, None, ""))[0],
                        left=parts[0].strip(),
                        right=parts[1].strip(),
                        symbols=symbols,
                        is_valid=True
                    )

        # 查找其他运算符
        for op_symbol in self.operator_symbols:
            if op_symbol in expression:
                parts = expression.split(op_symbol)
                if len(parts) == 2:
                    return ParsedExpression(
                        raw=expression,
                        operation=self.symbol_mapping.get(op_symbol, (op_symbol, None, ""))[0],
                        left=parts[0].strip(),
                        right=parts[1].strip(),
                        symbols=symbols,
                        is_valid=True
                    )

        # 无运算符，作为单值处理
        return ParsedExpression(
            raw=expression,
            operation=None,
            left=expression.strip(),
            right=None,
            symbols=symbols,
            is_valid=True
        )

    def _extract_symbols(self, text: str) -> list[ParsedSymbol]:
        """提取文本中的所有符号"""
        results = []
        for char in text:
            if char in self.symbol_mapping:
                name, category, chinese = self.symbol_mapping[char]
                results.append(ParsedSymbol(
                    symbol=char,
                    name=name,
                    category=category,
                    chinese=chinese
                ))
        return results

    def normalize(self, text: str) -> str:
        """
        规范化文本中的符号

        Args:
            text: 原始文本

        Returns:
            规范化后的文本，符号替换为英文名称
        """
        result = text
        for char, (name, _, _) in self.symbol_mapping.items():
            result = result.replace(char, f"[{name}]")
        return result

    def denormalize(self, text: str) -> str:
        """
        反规范化 - 将英文名称转回符号

        Args:
            text: 规范化后的文本

        Returns:
            原始文本
        """
        result = text
        for char, (name, _, _) in self.symbol_mapping.items():
            result = result.replace(f"[{name}]", char)
        return result

    def is_valid_layer(self, layer: str) -> bool:
        """检查是否是有效的层级"""
        return layer in LAYER_SYMBOLS

    def get_layer_name(self, layer: str) -> str | None:
        """获取层级名称"""
        return LAYER_SYMBOLS.get(layer)

    def format_derivation(self, left: str, right: str) -> str:
        """格式化推导表达式"""
        return f"{left} ⊢ {right}"

    def format_conflict(self, left: str, right: str) -> str:
        """格式化冲突表达式"""
        return f"{left} ⊕ {right}"

    def format_bootstrap(self, dimension: str = "ℒ") -> str:
        """格式化闭环表达式"""
        return f"{dimension} ⟲"

    def validate_expression(self, expression: str) -> tuple:
        """
        验证表达式是否合法

        Returns:
            (is_valid, error_message)
        """
        parsed = self.parse(expression)

        if not parsed.is_valid:
            return False, parsed.error

        # 检查必要元素
        if parsed.operation in self.relation_symbols:
            if not parsed.left or not parsed.right:
                return False, f"Operation {parsed.operation} requires both left and right operands"

        return True, None


def main():
    """CLI 测试入口"""
    import argparse

    parser = argparse.ArgumentParser(description="PrimitivesParser CLI")
    parser.add_argument("expression", type=str, help="Expression to parse")
    parser.add_argument("--normalize", action="store_true", help="Normalize expression")
    parser.add_argument("--validate", action="store_true", help="Validate expression")

    args = parser.parse_args()

    p = PrimitivesParser()

    if args.normalize:
        result = p.normalize(args.expression)
        print(f"Normalized: {result}")
    elif args.validate:
        is_valid, error = p.validate_expression(args.expression)
        if is_valid:
            print("✓ Valid expression")
        else:
            print(f"✗ Invalid: {error}")
    else:
        result = p.parse(args.expression)
        print("=== Parsed Expression ===")
        print(f"  Raw: {result.raw}")
        print(f"  Operation: {result.operation}")
        print(f"  Left: {result.left}")
        print(f"  Right: {result.right}")
        print(f"  Valid: {result.is_valid}")
        if result.symbols:
            print("  Symbols:")
            for s in result.symbols:
                print(f"    - {s.symbol} ({s.name}, {s.chinese})")


if __name__ == "__main__":
    main()
