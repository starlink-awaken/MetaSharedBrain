"""
Bug Condition Exploration Test for P2 Review Tasks Closure

**Validates: Requirements 1.1, 1.2, 1.3, 1.4, 1.5, 1.6**

This test encodes the EXPECTED behavior and will FAIL on unfixed code.
The failure confirms the bug exists.

Bug Description:
- Three sections in global-todo.md have all tasks marked [x] with timestamps
- But section headers still show ⚠️ (review needed) instead of ✅ (completed)
- Corresponding plan files have unchecked Definition of Done boxes
- No verification report exists

CRITICAL: This test MUST FAIL on unfixed code - failure confirms the bug exists.
DO NOT attempt to fix the test or the code when it fails.
"""

import re
from pathlib import Path

import pytest


class TestP2ReviewTasksClosureBug:
    """
    Property 1: Fault Condition - Status Markers Inconsistency Detection

    Scoped PBT Approach: Test the three concrete failing sections:
    1. Sprint 0 Calibration (line ~79)
    2. V5 Post-MVP Hardening (line ~85)
    3. Agentic Workflow Phase 1 (line ~92)
    """

    WORKSPACE_ROOT = Path(__file__).parent.parent
    GLOBAL_TODO_PATH = WORKSPACE_ROOT / "06-context/02-projects/todos/global-todo.md"

    PLAN_FILES = {
        "sprint-0": WORKSPACE_ROOT / ".sisyphus/plans/sprint-0-calibration-execution.md",
        "v5-hardening": WORKSPACE_ROOT / ".sisyphus/plans/v5-post-mvp-hardening.md",
        "agentic-phase1": WORKSPACE_ROOT / ".sisyphus/plans/agentic-workflow-phase1.md",
    }

    VERIFICATION_REPORT = WORKSPACE_ROOT / ".sisyphus/evidence/p2-review-tasks-closure-verification-report.md"

    def _parse_section_tasks(self, content: str, section_header: str) -> tuple[str, list[str]]:
        """
        Parse a section and extract its header marker and task completion status.

        Returns:
            tuple: (header_marker, list_of_task_lines)
            header_marker: The emoji marker in the header (✅ or ⚠️)
            list_of_task_lines: List of task lines with their completion status
        """
        lines = content.split('\n')
        section_start = None

        # Find the section header
        for i, line in enumerate(lines):
            if section_header in line:
                section_start = i
                break

        if section_start is None:
            pytest.fail(f"Section '{section_header}' not found in file")

        # Extract header marker
        header_line = lines[section_start]
        header_marker = None
        if '✅' in header_line:
            header_marker = '✅'
        elif '⚠️' in header_line:
            header_marker = '⚠️'

        # Extract tasks until next section or end
        tasks = []
        for i in range(section_start + 1, len(lines)):
            line = lines[i]

            # Stop at next major section (starts with ##)
            if line.startswith('##') and i > section_start:
                break

            # Collect task lines (lines with [x] or [ ])
            if re.match(r'^\s*-\s*\[[ x]\]', line):
                tasks.append(line)

        return header_marker, tasks

    def _check_all_tasks_complete(self, tasks: list[str]) -> bool:
        """Check if all tasks in the list are marked complete [x]."""
        if not tasks:
            return False

        for task in tasks:
            # Check if task is marked complete
            if not re.search(r'\[x\]', task, re.IGNORECASE):
                return False

        return True

    def _parse_plan_dod_section(self, content: str) -> list[str]:
        """
        Parse the Definition of Done section from a plan file.

        Returns:
            list: List of DoD checkbox lines
        """
        lines = content.split('\n')
        dod_start = None

        # Find "Definition of Done" section
        for i, line in enumerate(lines):
            if 'Definition of Done' in line or 'Implementation Steps' in line or 'TODOs' in line:
                dod_start = i
                break

        if dod_start is None:
            return []

        # Extract checkboxes from DoD section
        checkboxes = []
        for i in range(dod_start + 1, len(lines)):
            line = lines[i]

            # Stop at next major section
            if line.startswith('#') and i > dod_start:
                break

            # Collect checkbox lines
            if re.match(r'^\s*-\s*\[[ x]\]', line):
                checkboxes.append(line)

        return checkboxes

    def test_sprint0_section_status_inconsistency(self):
        """
        Test Sprint 0 Calibration section for status marker inconsistency.

        Expected to FAIL: Section has all [x] tasks but header shows ⚠️ instead of ✅
        """
        content = self.GLOBAL_TODO_PATH.read_text()

        header_marker, tasks = self._parse_section_tasks(
            content,
            "Sprint 0 Calibration"
        )

        all_complete = self._check_all_tasks_complete(tasks)

        # BUG CONDITION: All tasks are [x] but header shows ⚠️
        assert all_complete, "All tasks should be marked complete [x]"
        assert header_marker == '✅', (
            f"EXPECTED FAILURE: Section has all tasks complete but header shows '{header_marker}' "
            f"instead of '✅'. This confirms the bug exists."
        )

    def test_v5_hardening_section_status_inconsistency(self):
        """
        Test V5 Post-MVP Hardening section for status marker inconsistency.

        Expected to FAIL: Section has all [x] tasks but header shows ⚠️ instead of ✅
        """
        content = self.GLOBAL_TODO_PATH.read_text()

        header_marker, tasks = self._parse_section_tasks(
            content,
            "V5 Post-MVP Hardening"
        )

        all_complete = self._check_all_tasks_complete(tasks)

        # BUG CONDITION: All tasks are [x] but header shows ⚠️
        assert all_complete, "All tasks should be marked complete [x]"
        assert header_marker == '✅', (
            f"EXPECTED FAILURE: Section has all tasks complete but header shows '{header_marker}' "
            f"instead of '✅'. This confirms the bug exists."
        )

    def test_agentic_workflow_section_status_inconsistency(self):
        """
        Test Agentic Workflow Phase 1 section for status marker inconsistency.

        Expected to FAIL: Section has all [x] tasks but header shows ⚠️ instead of ✅
        """
        content = self.GLOBAL_TODO_PATH.read_text()

        header_marker, tasks = self._parse_section_tasks(
            content,
            "Agentic Workflow Phase 1"
        )

        all_complete = self._check_all_tasks_complete(tasks)

        # BUG CONDITION: All tasks are [x] but header shows ⚠️
        assert all_complete, "All tasks should be marked complete [x]"
        assert header_marker == '✅', (
            f"EXPECTED FAILURE: Section has all tasks complete but header shows '{header_marker}' "
            f"instead of '✅'. This confirms the bug exists."
        )

    @pytest.mark.parametrize("plan_name,plan_path", [
        ("sprint-0", PLAN_FILES["sprint-0"]),
        ("v5-hardening", PLAN_FILES["v5-hardening"]),
        ("agentic-phase1", PLAN_FILES["agentic-phase1"]),
    ])
    def test_plan_dod_checkboxes_unchecked(self, plan_name, plan_path):
        """
        Test that plan files have unchecked Definition of Done boxes.

        Expected to FAIL: DoD sections should be checked [ ] -> [x] when work is complete
        """
        if not plan_path.exists():
            pytest.skip(f"Plan file {plan_path} does not exist")

        content = plan_path.read_text()
        dod_checkboxes = self._parse_plan_dod_section(content)

        if not dod_checkboxes:
            pytest.skip(f"No DoD checkboxes found in {plan_name}")

        # Check if any checkboxes are unchecked
        unchecked = [cb for cb in dod_checkboxes if '[ ]' in cb]

        # BUG CONDITION: DoD checkboxes should be checked when work is complete
        assert len(unchecked) == 0, (
            f"EXPECTED FAILURE: Found {len(unchecked)} unchecked DoD items in {plan_name}. "
            f"This confirms the bug exists. Unchecked items:\n" +
            "\n".join(unchecked[:3])  # Show first 3
        )

    def test_verification_report_missing(self):
        """
        Test that verification report does not exist.

        Expected to FAIL: Report should be generated when P2 tasks are reviewed and closed
        """
        # BUG CONDITION: Verification report should exist when review is complete
        assert self.VERIFICATION_REPORT.exists(), (
            f"EXPECTED FAILURE: Verification report missing at {self.VERIFICATION_REPORT}. "
            f"This confirms the bug exists - no verification report was generated."
        )


