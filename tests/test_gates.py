"""Deterministic contract tests for the validator gates.

These are not agent-quality evals. They prove the repository rejects artifacts that
violate the contract, regardless of who wrote them.
"""

from __future__ import annotations

import datetime as dt
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "scripts" / "validate_vault.py"
TODAY = dt.date.today().isoformat()


def make_vault() -> Path:
    root = Path(tempfile.mkdtemp(prefix="pm-gate-test-"))
    write(root, "99-Playbook/Rules.md", "# Rules\n")
    write(root, "05-Decisions/approvers.yaml", 'approvers:\n  - "Head of Product"\n')
    write(root, "03-Opportunities/OPP-001-Parent.md", f"""---
type: opportunity
project: pm-harness
id: OPP-001
status: discovery
updated: {TODAY}
---
# Opportunity
""")
    write(root, "05-Decisions/DEC-001-Parent.md", f"""---
type: decision
project: pm-harness
id: DEC-001
status: proposed
updated: {TODAY}
---
# Decision
""")
    write(root, "07-Delivery/Experiments/EXP-001-Parent.md", f"""---
type: experiment
project: pm-harness
id: EXP-001
status: completed
updated: {TODAY}
---
# Experiment
""")
    return root


def write(root: Path, relative: str, content: str) -> Path:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(content), encoding="utf-8")
    return path


def run(root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(VALIDATOR), str(root)],
        text=True,
        capture_output=True,
    )


def prd_body(evidence_row: str = "| interview | INT-001 | 2026-11-20 | 5 of 8 described the problem | medium |") -> str:
    return f"""---
type: prd
project: pm-harness
id: PRD-001
status: draft
updated: {TODAY}
opportunity: OPP-001
decision: DEC-001
experiment: EXP-001
baseline_metric: 40%
evidence:
  - source_type: interview
    pointer: INT-001
    date: 2026-11-20
    strength: medium
---
# PRD
## Challenge
Go.
## Evidence
| Type | Source | Date | Says what | Strength |
|---|---|---|---|---|
{evidence_row}
"""


