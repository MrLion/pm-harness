# Schema migrations

The folder model and frontmatter contract change only with a versioned migration. Current schema:
**3**.

| Schema | Release | What changed | Migration |
|---|---|---|---|
| 1 | 0.1.0 | Initial artifact schema | — |
| 2 | 0.3.0 | PRD: `experiment`, `baseline_metric`. Decision: `approved_by`, `approved_at`. Evidence: typed YAML list. PHI: `phi` flag. | Add the new keys to live notes; leave values `Unknown`, `Unassigned`, or `[]` until evidence exists. Run the validator. |
| 3 | 0.4.0 | PRD references must resolve; linked experiment status is the source. `evidence` is required and non-empty. Approvers are allowlisted and logged. `example: true` is invalid in live artifact folders. PHI MRN/SSN tripwire. | Add `evidence`; link a real opportunity, decision, and completed experiment; create `05-Decisions/approvers.yaml`; add an approval-log row. Remove `example: true` from live artifact notes. |

## Rules

- Do not delete or rewrite old notes to make a migration pass. Add the missing keys.
- A live PRD without resolved opportunity/decision/experiment links, a completed/passed experiment,
  `baseline_metric`, a non-empty `evidence` list, or a Challenge section fails validation.
- An accepted decision without an allowlisted `approved_by`, `approved_at`, and matching approval-log
  row fails validation.
- A note with `phi: true` fails while a compliance scope is `draft`; an MRN/SSN-shaped string fails
  even without the tag.
- `schema_version` is optional while the repository is below 1.0; the validator checks the fields,
  not the number. Add it to new templates when the schema changes again.

## Migration check

```bash
python3 scripts/validate_vault.py
python3 -m unittest discover -s tests -v
```

The validator names the file and the missing field. Fix the note, not the validator.
