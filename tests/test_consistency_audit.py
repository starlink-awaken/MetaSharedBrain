"""
Unit tests for consistency_audit.py — SharedBrain 系统一致性审计模块

Tests cover:
- resolve_layer(): valid layer strings, directory-based defaults
- get_pillar(): path → pillar extraction
- extract_links(): markdown link parsing
- is_valid_layer_reference(): layer string validation
- AuditIssue dataclass: creation and fields
- AuditResult dataclass: creation, add_issue(), severity counts
- audit_pillar_structure(): with real/temp directory structures
- run_audit(): integration test against live ROOT_DIR
"""

import sys
from pathlib import Path

import pytest

# ── Import the module under test ──────────────────────────────────────────────
sys.path.insert(0, str(Path(__file__).parent.parent / "10-support/01-scripts"))

try:
    import consistency_audit
    from consistency_audit import (
        AuditIssue,
        AuditResult,
        audit_pillar_structure,
        extract_links,
        get_pillar,
        is_valid_layer_reference,
        resolve_layer,
        run_audit,
    )
except ImportError as e:
    pytest.skip(f"consistency_audit module not available: {e}", allow_module_level=True)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Fixtures
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@pytest.fixture
def empty_layer_config():
    """Completely empty layer map — causes early-return of 'L4' for any path."""
    return {}


@pytest.fixture
def sparse_layer_config():
    """Non-empty config with no patterns that match the tested paths.

    This exercises the *directory-based fallback* code-path inside resolve_layer()
    (the early ``if not layer_map_config: return "L4"`` guard is bypassed, but no
    explicit pattern matches, so the function reaches the directory-default dict).
    """
    return {
        "layer_mapping": {
            "L4": ["99-nevermatches/**"],  # won't match any test path
        },
        "exceptions": {},
    }


@pytest.fixture
def minimal_layer_config():
    """Minimal layer map with a single explicit L2 pattern."""
    return {
        "layer_mapping": {
            "L2": ["04-governance/**"],
            "L0": ["02-heaven/**"],
        },
        "exceptions": {
            "ignored": ["node_modules/**"],
            "readonly": ["*.lock"],
        },
    }


@pytest.fixture
def full_pillar_tmp(tmp_path):
    """temp dir with ALL 11 PILLARS present (correct structure)."""
    pillars = [
        "00-origin", "01-philosophy", "02-heaven", "03-vision",
        "04-governance", "05-actors", "06-context", "07-memory",
        "08-infrastructure", "09-output", "10-support",
    ]
    for p in pillars:
        (tmp_path / p).mkdir()
    return tmp_path


