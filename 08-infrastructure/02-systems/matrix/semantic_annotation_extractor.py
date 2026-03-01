import ast
import logging
import re
from pathlib import Path

from semantic_mapping_models import BindingType, SemanticBinding, VerificationMethod

logger = logging.getLogger(__name__)


class SemanticAnnotationExtractor:
    """
    Extracts semantic binding annotations from docstrings.

    Parses @semantic-binding-layer, @binding-type, @binding-confidence,
    etc. tags from docstrings to auto-discover bindings.
    """

    ANNOTATION_PATTERN = r"@([\w-]+):\s*(.+?)(?=@|\Z)"

    def __init__(self):
        self.bindings_discovered = []

    def extract_from_file(self, file_path: str) -> list[SemanticBinding]:
        with open(file_path) as f:
            content = f.read()

        tree = ast.parse(content)
        bindings = []

        for node in ast.walk(tree):
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                docstring = ast.get_docstring(node)
                if docstring:
                    binding = self._parse_annotations(docstring, file_path, node)
                    if binding:
                        bindings.append(binding)

        return bindings

    def _parse_annotations(
        self, docstring: str, file_path: str, node: ast.AST
    ) -> SemanticBinding | None:
        annotations = self._extract_annotations(docstring)

        if "semantic-binding-layer" not in annotations:
            return None

        pattern_id = annotations["semantic-binding-layer"].strip()
        binding_type_str = annotations.get("binding-type", "instantiation").strip()
        confidence_str = annotations.get("binding-confidence", "0.5").strip()

        try:
            confidence = float(confidence_str)
        except ValueError:
            confidence = 0.5

        try:
            binding_type = BindingType(binding_type_str)
        except ValueError:
            binding_type = BindingType.INSTANTIATION

        node_name = node.name if hasattr(node, "name") else "unknown"
        impl_node_id = f"{Path(file_path).stem}:{node_name}"

        evidence = []
        if hasattr(node, "lineno"):
            evidence.append(f"{file_path}:{node.lineno}")

        evidence.extend(annotations.get("evidence", []))

        binding = SemanticBinding(
            meta_pattern_id=pattern_id,
            impl_node_id=impl_node_id,
            binding_type=binding_type,
            confidence=confidence,
            verification_method=VerificationMethod.CODE_ANALYSIS,
            evidence=evidence,
            description=annotations.get("description", ""),
        )

        return binding

    def _extract_annotations(self, docstring: str) -> dict[str, any]:
        annotations = {}
        matches = re.finditer(self.ANNOTATION_PATTERN, docstring, re.DOTALL)

        for match in matches:
            key = match.group(1)
            value = match.group(2).strip()

            if key in annotations:
                if isinstance(annotations[key], list):
                    annotations[key].append(value)
                else:
                    annotations[key] = [annotations[key], value]
            else:
                annotations[key] = value

        return annotations

    def extract_from_directory(self, directory: str) -> list[SemanticBinding]:
        path = Path(directory)
        bindings = []

        for py_file in path.rglob("*.py"):
            try:
                file_bindings = self.extract_from_file(str(py_file))
                bindings.extend(file_bindings)
                if file_bindings:
                    logger.info(f"Extracted {len(file_bindings)} bindings from {py_file}")
            except Exception as e:
                logger.warning(f"Failed to extract from {py_file}: {e}")

        return bindings

    def merge_with_yaml_bindings(
        self, yaml_bindings: list[SemanticBinding], discovered_bindings: list[SemanticBinding]
    ) -> list[SemanticBinding]:
        yaml_ids = {(b.meta_pattern_id, b.impl_node_id) for b in yaml_bindings}
        {(b.meta_pattern_id, b.impl_node_id) for b in discovered_bindings}

        new_discovered = [
            b for b in discovered_bindings if (b.meta_pattern_id, b.impl_node_id) not in yaml_ids
        ]

        merged = yaml_bindings + new_discovered
        logger.info(
            f"Merged: {len(yaml_bindings)} from YAML + {len(new_discovered)} "
            f"newly discovered = {len(merged)} total"
        )

        return merged
