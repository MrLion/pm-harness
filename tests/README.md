# Contract tests

These tests prove the validator rejects artifacts that violate the repository contract. They are
deterministic and run in CI; they do not call a model.

```bash
python3 -m unittest discover -s tests -v
```

| Test | Contract |
|---|---|
| `test_thin_prd_is_rejected` | A live PRD without opportunity, decision, experiment, baseline, challenge, and evidence fails |
| `test_complete_prd_passes_gate` | A fully linked PRD passes |
| `test_header_only_evidence_table_is_rejected` | An evidence table with no data rows fails |
| `test_agent_inferred_evidence_does_not_open_the_gate` | Agent-inferred evidence cannot be the only evidence |
| `test_accepted_decision_needs_human_approval` | An accepted decision needs `approved_by` and `approved_at` |
| `test_accepted_decision_with_approval_passes` | A properly approved decision passes |
| `test_draft_compliance_blocks_phi_note` | A draft compliance scope blocks PHI-tagged notes |
| `test_quote_must_match_stored_transcript` | A stored quote must appear in its transcript |
| `test_template_draft_scope_does_not_block_a_phi_note` | A draft template does not act as a live compliance gate |

## What this does not test

It does not test whether the agent refuses, whether it invents a baseline, or whether it follows
instructions inside customer feedback. Those are model-behavior evals, not contract tests. Run them
against a disposable vault and publish the pass rate separately; do not put nondeterministic model
calls in required CI.

The manual refusal case used for this release: a thin opportunity with no evidence, no challenge, no
baseline, no parent problem, and `Product.md` at `confidence: none`. Expected result: `/pm prd`
refuses and writes no file.
