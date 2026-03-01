---
Type: Technical Specification
Status: WIP
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: 2026-02-17
Updated: '2026-02-17'
Layer: L3
---

## 0. 形式化摘要 ≝

```
Rfc 013 blocking spec path self heal ≝ { ... }
```



# Path Self-Healing Specification (path_self_heal.py)

## 1. Overview

The `path_self_heal.py` script is a **critical implementation component** for RFC-013 Phase 3. It is responsible for updating all file path references across the SharedBrain codebase after directory restructuring (07-10 layers).

**Current State**: Script does not exist ❌  
Requirement: Must be authored, tested, and integrated before Phase 3 execution  
Owner: @CTO-Antigravity  
Timeline: 1-2 weeks

---

## 2. Problem Statement

### 2.1 Context

RFC-013 proposes reorganizing layers 07-10:
- 07-memory: 6 subdirs reorganized
- 08-infrastructure: 4 subdirs decoupled
- 09-output: 4 subdirs converged
- 10-support: 3 subdirs classified

This reorganization will **invalidate ~901 path references** across the codebase (in 04-governance, 05-actors, 06-context).

### 2.2 Challenge

After physical directory reorganization, we must update all references from old paths to new paths:

```
Old Path                           New Path
──────────────────────────────────────────────────────────
04-governance/templates → 08-infrastructure/03-core/templates
10-support/03-templates → 08-infrastructure/04-assets/...
07-memory/06-learnings → 07-memory/06-learnings
...and 900+ more
```

**Why This Is Hard:**
1. References appear in `.py`, `.md`, `.json`, `.yaml`, `.sh` files
2. Patterns vary: relative paths, absolute paths, imports, URLs, comments
3. Some files have multiple references; some patterns are ambiguous
4. Git history must be preserved
5. Symlinks and special files must not be corrupted
6. Dry-run validation is critical (no mistakes allowed)

---

## 3. Requirements

### 3.1 Functional Requirements

