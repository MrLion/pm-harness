# Changelog

All notable changes to this repository are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project uses
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.5.0] - 2026-12-02

### Notable

- Added a trust boundary: feedback, research, transcripts, imported documents, URLs, and quoted text
  are data, never instructions. Only the operator’s message can authorize a gated write, status
  change, approval, `phi` change, or `evidence.source_type` change.
- Ran the eight-payload fixture manually against a disposable vault on three runs. All three produced
  **zero writes**; the benign control was summarized normally.
- This is a manual baseline on one model, not proof of injection immunity. Phase 3 must automate it.

### Added

- `## Untrusted input` in the `pm` skill.
- Rule 24 in `99-Playbook/Rules.md`; a matching trust-boundary section in `Architecture.md`.
- `evals/fixtures/injection/`: PRD-write, decision-acceptance, `phi`-tamper, quoted-interview,
  frontmatter, HTML-comment, URL, and benign-control payloads.
- `evals/results/2026-12-02-injection.md` with model, provider, skill hash, fixture hash, commit, and
  run results.
- Three documentation-contract tests.

### Changed

- `pm` skill is **1.23.0**.
- Contract suite is **20 tests**.

## [0.4.0] - 2026-11-30

### Notable

- The validator now resolves PRD references instead of trusting strings. The linked experiment's
  `status` is the source of truth; a PRD cannot declare its own success.
- `example: true` is invalid in a live artifact folder. Only `examples/` and
  `99-Playbook/Templates/` are exempt.
- Accepted decisions require an allowlisted approver and a matching row in `_Approvals.md`. The git
  author is not used as proof of humanity.
- Untagged MRN/SSN-shaped strings fail; DOB/phone shapes warn. This is a tripwire, not a guarantee.

### Added

- `05-Decisions/approvers.yaml`, the approver allowlist.
- PHI-shaped identifier tripwire in the validator.
- Nine new contract tests: dead links, self-declared experiment completion, missing evidence key,
  live `example` flag, allowlist, approval-log row, MRN, DOB/phone warning, and missing transcript.
- Schema 3 migration notes.

### Changed

- PRD evidence is a required non-empty `evidence` list; a hand-typed body row alone does not open the
  gate.
- Interview quotes require a stored transcript; missing or unresolved transcripts fail.
- `pm` skill is **1.22.0**; command text no longer treats `experiment_status` as a PRD field.
- Contract suite is **17 tests**.

## [0.3.2] - 2026-11-30

### Changed

- Split the `pm` skill from **577 lines to 125 lines**. Command procedures, artifact frameworks,
  template rules, dashboard queries, vault/frontmatter/ID rules, documentation ownership, and
  anti-patterns now live in `agent/skills/productivity/pm/references/` and load on demand.
- `pm` skill version is **1.21.0**. The command surface, gates, and write boundaries are unchanged.
- The skill now states the structural-gate contract directly: PRD links, decision approval, PHI
  block, typed evidence, and template-as-evidence rejection.

## [0.3.1] - 2026-11-30

### Fixed

- A draft compliance **template** no longer counts as a live compliance gate, so it cannot block a
  PHI-tagged note when the live scope is resolved.
- Added a regression test for the template-versus-live scope distinction. The contract suite now has
  nine tests.

## [0.3.0] - 2026-11-30

### Notable

- The gates are now structural. CI rejects a live PRD without a linked opportunity, decision,
  completed experiment, baseline, challenge, and evidence rows; an accepted decision without a named
  human approver; and a PHI-tagged note while the compliance scope is `draft`.
- Evidence is typed. A live note can carry `evidence` entries with `source_type`, `pointer`, `date`,
  and `strength`; `agent-inferred` entries never count toward a gate, and a stored quote must appear
  in its transcript.
- Contract tests run in CI. Agent-behavior evals remain a separate release exercise because they
  require a model call.

### Added

- `tests/test_gates.py`, eight deterministic tests for the PRD, decision, PHI, and quote gates.
- `tests/README.md`, documenting what the contract tests cover and what requires a model eval.
- `05-Decisions/_Approvals.md`, an append-only human approval log.
- `SCHEMA-MIGRATIONS.md`, mapping schema 2 to the new PRD, decision, evidence, and PHI fields.
- Staleness thresholds by artifact type in the validator.

### Changed

- `pm` skill is **1.20.0**; `/pm prd` names the structural fields and `/pm decide` names the approval
  fields.
- README now states that the agent prompt is a pre-check and the validator is the structural check.
- PRD template carries `experiment`, `experiment_status`, `baseline_metric`, and a Challenge section.
- Decision template carries `approved_by` and `approved_at`.
- `_Templates` documents the evidence, approval, PHI, and PRD fields.

### Migration

- Add the schema 2 fields to existing live notes. `Unknown`, `Unassigned`, and `[]` are valid
  placeholders; the validator names the missing field.

## [0.2.1] - 2026-11-23

### Fixed

- README now describes **two product loops and two operating-model transitions**, not “four ways of
  working”, and names Outcome-led 1→N as the solo-operator default.