@pytest.fixture
def partial_pillar_tmp(tmp_path):
    """temp dir with only some pillars — triggers missing-pillar issues."""
    for p in ["00-origin", "01-philosophy", "04-governance"]:
        (tmp_path / p).mkdir()
    return tmp_path


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# resolve_layer()
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class TestResolveLayer:
    """resolve_layer() maps a relative file path to a layer string."""

    def test_empty_config_returns_L4_default(self, empty_layer_config):
        """When no layer_map_config is provided the function returns 'L4'."""
        result = resolve_layer("some/unknown/path.md", empty_layer_config)
        assert result == "L4"

    def test_directory_mapping_origin_returns_L_minus2(self, sparse_layer_config):
        """00-origin directory should resolve to L-2 via directory fallback."""
        result = resolve_layer("00-origin/META.md", sparse_layer_config)
        assert result == "L-2"

    def test_directory_mapping_philosophy_returns_L_minus1(self, sparse_layer_config):
        """01-philosophy directory resolves to L-1."""
        result = resolve_layer("01-philosophy/foundations.md", sparse_layer_config)
        assert result == "L-1"

    def test_directory_mapping_governance_returns_L2(self, sparse_layer_config):
        """04-governance directory resolves to L2."""
        result = resolve_layer("04-governance/standards.md", sparse_layer_config)
        assert result == "L2"

    def test_directory_mapping_heaven_returns_L0(self, sparse_layer_config):
        """02-heaven directory resolves to L0."""
        result = resolve_layer("02-heaven/dao.md", sparse_layer_config)
        assert result == "L0"

    def test_explicit_layer_mapping_pattern_wins(self, minimal_layer_config):
        """An explicit pattern in layer_mapping beats the directory default."""
        result = resolve_layer("04-governance/deep/nested.md", minimal_layer_config)
        assert result == "L2"

    def test_ignored_exception_returns_L4(self, minimal_layer_config):
        """Paths matching an ignored exception pattern always return 'L4'."""
        result = resolve_layer("node_modules/some/lib.md", minimal_layer_config)
        assert result == "L4"

    def test_unknown_top_level_directory_returns_L4(self, sparse_layer_config):
        """Paths with an unrecognised top-level directory fall back to 'L4'."""
        result = resolve_layer("99-whatever/file.md", sparse_layer_config)
        assert result == "L4"


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# get_pillar()
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class TestGetPillar:
    """get_pillar() extracts the top-level pillar directory from a relative path."""

    def test_known_pillar_returned_directly(self):
        assert get_pillar("04-governance/standards.md") == "04-governance"

    def test_deeply_nested_path_still_returns_pillar(self):
        assert get_pillar("08-infrastructure/02-systems/core/loader.py") == "08-infrastructure"

    def test_unknown_first_directory_returns_unknown(self):
        assert get_pillar("99-random/file.md") == "unknown"

    def test_all_defined_pillars_are_recognised(self):
        """Every pillar listed in PILLARS dict should be recognised."""
        from consistency_audit import PILLARS
        for pillar in PILLARS:
            assert get_pillar(f"{pillar}/README.md") == pillar


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# extract_links()
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class TestExtractLinks:
    """extract_links() parses markdown link URLs, skipping code fences."""

    def test_single_link_extracted(self):
        content = "See [the docs](../04-governance/STANDARDS.md) for details."
        links = extract_links(content)
        assert "../04-governance/STANDARDS.md" in links

    def test_multiple_links_extracted(self):
        content = (
            "[Link A](path/a.md) and [Link B](https://example.com) "
            "plus [Link C](../other.md)"
        )
        links = extract_links(content)
        assert len(links) == 3
        assert "path/a.md" in links
        assert "https://example.com" in links
        assert "../other.md" in links

    def test_links_inside_fenced_code_block_ignored(self):
        content = (
            "Normal [real link](target.md)\n"
            "```markdown\n"
            "[fake link](should_not_appear.md)\n"
            "```\n"
        )
        links = extract_links(content)
        assert "target.md" in links
        assert "should_not_appear.md" not in links

    def test_inline_code_links_ignored(self):
        content = "Use `[inline](ignored.md)` but see [real](real.md)"
        links = extract_links(content)
        assert "real.md" in links
        assert "ignored.md" not in links

    def test_empty_content_returns_empty_list(self):
        assert extract_links("") == []
        assert extract_links("No links here, just plain text.") == []


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# is_valid_layer_reference()
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class TestIsValidLayerReference:
    """is_valid_layer_reference() validates layer strings against LAYER_ORDER."""

    @pytest.mark.parametrize("layer", ["L-2", "L-1", "L0", "L1", "L2", "L3", "L4"])
    def test_all_valid_layers_accepted(self, layer):
        assert is_valid_layer_reference(layer) is True

    @pytest.mark.parametrize("layer", ["L5", "L-3", "L", "l2", "L 2", "", "unknown", "layer2"])
    def test_invalid_layers_rejected(self, layer):
        assert is_valid_layer_reference(layer) is False


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# AuditIssue dataclass
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class TestAuditIssue:
    """AuditIssue is a dataclass capturing a single audit finding."""

    def test_creation_with_required_fields(self):
        issue = AuditIssue(
            category="structure",
            severity="critical",
            path="root",
            message="Missing pillar",
        )
        assert issue.category == "structure"
        assert issue.severity == "critical"
        assert issue.path == "root"
        assert issue.message == "Missing pillar"

    def test_details_defaults_to_none(self):
        issue = AuditIssue(category="link", severity="warning", path="foo.md", message="broken link")
        assert issue.details is None

    def test_details_can_be_set(self):
        issue = AuditIssue(
            category="layer_violation",
            severity="info",
            path="04-governance/doc.md",
            message="Declared layer mismatch",
            details="Expected L2, got L3",
        )
        assert issue.details == "Expected L2, got L3"


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# AuditResult dataclass
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class TestAuditResult:
    """AuditResult aggregates all findings for one audit run."""

    def test_initial_state(self):
        result = AuditResult(status="pass")
        assert result.status == "pass"
        assert result.total_files == 0
        assert result.issues == []
        assert result.critical_count == 0
        assert result.warning_count == 0

    def test_add_issue_appends(self):
        result = AuditResult(status="pass")
        issue = AuditIssue(category="structure", severity="warning", path="root", message="x")
        result.add_issue(issue)
        assert len(result.issues) == 1
        assert result.issues[0] is issue

    def test_severity_counts_are_accurate(self):
        result = AuditResult(status="pass")
        result.add_issue(AuditIssue(category="c", severity="critical", path="p", message="m"))
        result.add_issue(AuditIssue(category="c", severity="critical", path="p", message="m"))
        result.add_issue(AuditIssue(category="c", severity="warning", path="p", message="m"))
        result.add_issue(AuditIssue(category="c", severity="info", path="p", message="m"))

        assert result.critical_count == 2
        assert result.warning_count == 1

    def test_layer_stats_stored(self):
        result = AuditResult(status="pass", layer_stats={"L2": 5, "L3": 10})
        assert result.layer_stats["L2"] == 5
        assert result.layer_stats["L3"] == 10


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# audit_pillar_structure()
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class TestAuditPillarStructure:
    """audit_pillar_structure() checks that all 11 pillars exist under ROOT_DIR."""

    def test_all_pillars_present_no_issues(self, monkeypatch, full_pillar_tmp, capsys):
        monkeypatch.setattr(consistency_audit, "ROOT_DIR", full_pillar_tmp)
        result = AuditResult(status="pass")
        audit_pillar_structure(result)
        assert result.critical_count == 0, (
            f"Unexpected critical issues: {[i.message for i in result.issues]}"
        )

    def test_missing_pillars_adds_critical_issue(self, monkeypatch, partial_pillar_tmp, capsys):
        monkeypatch.setattr(consistency_audit, "ROOT_DIR", partial_pillar_tmp)
        result = AuditResult(status="pass")
        audit_pillar_structure(result)
        assert result.critical_count == 1
        issue = result.issues[0]
        assert issue.severity == "critical"
        assert issue.category == "structure"
        # Some of the 8 missing pillars should be named in the message
        assert "02-heaven" in issue.message or "03-vision" in issue.message

    def test_empty_directory_reports_all_pillars_missing(self, monkeypatch, tmp_path, capsys):
        monkeypatch.setattr(consistency_audit, "ROOT_DIR", tmp_path)
        result = AuditResult(status="pass")
        audit_pillar_structure(result)
        assert result.critical_count == 1
        # All 11 pillars should be listed
        from consistency_audit import PILLARS
        for pillar in PILLARS:
            assert pillar in result.issues[0].message


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# run_audit() — integration
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class TestRunAudit:
    """run_audit() orchestrates all five sub-audits and returns an AuditResult."""

    def test_run_audit_returns_audit_result(self, capsys):
        """Integration: run against the real repo and verify we get a valid result back."""
        result = run_audit()
        assert isinstance(result, AuditResult)

    def test_run_audit_status_is_valid_string(self, capsys):
        result = run_audit()
        assert result.status in ("pass", "warning", "fail")

    def test_run_audit_total_files_is_positive(self, capsys):
        """The real SharedBrain repo has many markdown files."""
        result = run_audit()
        assert result.total_files > 0

    def test_run_audit_timestamp_is_set(self, capsys):
        result = run_audit()
        assert result.timestamp != ""
        # Should look like an ISO-8601 UTC timestamp
        assert "T" in result.timestamp
        assert "Z" in result.timestamp or "+" in result.timestamp