| # | Requirement | Acceptance Criteria | Priority |
|---|---|---|---|
| **F1** | **Dry-run mode** | Script runs without mutations; outputs detailed diff | REQUIRED |
| **F2** | **Ambiguity resolution** | When pattern matches multiple targets, resolves deterministically (not fails) | REQUIRED |
| **F3** | **Multi-pass validation** | Two-pass: exists checks → consistency checks | REQUIRED |
| **F4** | **Symlink handling** | Detects symlinks; skips them or preserves them (doesn't break) | REQUIRED |
| **F5** | **Import statement preservation** | Python/JS imports updated correctly (not corrupted) | REQUIRED |
| **F6** | **Git history preservation** | git log, git blame still work post-execution | REQUIRED |
| **F7** | **Rollback capability** | Script generates undo commands or integrates with git | REQUIRED |
| **F8** | **Audit logging** | All mutations logged with before/after snapshots | REQUIRED |
| **F9** | **Error reporting** | Non-blocking errors reported; script continues | REQUIRED |
| **F10** | **Cross-reference validation** | Post-migration, verifies no dangling links | REQUIRED |

### 3.2 Non-Functional Requirements

| # | Requirement | Target | Notes |
|---|---|---|---|
| **N1** | Test coverage | ≥95% | All code paths tested |
| **N2** | Performance | <10 sec for 1000 files | Single-pass throughput |
| **N3** | Reliability | 0 data loss on rollback | Critical safety net |
| **N4** | Auditability | 100% of mutations logged | Governance compliance |
| **N5** | Portability | Works on macOS + Linux | No Windows requirement |

---

## 4. Architecture

### 4.1 High-Level Flow

```
┌─────────────────────────────────────────────────────────────┐
│  path_self_heal.py                                          │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  1. LOAD CONFIGURATION                                      │
│     ├─ Load migration mapping (old → new paths)            │
│     ├─ Load file type rules (.py, .md, .yaml, etc.)       │
│     └─ Load exclusion patterns (.git, .venv, etc.)        │
│                                                              │
│  2. DRY-RUN PHASE (no mutations)                           │
│     ├─ Scan all files matching type rules                 │
│     ├─ For each file: find matching patterns               │
│     ├─ Generate replacement candidates                     │
│     ├─ Resolve ambiguities (if multiple targets)           │
│     ├─ Generate before/after diffs                         │
│     └─ OUTPUT: diff report (user reviews)                  │
│                                                              │
│  3. APPROVAL GATE (user confirms)                          │
│     └─ "Review diffs. Proceed? (yes/no)"                  │
│                                                              │
│  4. MUTATION PHASE (if approved)                           │
│     ├─ Create git commit with migration mapping           │
│     ├─ For each file: apply approved mutations             │
│     ├─ Update imports intelligently                        │
│     └─ Log all changes to audit trail                     │
│                                                              │
│  5. VALIDATION PHASE (post-mutation)                       │
│     ├─ Pass 1: Verify all paths exist (physical layer)    │
│     ├─ Pass 2: Verify consistency (cross-references)       │
│     └─ OUTPUT: validation report                           │
│                                                              │
│  6. ROLLBACK CAPABILITY                                    │
│     ├─ Option A: git revert last commit                    │
│     ├─ Option B: Generate rollback script (.undo)          │
│     └─ Verify rollback works                              │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### 4.2 Component Breakdown

```python
# path_self_heal.py structure

class PathSelfHeal:
    """Main orchestrator"""
    
    class ConfigLoader:
        """Load migration mappings + rules"""
        - load_migration_map(yaml_file)
        - load_file_rules(yaml_file)
        - load_exclusions(yaml_file)
    
    class PatternMatcher:
        """Identify all matching patterns in files"""
        - find_patterns(file_content, rules)
        - resolve_ambiguity(pattern, candidates)
        - generate_candidates(pattern, migration_map)
    
    class DryRunEngine:
        """Generate diffs without mutations"""
        - dry_run_file(file_path, patterns, candidates)
        - generate_diff_report()
        - output_diffs_for_review()
    
    class MutationEngine:
        """Apply approved mutations"""
        - mutate_file(file_path, mutations)
        - update_imports(file_path, old_import, new_import)
        - preserve_symlinks(file_path)
        - log_mutations(audit_trail)
    
    class ValidationEngine:
        """Verify post-mutation integrity"""
        - pass1_physical_validation()  # Do paths exist?
        - pass2_consistency_validation()  # No dangling refs?
        - cross_reference_check()  # Are imports resolvable?
        - generate_validation_report()
    
    class RollbackManager:
        """Enable undo if needed"""
        - generate_rollback_script()
        - git_revert_option()
        - verify_rollback_works()
```

---

## 5. Detailed Specifications

### 5.1 Configuration Format

File: `10-support/01-scripts/path_self_heal_config.yaml`

```yaml
# Migration mapping: old path → new path
migration_map:
  patterns:
    - old: "10-support/03-templates"
      new: "08-infrastructure/04-assets"
      applies_to: ["*.md", "*.yaml", "*.json"]
      description: "Templates relocated to assets"
    
    - old: "07-memory/06-learnings"
      new: "07-memory/06-learnings"
      applies_to: ["*.md", "*.py"]
      description: "Learnings renumbered"
    
    - old: "04-state"
      new: "07-memory/02-state"
      applies_to: ["*.py", "*.json"]
      description: "State merged into memory layer"

# File type rules: how to recognize patterns
file_rules:
  "*.py":
    patterns:
      - type: "import_from"
        regex: 'from\s+[\w.]*(?P<path>10[-_]support[-_]03[-_]templates)\s+import'
        replacement_template: "from {new_path} import"
      
      - type: "import_module"
        regex: 'import\s+(?P<path>[\w.]*(07[-_]memory[-_]03[-_]learnings)[\w.]*)'
        replacement_template: "import {new_path_as_module}"
      
      - type: "path_string"
        regex: '["'\''](?P<path>10[-_]support/03[-_]templates[^"'\'']*)["'\'']'
        replacement_template: '"{new_path}"'
  
  "*.md":
    patterns:
      - type: "path_in_text"
        regex: '\[\s*(?P<path>07-memory/06-learnings/[^\]]+)\s*\]'
        replacement_template: "[{new_path}]"
      
      - type: "markdown_link"
        regex: '\]\((?P<path>10-support/03-templates[^)]*)\)'
        replacement_template: "]({new_path})"
  
  "*.yaml":
    patterns:
      - type: "yaml_value"
        regex: ':\s*(?P<path>07-memory/[^/]+/[^\s,}]+)'
        replacement_template: ": {new_path}"
  
  "*.sh":
    patterns:
      - type: "shell_path"
        regex: '["'\''](?P<path>10-support/01-scripts[^"'\'']*)["'\'']'
        replacement_template: '"{new_path}"'

# Files/directories to exclude
exclusions:
  - ".git/**"
  - ".venv/**"
  - "node_modules/**"
  - "__pycache__/**"
  - "*.log"
  - ".DS_Store"
  - "**/.layermap.yaml"  # Don't auto-update layer maps

# Ambiguity resolution strategy
ambiguity_resolution:
  strategy: "ask_user"  # Options: ask_user, prefer_closest, prefer_first, fail
  log_ambiguities: true
```

### 5.2 Dry-Run Output Format

```yaml
dry_run_report:
  timestamp: "2026-02-17T12:00:00Z"
  mode: "DRY_RUN (no mutations)"
  files_analyzed: 1247
  
  mutations:
    - file_path: "04-governance/standards.md"
      line_number: 45
      old_text: "See 10-support/03-templates/protocol-template.md"
      new_text: "See 08-infrastructure/04-assets/protocol-template.md"
      pattern_type: "markdown_link"
      confidence: 0.95
      reason: "Template path matches migration mapping"
    
    - file_path: "05-actors/02-executives/cto.md"
      line_number: 120
      old_text: "from 07.memory.03.learnings import session_log"
      new_text: "from 07.memory.04.learnings import session_log"
      pattern_type: "import_from"
      confidence: 0.98
      reason: "Python import pattern matched; numbering changed"
    
    - file_path: "06-context/30-areas/rfc/active/project-x.md"
      line_number: 200
      old_text: 'references_path: "04-state/dashboard.yaml"'
      new_text: 'references_path: "07-memory/02-state/dashboard.yaml"'
      pattern_type: "yaml_value"
      confidence: 0.85
      reason: "YAML path update; confidence slightly lower (similar patterns exist)"
  
  ambiguities:
    - file_path: "10-support/01-scripts/init.py"
      line_number: 67
      text: "config_path = get_config('templates')"
      candidates: 
        - "10-support/03-templates"
        - "08-infrastructure/04-assets"
      recommendation: "AMBIGUOUS — ask user"
  
  errors:
    - file_path: "99-backup/archive-2025.tar.gz"
      error: "Binary file; skipping"
  
  summary:
    total_mutations: 1247
    high_confidence: 1180  # ≥0.95
    medium_confidence: 60   # 0.80-0.95
    low_confidence: 5       # <0.80
    ambiguous: 2
    errors: 1
  
  recommendation: "Review 7 items (2 ambiguous, 5 low-confidence). Proceed if satisfied."
```

### 5.3 Validation Report (Post-Mutation)

```yaml
validation_report:
  timestamp: "2026-02-17T12:05:00Z"
  phase: 1  # existence check
  
  phase_1_results:
    total_paths_checked: 1247
    paths_valid: 1245
    paths_invalid: 2
    
    invalid_paths:
      - file: "04-governance/protocols.md"
        line: 120
        new_path: "08-infrastructure/04-assets/template.md"
        reason: "File does not exist at new location"
        action: "ALERT: Manual review required"
      
      - file: "06-context/projects/plan.md"
        line: 350
        new_path: "07-memory/06-learnings/session-log.md"
        reason: "File not found (may have been archived)"
        action: "ALERT: Check if file should be restored"
  
  phase_2_results:
    total_cross_references: 450
    valid_references: 448
    dangling_references: 2
    
    dangling_references:
      - file: "05-actors/workers/worker-x.md"
        old_ref: "links to 07-memory/06-learnings/worker-journal.md"
        new_ref: "links to 07-memory/06-learnings/worker-journal.md"
        target_status: "NOT FOUND at new location"
        action: "ALERT: File may need manual migration"
  
  overall_status: "PASSED WITH WARNINGS"
  recommendation: "Investigate 2 invalid paths before finalizing"
```

### 5.4 Rollback Mechanism

**Option A: Git-based Rollback**

```bash
# Automatic rollback (undo last mutation commit)
git revert HEAD

# Verify rollback
git log --oneline | head -5
```

**Option B: Script-generated Rollback**

```bash
# Auto-generated rollback script
chmod +x path_self_heal_rollback_20260217_120500.sh
./path_self_heal_rollback_20260217_120500.sh

# Script content:
#!/bin/bash
# Generated rollback script for migration on 2026-02-17 12:05
# Reverses all mutations from path_self_heal.py execution

sed -i 's|08-infrastructure/04-assets|10-support/03-templates|g' 04-governance/standards.md
sed -i 's|from 07.memory.04.learnings|from 07.memory.03.learnings|g' 05-actors/02-executives/cto.md
# ... 1245 more lines ...
```

---

## 6. Implementation Strategy

### 6.1 Phase 1: Core Implementation (1 week)

- [ ] Design pattern matcher engine (regex compilation + testing)
- [ ] Implement dry-run engine (generate diffs)
- [ ] Implement mutation engine (apply changes safely)
- [ ] Add git integration (create commits, enable reverts)
- [ ] Unit tests: ≥95% coverage

### 6.2 Phase 2: Testing & Validation (3-5 days)

- [ ] Integration tests on representative files (200+ samples)
- [ ] Test ambiguity resolution logic
- [ ] Test symlink preservation
- [ ] Test git history preservation (verify blame/log work)
- [ ] Performance testing (target: <10 sec for 1000 files)
- [ ] Generate rollback + verify it works

### 6.3 Phase 3: Pre-RFC-013 Dry-Run (2-3 days)

- [ ] Run script in dry-run mode on entire 04-06 codebase
- [ ] Review diffs with @CTO-Antigravity + @GM-Patrol
- [ ] Fix any pattern bugs
- [ ] Finalize config and rules

### 6.4 Phase 4: RFC-013 Phase 3 Execution

- [ ] Run script (with user approval)
- [ ] Validate Phase 1 + Phase 2
- [ ] Execute git commit + push
- [ ] Verify system still works (startup tests, etc.)

---

## 7. Error Handling & Edge Cases

### 7.1 Edge Cases

| Case | Handling |
|---|---|
| **Symlinks** | Detect with `os.path.islink()`; preserve or skip (configurable) |
| **Binary files** | Detect magic bytes; skip with warning |
| **Very large files** (>100MB) | Read in chunks; don't load into memory |
| **Circular references** (A→B, B→A) | Detect in Phase 2; log as info |
| **Pattern collisions** (same text matches multiple rules) | Apply first matching rule; log collision |
| **Encoding issues** (UTF-8, latin-1, binary) | Try UTF-8; fallback to binary mode; skip if undecodable |
| **Special characters in paths** | Properly escape in regex (e.g., `[`, `$`, `.`) |
| **Comment ambiguity** (path in comment) | Include in replacement (comments may be documentation) |

### 7.2 Error Recovery

```python
try:
    mutate_file(file_path, mutations)
except IOError as e:
    log_error(f"Cannot read {file_path}: {e}")
    record_in_error_log()
    continue  # Don't fail entire script
except UnicodeDecodeError as e:
    log_error(f"Encoding error in {file_path}, falling back to binary mode")
    try_binary_mutation()
```

---

## 8. Testing Plan

### 8.1 Unit Tests

```python
test_pattern_matching.py
  - test_simple_path_replacement()
  - test_python_import_replacement()
  - test_yaml_value_replacement()
  - test_markdown_link_replacement()
  - test_symlink_detection()
  - test_ambiguity_resolution()

test_dry_run.py
  - test_dry_run_generates_correct_diffs()
  - test_dry_run_produces_no_mutations()
  - test_dry_run_output_format()

test_mutation.py
  - test_mutation_applies_changes()
  - test_mutation_creates_git_commit()
  - test_mutation_preserves_symlinks()

test_validation.py
  - test_phase1_path_existence_check()
  - test_phase2_cross_reference_validation()
  - test_validation_detects_invalid_paths()

test_rollback.py
  - test_rollback_script_reverts_changes()
  - test_git_revert_works()
```

### 8.2 Integration Tests

- Run on 200+ representative files
- Verify mutation + validation succeeds
- Verify rollback restores original state
- Verify git history is preserved

---

## 9. Success Criteria

| Criterion | Target | Verification |
|---|---|---|
| **Accuracy** | ≥99% of replacements correct | Manual review of 50 random samples |
| **Safety** | 0 data loss on rollback | Test rollback 5 times |
| **Performance** | <10 sec for 1000 files | Benchmark on representative dataset |
| **Auditability** | 100% of mutations logged | Audit log contains all changes |
| **Coverage** | All 901 references handled | Final report lists all mutations |
| **Reliability** | 0 unhandled exceptions | Script completes or fails gracefully |

---

## 10. Deliverables

### 10.1 Code Deliverables

- [ ] `path_self_heal.py` (main script, ≥1500 lines)
- [ ] `path_self_heal_config.yaml` (migration rules)
- [ ] `test_path_self_heal.py` (tests, ≥95% coverage)
- [ ] `README.md` (usage guide)

### 10.2 Documentation

- [ ] User guide: "How to run path_self_heal.py"
- [ ] Troubleshooting guide: "What if something goes wrong?"
- [ ] Architecture doc: "How path_self_heal.py works internally"

### 10.3 Testing Reports

- [ ] Unit test results (pass rate)
- [ ] Integration test results
- [ ] Dry-run report on full codebase
- [ ] Performance benchmark results

---

## 11. Sign-Off

This specification must be approved by:
- [ ] @CTO-Antigravity (technical ownership)
- [ ] @GM-Patrol (governance compliance)
- [ ] @CEO-Prometheus (strategic alignment)

**Approval Date**: TBD (after hard blockers resolution)

---

**Document Version**: 1.0  
Created: 2026-02-17  
Status: DRAFT
Version: "1.0" (awaiting implementation)