class GateTests(unittest.TestCase):
    def test_thin_prd_is_rejected(self) -> None:
        root = make_vault()
        write(root, "07-Delivery/PRDs/PRD-001-Thin.md", f"""---
type: prd
project: pm-harness
id: PRD-001
status: draft
updated: {TODAY}
---
# PRD
""")
        result = run(root)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("PRD gate", result.stdout)

    def test_dead_links_are_rejected(self) -> None:
        root = make_vault()
        body = prd_body().replace("opportunity: OPP-001", "opportunity: OPP-999")
        write(root, "07-Delivery/PRDs/PRD-001-Dead-Link.md", body)
        result = run(root)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("opportunity does not resolve", result.stdout)

    def test_self_declared_completed_experiment_is_rejected(self) -> None:
        root = make_vault()
        write(root, "07-Delivery/Experiments/EXP-001-Parent.md", f"""---
type: experiment
project: pm-harness
id: EXP-001
status: planned
updated: {TODAY}
---
# Experiment
""")
        body = prd_body().replace(
            f"updated: {TODAY}",
            f"updated: {TODAY}\nexperiment_status: completed",
        )
        write(root, "07-Delivery/PRDs/PRD-001-Self-Declared.md", body)
        result = run(root)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("linked experiment is not completed", result.stdout)

    def test_complete_prd_passes_gate(self) -> None:
        root = make_vault()
        write(root, "07-Delivery/PRDs/PRD-001-Complete.md", prd_body())
        result = run(root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_header_only_evidence_table_is_rejected(self) -> None:
        root = make_vault()
        body = prd_body(evidence_row="")
        write(root, "07-Delivery/PRDs/PRD-001-Empty-Evidence.md", body)
        result = run(root)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no Evidence table rows", result.stdout)

    def test_missing_evidence_key_is_rejected(self) -> None:
        root = make_vault()
        body = prd_body().replace("""evidence:
  - source_type: interview
    pointer: INT-001
    date: 2026-11-20
    strength: medium
""", "")
        write(root, "07-Delivery/PRDs/PRD-001-No-Evidence-Key.md", body)
        result = run(root)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("missing evidence key", result.stdout)

    def test_agent_inferred_evidence_does_not_open_the_gate(self) -> None:
        root = make_vault()
        body = prd_body().replace(
            """evidence:
  - source_type: interview
    pointer: INT-001
    date: 2026-11-20
    strength: medium""",
            """evidence:
  - source_type: agent-inferred
    pointer: model-summary
    date: 2026-11-20
    strength: weak""",
        )
        write(root, "07-Delivery/PRDs/PRD-001-Inferred.md", body)
        result = run(root)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("agent-inferred only", result.stdout)

    def test_live_example_flag_is_rejected(self) -> None:
        root = make_vault()
        body = prd_body().replace("status: draft", "status: draft\nexample: true")
        write(root, "07-Delivery/PRDs/PRD-001-Example.md", body)
        result = run(root)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("example: true is not allowed in a live folder", result.stdout)

    def test_accepted_decision_needs_allowlisted_approver(self) -> None:
        root = make_vault()
        write(root, "05-Decisions/DEC-002-Bad-Approver.md", f"""---
type: decision
project: pm-harness
id: DEC-002
status: accepted
updated: {TODAY}
approved_by: "claude"
approved_at: {TODAY}
---
# Decision
""")
        result = run(root)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("approved_by is not in", result.stdout)

    def test_accepted_decision_needs_approval_log_row(self) -> None:
        root = make_vault()
        write(root, "05-Decisions/DEC-002-No-Log.md", f"""---
type: decision
project: pm-harness
id: DEC-002
status: accepted
updated: {TODAY}
approved_by: "Head of Product"
approved_at: {TODAY}
---
# Decision
""")
        result = run(root)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no matching row", result.stdout)

    def test_accepted_decision_with_approval_and_log_passes(self) -> None:
        root = make_vault()
        write(root, "05-Decisions/DEC-002-Approved.md", f"""---
type: decision
project: pm-harness
id: DEC-002
status: accepted
updated: {TODAY}
approved_by: "Head of Product"
approved_at: {TODAY}
---
# Decision
""")
        write(root, "05-Decisions/_Approvals.md", f"""# Approvals
| Date | Decision | Approved by | Decision status | Commit |
|---|---|---|---|---|
| {TODAY} | DEC-002 | Head of Product | accepted | abc123 |
""")
        result = run(root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_draft_compliance_blocks_phi_note(self) -> None:
        root = make_vault()
        write(root, "11-Compliance/COMP-001-Scope.md", f"""---
type: compliance-scope
project: pm-harness
id: COMP-001
status: draft
updated: {TODAY}
owner: Unassigned
data_classification: unsure
jurisdiction: unsure
---
# Scope
""")
        write(root, "02-Problems/PROB-001-PHI.md", f"""---
type: problem
project: pm-harness
id: PROB-001
status: discovery
updated: {TODAY}
phi: true
---
# Problem
""")
        result = run(root)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("PHI-tagged note", result.stdout)

    def test_template_draft_scope_does_not_block_a_phi_note(self) -> None:
        root = make_vault()
        write(root, "99-Playbook/Templates/Compliance/COMP-001-Scope.md", f"""---
type: compliance-scope
project: pm-harness
id: COMP-001
status: draft
updated: {TODAY}
owner: Unassigned
data_classification: unsure
jurisdiction: unsure
---
# Scope template
""")
        write(root, "02-Problems/PROB-001-PHI.md", f"""---
type: problem
project: pm-harness
id: PROB-001
status: discovery
updated: {TODAY}
phi: true
---
# Problem
""")
        result = run(root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_untagged_mrn_is_rejected(self) -> None:
        root = make_vault()
        write(root, "02-Problems/PROB-001-MRN.md", f"""---
type: problem
project: pm-harness
id: PROB-001
status: discovery
updated: {TODAY}
---
# Problem
MRN: 123456
""")
        result = run(root)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("PHI-shaped identifier", result.stdout)

    def test_dob_and_phone_warn_but_do_not_fail(self) -> None:
        root = make_vault()
        write(root, "02-Problems/PROB-001-Date.md", f"""---
type: problem
project: pm-harness
id: PROB-001
status: discovery
updated: {TODAY}
---
# Problem
DOB: 11/30/1990
Call 617-555-0100 for the scheduling desk.
""")
        result = run(root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("possible PHI-shaped date/phone", result.stdout)

    def test_quote_missing_transcript_is_rejected(self) -> None:
        root = make_vault()
        write(root, "02-Problems/PROB-001-Quote.md", f"""---
type: problem
project: pm-harness
id: PROB-001
status: discovery
updated: {TODAY}
evidence:
  - source_type: interview
    pointer: INT-001
    date: 2026-11-20
    strength: medium
    quote: "I cannot predict the bill."
---
# Problem
""")
        result = run(root)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("quote has no transcript", result.stdout)

    def test_quote_must_match_stored_transcript(self) -> None:
        root = make_vault()
        (root / "02-Problems").mkdir(parents=True)
        (root / "02-Problems" / "transcript.txt").write_text("That is not what I said.", encoding="utf-8")
        write(root, "02-Problems/PROB-001-Quote.md", f"""---
type: problem
project: pm-harness
id: PROB-001
status: discovery
updated: {TODAY}
evidence:
  - source_type: interview
    pointer: INT-001
    date: 2026-11-20
    strength: medium
    quote: "I cannot predict the bill."
    transcript: transcript.txt
---
# Problem
""")
        result = run(root)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("quote not found in transcript", result.stdout)


if __name__ == "__main__":
    unittest.main()