class TestP2ReviewTasksPreservation:
    """
    Property 2: Preservation - Incomplete Task Status Unchanged

    **Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5**

    These tests verify that sections NOT affected by the bug remain unchanged.
    This includes:
    - Incomplete tasks (P3 section with [ ] checkboxes)
    - Already completed sections with ✅ timestamps
    - All existing timestamps
    - Unrelated sections
    - Markdown formatting and metadata

    IMPORTANT: These tests should PASS on unfixed code - they capture baseline
    behavior that must be preserved when implementing the fix.
    """

    WORKSPACE_ROOT = Path(__file__).parent.parent
    GLOBAL_TODO_PATH = WORKSPACE_ROOT / "06-context/02-projects/todos/global-todo.md"

    PLAN_FILES = {
        "sprint-0": WORKSPACE_ROOT / ".sisyphus/plans/sprint-0-calibration-execution.md",
        "v5-hardening": WORKSPACE_ROOT / ".sisyphus/plans/v5-post-mvp-hardening.md",
        "agentic-phase1": WORKSPACE_ROOT / ".sisyphus/plans/agentic-workflow-phase1.md",
    }

    def _parse_section_with_context(self, content: str, section_header: str) -> dict:
        """
        Parse a section and extract full context including header, tasks, and formatting.

        Returns:
            dict with keys: header_line, header_marker, tasks, raw_content
        """
        lines = content.split('\n')
        section_start = None

        # Find the section header
        for i, line in enumerate(lines):
            if section_header in line:
                section_start = i
                break

        if section_start is None:
            return None

        header_line = lines[section_start]

        # Extract header marker
        header_marker = None
        if '✅' in header_line:
            header_marker = '✅'
        elif '⚠️' in header_line:
            header_marker = '⚠️'
        elif '⏳' in header_line:
            header_marker = '⏳'

        # Extract tasks and raw content until next section
        tasks = []
        raw_lines = [header_line]

        for i in range(section_start + 1, len(lines)):
            line = lines[i]

            # Stop at next major section (starts with ##)
            if line.startswith('##') and i > section_start:
                break

            raw_lines.append(line)

            # Collect task lines
            if re.match(r'^\s*-\s*\[[ x]\]', line):
                tasks.append(line)

        return {
            'header_line': header_line,
            'header_marker': header_marker,
            'tasks': tasks,
            'raw_content': '\n'.join(raw_lines)
        }

    def _extract_timestamps(self, content: str) -> list[str]:
        """Extract all timestamp patterns (✅ YYYY-MM-DD) from content."""
        pattern = r'✅\s+\d{4}-\d{2}-\d{2}'
        return re.findall(pattern, content)

    def _has_incomplete_tasks(self, tasks: list[str]) -> bool:
        """Check if any tasks in the list are incomplete [ ]."""
        for task in tasks:
            if '[ ]' in task:
                return True
        return False

    def test_incomplete_p3_section_preserved(self):
        """
        Test that P3 section with incomplete tasks remains unchanged.

        The P3 section has [ ] checkboxes and should NOT be affected by the fix.
        This test should PASS on unfixed code.
        """
        content = self.GLOBAL_TODO_PATH.read_text()

        # Parse P3 section
        p3_section = self._parse_section_with_context(content, "P3: Research & Future")

        if p3_section is None:
            pytest.skip("P3 section not found")

        # Verify P3 has incomplete tasks
        has_incomplete = self._has_incomplete_tasks(p3_section['tasks'])

        # This should pass - P3 section should have incomplete tasks
        assert has_incomplete, (
            "P3 section should have incomplete tasks [ ] that remain unchanged"
        )

        # Verify P3 section does NOT have ✅ marker (it's incomplete work)
        # Note: P3 might not have any status marker, which is also valid
        if p3_section['header_marker']:
            assert p3_section['header_marker'] != '✅', (
                "P3 section with incomplete tasks should not have ✅ marker"
            )

    def test_completed_llm_integration_section_preserved(self):
        """
        Test that already-completed LLM Integration section remains unchanged.

        This section already has ✅ COMPLETED 2026-02-27 and should be unaffected.
        This test should PASS on unfixed code.
        """
        content = self.GLOBAL_TODO_PATH.read_text()

        # Parse LLM Integration section
        llm_section = self._parse_section_with_context(content, "LLM Integration")

        if llm_section is None:
            pytest.skip("LLM Integration section not found")

        # Verify section has ✅ marker
        assert llm_section['header_marker'] == '✅', (
            "LLM Integration section should already have ✅ marker"
        )

        # Verify section has COMPLETED timestamp
        assert 'COMPLETED 2026-02-27' in llm_section['header_line'], (
            "LLM Integration section should have COMPLETED timestamp"
        )

        # Verify all tasks are complete
        for task in llm_section['tasks']:
            assert '[x]' in task.lower(), (
                f"All tasks in completed section should be [x]: {task}"
            )

    def test_all_timestamps_preserved(self):
        """
        Test that all existing timestamps remain unchanged.

        The fix should not modify any existing ✅ 2026-02-27 timestamps.
        This test should PASS on unfixed code.
        """
        content = self.GLOBAL_TODO_PATH.read_text()

        # Extract all timestamps
        timestamps = self._extract_timestamps(content)

        # Verify we found timestamps
        assert len(timestamps) > 0, "Should find existing timestamps in file"

        # All timestamps should be in the expected format
        for ts in timestamps:
            assert re.match(r'✅\s+\d{4}-\d{2}-\d{2}', ts), (
                f"Timestamp should match format '✅ YYYY-MM-DD': {ts}"
            )

        # Store count for verification (this is the baseline)
        # After fix, we should have the same or more timestamps, but existing ones unchanged
        assert len(timestamps) >= 20, (
            f"Expected at least 20 timestamps in file, found {len(timestamps)}"
        )

    def test_phase_sections_with_checkmarks_preserved(self):
        """
        Test that Phase sections with ✅ markers remain unchanged.

        Multiple Phase sections (Phase 0, Phase 1, etc.) already have ✅ markers
        and should be completely unaffected by the fix.
        This test should PASS on unfixed code.
        """
        content = self.GLOBAL_TODO_PATH.read_text()

        # Check Phase 0
        phase0 = self._parse_section_with_context(content, "Phase 0: Security Baseline")
        if phase0:
            assert phase0['header_marker'] == '✅', "Phase 0 should have ✅ marker"
            assert '2026-02-27' in phase0['header_line'], "Phase 0 should have timestamp"

        # Check Phase 1
        phase1 = self._parse_section_with_context(content, "Phase 1: Activate Core Intelligence")
        if phase1:
            assert phase1['header_marker'] == '✅', "Phase 1 should have ✅ marker"

        # Check Phase 2.5
        phase25 = self._parse_section_with_context(content, "Phase 2.5: Infrastructure Hardening")
        if phase25:
            assert phase25['header_marker'] == '✅', "Phase 2.5 should have ✅ marker"
            assert 'COMPLETED 2026-02-27' in phase25['header_line'], "Phase 2.5 should have COMPLETED"

    def test_metadata_frontmatter_preserved(self):
        """
        Test that YAML frontmatter metadata remains unchanged.

        The file has YAML frontmatter with Type, Status, Version, etc.
        This should be completely unaffected by the fix.
        This test should PASS on unfixed code.
        """
        content = self.GLOBAL_TODO_PATH.read_text()

        # Check for YAML frontmatter
        assert content.startswith('---'), "File should start with YAML frontmatter"

        # Extract frontmatter
        lines = content.split('\n')
        frontmatter_end = None
        for i in range(1, len(lines)):
            if lines[i] == '---':
                frontmatter_end = i
                break

        assert frontmatter_end is not None, "Should find end of YAML frontmatter"

        frontmatter = '\n'.join(lines[1:frontmatter_end])

        # Verify key metadata fields exist
        assert 'Type: Task' in frontmatter, "Frontmatter should have Type: Task"
        assert 'Status: ACTIVE' in frontmatter, "Frontmatter should have Status: ACTIVE"
        assert 'Version:' in frontmatter, "Frontmatter should have Version"
        assert 'Owner:' in frontmatter, "Frontmatter should have Owner"

    def test_plan_file_metadata_preserved(self):
        """
        Test that plan files' metadata and formatting remain unchanged.

        Plan files have YAML frontmatter and structured sections that should
        be preserved when updating checkboxes.
        This test should PASS on unfixed code.
        """
        for plan_name, plan_path in self.PLAN_FILES.items():
            if not plan_path.exists():
                continue

            content = plan_path.read_text()

            # Check for YAML frontmatter
            if content.startswith('---'):
                lines = content.split('\n')
                frontmatter_end = None
                for i in range(1, len(lines)):
                    if lines[i] == '---':
                        frontmatter_end = i
                        break

                assert frontmatter_end is not None, (
                    f"{plan_name}: Should find end of YAML frontmatter"
                )

    def test_unrelated_p2_sections_preserved(self):
        """
        Test that P2 sections not related to the three buggy tasks remain unchanged.

        There are other P2 tasks (Visual Coherence UI, Persistent GEP Fingerprinting, etc.)
        that should be completely unaffected.
        This test should PASS on unfixed code.
        """
        content = self.GLOBAL_TODO_PATH.read_text()

        # Check Visual Coherence UI
        visual_section = self._parse_section_with_context(content, "Visual Coherence UI")
        if visual_section:
            # This section should have ✅ marker and timestamp
            assert visual_section['header_marker'] == '✅', (
                "Visual Coherence UI should have ✅ marker"
            )
            assert '2026-02-27' in visual_section['raw_content'], (
                "Visual Coherence UI should have timestamp"
            )

        # Check Persistent GEP Fingerprinting
        gep_section = self._parse_section_with_context(content, "Persistent GEP Fingerprinting")
        if gep_section:
            assert gep_section['header_marker'] == '✅', (
                "Persistent GEP Fingerprinting should have ✅ marker"
            )

    def test_reference_links_preserved(self):
        """
        Test that reference links to plan files remain unchanged.

        Each of the three buggy sections has a **Reference**: line pointing to
        the plan file. These should remain unchanged.
        This test should PASS on unfixed code.
        """
        content = self.GLOBAL_TODO_PATH.read_text()

        # Check for reference links
        assert '`.sisyphus/plans/sprint-0-calibration-execution.md`' in content, (
            "Should have reference to sprint-0 plan"
        )
        assert '`.sisyphus/plans/v5-post-mvp-hardening.md`' in content, (
            "Should have reference to v5-hardening plan"
        )
        assert '`.sisyphus/plans/agentic-workflow-phase1.md`' in content, (
            "Should have reference to agentic-workflow plan"
        )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
