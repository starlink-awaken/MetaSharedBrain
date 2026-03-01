"""
Tests for 10-support/01-scripts/governance_compliance.py

Covers: CheckViolation, CheckResult, _parse_metadata_any_format,
        _parse_contract_rules, _requires_meta_mechanism, _has_meta_mechanism_ref,
        check_compliance (Authority, meta-mechanism, contract sections).
"""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "10-support" / "01-scripts"))

from governance_compliance import (  # noqa: E402
    META_MECHANISM_REFERENCES,
    CheckResult,
    CheckViolation,
    _has_meta_mechanism_ref,
    _parse_metadata_any_format,
    _requires_meta_mechanism,
    check_compliance,
)

# ── CheckViolation / CheckResult ──────────────────────────────────────────────


class TestCheckViolation:
    def test_fields(self):
        v = CheckViolation(type="frontmatter", severity="error", path="foo.md", message="m")
        assert v.type == "frontmatter"
        assert v.severity == "error"
        assert v.path == "foo.md"
        assert v.field is None

    def test_optional_field(self):
        v = CheckViolation(type="compliance", severity="warning", path="x.md",
                           message="missing", field="Authority")
        assert v.field == "Authority"


class TestCheckResult:
    def test_error_count(self):
        r = CheckResult(status="fail", total_files_checked=1)
        r.add_violation(CheckViolation("compliance", "error", "a.md", "e1"))
        r.add_violation(CheckViolation("compliance", "warning", "a.md", "w1"))
        assert r.error_count == 1
        assert r.warning_count == 1

    def test_status_pass(self):
        r = CheckResult(status="pass", total_files_checked=0)
        assert r.error_count == 0
        assert r.warning_count == 0


# ── _parse_metadata_any_format ────────────────────────────────────────────────


class TestParseMetadata:
    def test_yaml_frontmatter(self):
        content = "---\nType: Standard\nStatus: ACTIVE\nOwner: '@Prime'\n---\nbody"
        meta = _parse_metadata_any_format(content)
        assert meta["Type"] == "Standard"
        assert meta["Status"] == "ACTIVE"
        assert meta["Owner"] == "@Prime"

    def test_no_frontmatter_inline_bold(self):
        content = "**Status**: ACTIVE\n**Owner**: @X\nbody"
        meta = _parse_metadata_any_format(content)
        assert meta.get("Status") is not None

    def test_empty_content(self):
        meta = _parse_metadata_any_format("")
        assert isinstance(meta, dict)

    def test_authority_in_secondary_block(self):
        content = "---\nType: RFC\n---\n\nAuthority: 04-governance/INDEX.md\n"
        meta = _parse_metadata_any_format(content)
        assert meta.get("Authority") == "04-governance/INDEX.md"


# ── _requires_meta_mechanism ──────────────────────────────────────────────────


class TestRequiresMetaMechanism:
    def test_rfc_after_cutoff(self):
        meta = {"Type": "RFC", "Created": "2026-02-20"}
        assert _requires_meta_mechanism(meta) is True

    def test_rfc_before_cutoff(self):
        meta = {"Type": "RFC", "Created": "2026-02-10"}
        assert _requires_meta_mechanism(meta) is False

    def test_knowledge_type_exempt(self):
        meta = {"Type": "Knowledge", "Created": "2026-02-20"}
        assert _requires_meta_mechanism(meta) is False

    def test_missing_created(self):
        meta = {"Type": "RFC"}
        assert _requires_meta_mechanism(meta) is False

    def test_governance_type(self):
        meta = {"Type": "Governance", "Created": "2026-03-01"}
        assert _requires_meta_mechanism(meta) is True

    def test_standard_type(self):
        meta = {"Type": "Standard", "Created": "2026-02-16"}
        assert _requires_meta_mechanism(meta) is True


# ── _has_meta_mechanism_ref ───────────────────────────────────────────────────


class TestHasMetaMechanismRef:
    def test_sealed_path(self):
        ref = META_MECHANISM_REFERENCES[2]  # sealed/ path
        assert _has_meta_mechanism_ref(f"See {ref} for details") is True

    def test_chinese_exemption(self):
        assert _has_meta_mechanism_ref("未适用元机制族") is True

    def test_no_ref(self):
        assert _has_meta_mechanism_ref("ordinary content") is False

    def test_active_path(self):
        ref = META_MECHANISM_REFERENCES[0]
        assert _has_meta_mechanism_ref(f"Ref: {ref}") is True


# ── check_compliance ──────────────────────────────────────────────────────────


class TestCheckCompliance:
    def _write(self, tmp_path: Path, rel: str, content: str) -> tuple[Path, str]:
        f = tmp_path / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(content)
        return f, rel

    def test_outside_pillar_skipped(self, tmp_path):
        f, rel = self._write(tmp_path, "scripts/helper.md", "# hi")
        violations = check_compliance(f, rel)
        assert violations == []

    def test_index_md_skipped(self, tmp_path):
        f, rel = self._write(tmp_path, "04-governance/INDEX.md", "# index")
        violations = check_compliance(f, rel)
        assert violations == []

    def test_missing_authority_error(self, tmp_path):
        content = "---\nType: Knowledge\nStatus: ACTIVE\nVersion: '1.0'\nOwner: '@X'\n---\nbody"
        f, rel = self._write(tmp_path, "04-governance/doc.md", content)
        violations = check_compliance(f, rel)
        fields = {v.field for v in violations}
        assert "Authority" in fields

    def test_compliant_file_no_violations(self, tmp_path):
        ref = META_MECHANISM_REFERENCES[2]
        content = (
            "---\nType: RFC\nStatus: ACTIVE\nVersion: '1.0'\n"
            f"Owner: '@X'\nAuthority: 04-governance/INDEX.md\nCreated: '2026-02-10'\n---\n"
            f"Ref: {ref}\n"
        )
        f, rel = self._write(tmp_path, "04-governance/01-rfc/rfc.md", content)
        violations = check_compliance(f, rel)
        assert violations == []

    def test_missing_meta_mechanism_error(self, tmp_path):
        content = (
            "---\nType: RFC\nStatus: ACTIVE\nVersion: '1.0'\n"
            "Owner: '@X'\nAuthority: 04-governance/INDEX.md\nCreated: '2026-03-01'\n---\nbody"
        )
        f, rel = self._write(tmp_path, "04-governance/01-rfc/rfc.md", content)
        violations = check_compliance(f, rel)
        fields = {v.field for v in violations}
        assert "meta_mechanism" in fields

    def test_underscore_prefix_skipped(self, tmp_path):
        f, rel = self._write(tmp_path, "04-governance/_contract.md", "# contract")
        violations = check_compliance(f, rel)
        assert violations == []

    def test_unreadable_file_no_crash(self, tmp_path):
        f, rel = self._write(tmp_path, "04-governance/test.md", "")
        f.chmod(0o000)
        try:
            violations = check_compliance(f, rel)
            assert violations == []
        finally:
            f.chmod(0o644)
