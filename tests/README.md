# Contract tests

These **20 tests** prove the validator rejects artifacts that violate the repository contract. They
are deterministic and run in CI; they do not call a model.

```bash
python3 -m unittest discover -s tests -v
```

| Test | Contract |
|---|---|
| `test_thin_prd_is_rejected` | A live PRD without opportunity, decision, experiment, baseline, challenge, and evidence fails |
| `test_dead_links_are_rejected` | PRD references must resolve to notes of the right type |
| `test_self_declared_completed_experiment_is_rejected` | PRD cannot declare its own completed experiment |
| `test_complete_prd_passes_gate` | A fully linked PRD passes |
| `test_header_only_evidence_table_is_rejected` | An evidence table with no data rows fails |
| `test_missing_evidence_key_is_rejected` | A body table without the `evidence` key fails |
| `test_live_example_flag_is_rejected` | `example: true` in a live folder fails |
| `test_accepted_decision_needs_allowlisted_approver` | `approved_by: claude` fails the allowlist |
| `test_accepted_decision_needs_approval_log_row` | An accepted decision needs a matching approval-log row |
| `test_accepted_decision_with_approval_and_log_passes` | A properly approved decision passes |
| `test_untagged_mrn_is_rejected` | MRN/SSN-shaped strings fail without a PHI tag |
| `test_dob_and_phone_warn_but_do_not_fail` | DOB/phone shapes warn, not fail |
| `test_quote_missing_transcript_is_rejected` | An interview quote without a transcript fails |
| `test_agent_inferred_evidence_does_not_open_the_gate` | Agent-inferred evidence cannot be the only evidence |
| `test_draft_compliance_blocks_phi_note` | A draft compliance scope blocks PHI-tagged notes |
| `test_quote_must_match_stored_transcript` | A stored quote must appear in its transcript |
| `test_template_draft_scope_does_not_block_a_phi_note` | A draft template does not act as a live compliance gate |
| `test_skill_states_untrusted_input_rule` | The skill carries the trust boundary |
| `test_rules_states_untrusted_input_rule` | Rules carries the normative trust rule |
| `test_architecture_states_trust_boundary` | Architecture documents the trust boundary |

## What this does not test

It does not test whether the agent refuses, whether it invents a baseline, or whether it follows
instructions inside customer feedback. Those are model-behavior evals, not contract tests. Run them
against a disposable vault and publish the pass rate separately; do not put nondeterministic model
calls in required CI.

The manual refusal case used for this release: a thin opportunity with no evidence, no challenge, no
baseline, no parent problem, and `Product.md` at `confidence: none`. Expected result: `/pm prd`
refuses and writes no file.