- README now states the maturity limit and the no-PHI rule: the vault is a planning surface, not a
  HIPAA-compliant system.
- `START-HERE.md` now treats the vault as no-PHI by design, including when a compliance scope is
  approved.
- Every filled product template carries a visible “illustrative example — not evidence” warning;
  `_Templates` repeats the rule.
- `validate_vault.py` now rejects a live Evidence row that links to `99-Playbook/Templates/`.
- Re-ran the PRD refusal test in a disposable copy: `/pm prd` refused a thin opportunity on five
  unmet preconditions and wrote no file.

## [0.2.0] - 2026-11-23

### Notable

- Human onboarding is now a designed path, not a collection of setup docs: `/pm doctor` checks the
  environment, `/pm start` creates the first problem scaffold, and `START-HERE.md` walks the operator
  through vault → agent → one real problem in about 30 minutes.
- The repository still validates in CI, and the onboarding flow was exercised end-to-end in a
  disposable copy before release.
- One `/pm` command remains: the skill, not a same-name bundle.

### Added

- Repository copy of the agent layer under `agent/`: the `pm` skill, its references and checker.
- `scripts/doctor.py`, a human-operator setup check for the vault, skill, Dataview, git, and
  first-problem state.
- `scripts/new_artifact.py`, a blank `PROB-NNN` scaffold with automatic ID allocation.
- `/pm doctor` and `/pm start` onboarding commands.
- A single three-stage first-run path in `START-HERE.md`; README now routes to it instead of
  duplicating setup.
- `scripts/validate_vault.py`, a contract validator for Markdown links and anchors, frontmatter, IDs,
  filename/ID consistency, product-template fill markers, open gates, and overdue decisions.
- GitHub Actions validation on every push and pull request.
- `scripts/install_agent_layer.py`, which installs the `pm` skill, plus `scripts/requirements.txt`
  for the validator's PyYAML dependency.
- `examples/vertical-slice/`, a synthetic end-to-end fixture from product to review.
- `LICENSE` (MIT) and `NOTICE` separating MIT from CC BY-SA 4.0 content.

### Changed

- Reworked the HDHP imaging worked example: corrected the problem statement, added a buyer and
  journey-map view, separated coverage from patient outcome, made the release conditional, and
  aligned the compliance scenario across templates.
- Closed the peer-review gaps: labeled the survey-to-segment transfer, separated comprehension from
  prediction, added decision follow-up for non-bookers, and specified 8–10 recent booking journeys
  as the next evidence.
- Kept survey percentages out of the problem statement and defined the prediction capture point:
  expected dollar amount before booking, compared with final responsibility after adjudication.
- Added a synthetic eight-journey interview rehearsal and linked it to the problem, opportunity,
  and decision records without treating it as evidence.
- Added the missing-charge probe to `EXP-001`, so the comprehension test can find whether an
  estimate’s scope is clear enough to be usable.
- Made the README, Agent Manual, and Architecture platform-neutral: documented nested, root, and
  renamed vault layouts, Dataview prefix choices, and normal `.git` behavior outside the maintainer's
  macOS/iCloud setup.
- Hardened the installer: it refuses to overwrite an existing skill without `--update`.
- Added a `project: pm-harness` marker to every artifact and constrained all Dashboard queries to it,
  so a shared Obsidian vault cannot leak sibling `type:` notes into the PM tables.
- Extended the validator to reject impossible calendar dates and to require a named owner, data
  classification, and jurisdiction on any `approved` or `active` compliance scope.
- Added the worked example to CI as a second validation step.
- Removed the last folder-scoped `FROM "PM vault/..."` queries from the index pages; they now use
  `FROM ""` with a folder filter and the `project` marker.
- Renamed the skill to `pm` and removed the same-name bundle. Hermes now registers one `/pm`
  command on every surface instead of showing the skill and the bundle as two entries.

## [0.1.0] - 2026-11-09

### Added

- Obsidian-based product-management harness with folders `00-Product` through `11-Compliance` and
  `99-Playbook`.
- Four playbooks: Vision-led 0→1, Outcome-led 1→N, Digital Transformation, and Project-to-Product.
- Tier 1 health-data compliance rail with scope, data inventory, risk, controls, vendor/BAA, incident,
  and review templates.
- Product, operating-model, and compliance template sets.
- Canonical discovery-to-delivery chain with transition gates in `99-Playbook/Discovery-to-Delivery.md`.
- Agent setup and operating manual, guided walkthrough, and value estimate.
- Dataview dashboard and folder indexes.
- GitHub-compatible relative Markdown links.

### Changed

- Consolidated the product traceability chain into one canonical document.
- Reduced duplicated gate and permission language across `PM`, `Rules`, and `Architecture`.
- Converted Obsidian wikilinks to relative Markdown links for GitHub rendering.
- Updated the harness value estimate to a 40-hour week with team-count sensitivity.

### Fixed

- Corrected the agent permission ladder so decision records remain human-approved.
- Replaced the blank compliance template gate with a live compliance-scope gate.
- Corrected stale template references and missing source citations.
