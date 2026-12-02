# Decision approvals

One row per accepted decision. The decision note carries `approved_by` and `approved_at`; this log is
the append-only audit trail that those fields point to. The approver must also appear in
[approvers.yaml](approvers.yaml); the validator checks both.

Do not record a decision as accepted until the named human has approved it. Do not put personal
contact details or patient data here.

| Date | Decision | Approved by | Decision status | Commit |
|---|---|---|---|---|
| | | | | |

## Rules

- `Approved by` is a named human role or person, not `Unassigned`, `agent`, or `Hermes`.
- `Date` is the approval date in `YYYY-MM-DD`.
- `Decision` links the `DEC-NNN` note.
- A row is never edited to change the approver; add a correction row instead.
- The validator checks the decision note fields, not this table. This log is for human audit.
