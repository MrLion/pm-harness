# Schema migrations

The folder model and frontmatter contract change only with a versioned migration. Current schema:
**2**.

| Schema | Release | What changed | Migration |
|---|---|---|---|
| 1 | 0.1.0 | Initial artifact schema | — |
| 2 | 0.3.0 | PRD: `experiment`, `experiment_status`, `baseline_metric`. Decision: `approved_by`, `approved_at`. Evidence: typed YAML list. PHI: `phi` flag. | Add the new keys to live notes; leave values `Unknown`, `Unassigned`, or `[]` until evidence exists. Run the validator. |

## Rules

- Do not delete or rewrite old notes to make a migration pass. Add the missing keys.
- A live PRD without `experiment`, `experiment_status`, `baseline_metric`, or a Challenge section fails
  validation.
- An accepted decision without `approved_by` and `approved_at` fails validation.
- A note with `phi: true` fails while a compliance scope is `draft`.
- `schema_version` is optional while the repository is below 1.0; the validator checks the fields,
  not the number. Add it to new templates when the schema changes again.

## Migration check

```bash
python3 scripts/validate_vault.py
python3 -m unittest discover -s tests -v
```

The validator names the file and the missing field. Fix the note, not the validator.
