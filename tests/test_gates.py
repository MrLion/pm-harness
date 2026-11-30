"""Deterministic contract tests for the validator gates.

These are not agent-quality evals. They prove the repository rejects artifacts that
violate the contract, regardless of who wrote them.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "scripts" / "validate_vault.py"


def make_vault() -> Path:
    root = Path(tempfile.mkdtemp(prefix="pm-gate-test-"))
    (root / "99-Playbook").mkdir(parents=True)
    (root / "99-Playbook" / "Rules.md").write_text("# Rules\n", encoding="utf-8")
    return root


def write(root: Path, relative: str, content: str) -> Path:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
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
updated: 2026-11-23
opportunity: OPP-001
decision: DEC-001
experiment: EXP-001
experiment_status: completed
baseline_metric: 40%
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
        write(root, "07-Delivery/PRDs/PRD-001-Thin.md", """---
type: prd
project: pm-harness
id: PRD-001
status: draft
updated: 2026-11-23
---
# PRD
""")
        result = run(root)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("PRD gate", result.stdout)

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

    def test_agent_inferred_evidence_does_not_open_the_gate(self) -> None:
        root = make_vault()
        body = prd_body().replace(
            "baseline_metric: 40%",
            """baseline_metric: 40%
evidence:
  - source_type: agent-inferred
    pointer: model-summary
    date: 2026-11-20
    strength: weak""",
        )
        write(root, "07-Delivery/PRDs/PRD-001-Inferred.md", body)
        result = run(root)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("agent-inferred only", result.stdout)

    def test_accepted_decision_needs_human_approval(self) -> None:
        root = make_vault()
        write(root, "05-Decisions/DEC-001-No-Approval.md", """---
type: decision
project: pm-harness
id: DEC-001
status: accepted
updated: 2026-11-23
---
# Decision
""")
        result = run(root)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("named human approver", result.stdout)

    def test_accepted_decision_with_approval_passes(self) -> None:
        root = make_vault()
        write(root, "05-Decisions/DEC-001-Approved.md", """---
type: decision
project: pm-harness
id: DEC-001
status: accepted
updated: 2026-11-23
approved_by: "Head of Product"
approved_at: 2026-11-23
---
# Decision
""")
        result = run(root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_draft_compliance_blocks_phi_note(self) -> None:
        root = make_vault()
        write(root, "11-Compliance/COMP-001-Scope.md", """---
type: compliance-scope
project: pm-harness
id: COMP-001
status: draft
updated: 2026-11-23
owner: Unassigned
data_classification: unsure
jurisdiction: unsure
---
# Scope
""")
        write(root, "02-Problems/PROB-001-PHI.md", """---
type: problem
project: pm-harness
id: PROB-001
status: discovery
updated: 2026-11-23
phi: true
---
# Problem
""")
        result = run(root)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("PHI-tagged note", result.stdout)

    def test_template_draft_scope_does_not_block_a_phi_note(self) -> None:
        root = make_vault()
        write(root, "99-Playbook/Templates/Compliance/COMP-001-Scope.md", """---
type: compliance-scope
project: pm-harness
id: COMP-001
status: draft
updated: 2026-11-23
owner: Unassigned
data_classification: unsure
jurisdiction: unsure
---
# Scope template
""")
        write(root, "02-Problems/PROB-001-PHI.md", """---
type: problem
project: pm-harness
id: PROB-001
status: discovery
updated: 2026-11-23
phi: true
---
# Problem
""")
        result = run(root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_quote_must_match_stored_transcript(self) -> None:
        root = make_vault()
        (root / "02-Problems").mkdir(parents=True)
        (root / "02-Problems" / "transcript.txt").write_text("That is not what I said.", encoding="utf-8")
        write(root, "02-Problems/PROB-001-Quote.md", """---
type: problem
project: pm-harness
id: PROB-001
status: discovery
updated: 2026-11-23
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
