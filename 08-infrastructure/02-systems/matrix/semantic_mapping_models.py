"""
Semantic Mapping Layer - Data Models

Defines the core dataclasses for semantic bindings between Meta-Patterns
and implementation nodes in the codebase.

@binding-layer: "SemanticMappingModels"
@semantic-binding: instantiation
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class BindingType(Enum):
    """Type of binding between Meta-Pattern and implementation node."""

    INSTANTIATION = "instantiation"  # Pattern directly instantiated
    EXEMPLAR = "exemplar"  # Pattern exemplified by code
    VALIDATOR = "validator"  # Pattern validates/constrains code
    ORCHESTRATOR = "orchestrator"  # Pattern orchestrates subsystems
    EMERGENT = "emergent"  # Pattern emerges from interaction


class VerificationMethod(Enum):
    """Method used to verify pattern state."""

    CODE_ANALYSIS = "code_analysis"  # Static analysis of implementation
    RUNTIME_STATE = "runtime_state"  # Inspection at runtime
    FORMAL_PROOF = "formal_proof"  # Mathematical/logical proof
    EXEMPLAR_LOOKUP = "exemplar_lookup"  # Lookup in exemplar library
    BEHAVIORAL = "behavioral"  # Behavioral validation
    CONSISTENCY_CHECK = "consistency_check"  # Cross-constraint consistency
    AUDIT_LOG = "audit_log"  # Historical audit trail


@dataclass
class MetaPattern:
    """Represents a Meta-Pattern from the philosophical layer (L-2/L-3)."""

    id: str
    """Unique identifier (e.g., 'HierarchyEmergence')."""

    name: str
    """Human-readable name."""

    source_file: str
    """Path to file defining this pattern (e.g., '00-origin/02-meta-arch/core/-patterns.md')."""

    layer: str
    """Layer where pattern is defined (e.g., 'L-2', 'L-3')."""

    definition: str
    """Formal definition or description."""

    created_at: str = ""
    """ISO 8601 timestamp."""

    metadata: dict[str, Any] = field(default_factory=dict)
    """Additional metadata."""


@dataclass
class ImplementationNode:
    """Represents a code implementation node that embodies a pattern."""

    id: str
    """Unique identifier (e.g., 'cortex.py:Cortex.sense')."""

    module: str
    """Python module path (e.g., 'cortex.cortex')."""

    name: str
    """Object/function/method name (e.g., 'Cortex' or 'Cortex.sense')."""

    file_path: str
    """Relative path to source file (e.g., '08-infrastructure/02-systems/cortex/cortex.py')."""

    line_range: tuple = field(default=(0, 0))
    """(start_line, end_line) in source file."""

    node_type: str = "class"
    """Type of node: 'class', 'method', 'function', 'module', 'attribute'."""

    metadata: dict[str, Any] = field(default_factory=dict)
    """Additional metadata."""


@dataclass
class SemanticBinding:
    """
    Represents an explicit binding between a Meta-Pattern and an implementation node.

    This is the core binding that allows Matrix to verify pattern states by
    inspecting actual code/runtime behavior.
    """

    meta_pattern_id: str
    """ID of the Meta-Pattern being bound."""

    impl_node_id: str
    """ID of the implementation node."""

    binding_type: BindingType
    """Type of binding (instantiation, exemplar, validator, etc.)."""

    confidence: float
    """Confidence score [0.0 - 1.0] that binding correctly represents pattern."""

    verification_method: VerificationMethod
    """How to verify this binding."""

    evidence: list[str] = field(default_factory=list)
    """List of evidence strings (code snippets, line numbers, etc.)."""

    description: str = ""
    """Human-readable description of this binding."""

    created_at: str = ""
    """ISO 8601 timestamp."""

    metadata: dict[str, Any] = field(default_factory=dict)
    """Additional metadata."""


@dataclass
class BindingEvidence:
    """Evidence for a semantic binding (used in verification)."""

    binding_id: str
    """ID of the binding this evidence supports."""

    evidence_type: str
    """Type of evidence: 'code_snippet', 'test_case', 'commit', 'audit_log', etc."""

    source: str
    """Source of evidence (file path, test name, commit hash, etc.)."""

    confidence_delta: float
    """Change to binding confidence [−1.0 to +1.0]."""

    description: str = ""
    """Human-readable description."""

    metadata: dict[str, Any] = field(default_factory=dict)
    """Additional metadata."""


@dataclass
class PatternState:
    """
    Represents the actual state of a Meta-Pattern as computed by Matrix.

    Computed by aggregating SemanticBinding confidence scores and verification results.
    """

    pattern_id: str
    """ID of the pattern."""

    coherence_score: float
    """Overall coherence [0.0 - 1.0]."""

    binding_count: int
    """Number of bindings found for this pattern."""

    average_confidence: float
    """Average confidence of all bindings."""

    verification_results: dict[str, bool] = field(default_factory=dict)
    """Verification method → success/failure."""

    last_verified_at: str = ""
    """ISO 8601 timestamp of last verification."""

    issues: list[str] = field(default_factory=list)
    """List of discovered inconsistencies/fractures."""

    metadata: dict[str, Any] = field(default_factory=dict)
    """Additional metadata."""


@dataclass
class SemanticMappingConfig:
    """Configuration for the Semantic Mapping Layer."""

    mapping_file: str = "semantic-mapping.yaml"
    """Path to semantic-mapping.yaml."""

    enable_caching: bool = True
    """Whether to cache loaded mappings."""

    confidence_threshold: float = 0.5
    """Minimum confidence for bindings to be considered valid."""

    verification_methods: list[str] = field(
        default_factory=lambda: ["code_analysis", "runtime_state", "consistency_check"]
    )
    """List of verification methods to use."""

    auto_discover_bindings: bool = False
    """Whether to auto-discover bindings from docstring annotations."""

    metadata: dict[str, Any] = field(default_factory=dict)
    """Additional configuration."""
