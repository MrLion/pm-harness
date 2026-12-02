# Commands

The user invokes `/pm <subcommand> [args]`. Treat the trailing text as the subcommand.
Natural language also works; map it to the nearest subcommand and say which one you ran.

`/pm` is the `pm` **skill**, not a built-in command and not a bundle. Hermes registers the skill
from `$HERMES_HOME/skills/productivity/pm/` as the slash command `/pm`. The trailing text arrives in
the scaffold header as `User instruction: <text>` — same turn, never a separate message.

Do not install a bundle named `pm` beside the skill: the desktop lists both, so `/pm` appears twice.
One skill is the single command on every surface, including the classic CLI.

After installing, renaming, or removing the skill, start a new chat. The desktop builds its command
list when the app process starts, so an old `/product-management` entry or a duplicate `/pm` is a
cached palette, not an installed command. Verify the files first with `hermes skills list` (`pm`
only) and `hermes bundles list` (empty); restart Hermes if the palette still disagrees.

If `$HERMES_HOME/skill-bundles/pm.yaml` exists, archive it before verifying. A bundle beside the
skill registers a second `/pm` entry on desktop even when the skill itself is correct.

The repository ships the agent-layer source under `agent/skills/productivity/pm/`. It is still
profile-local at runtime. Install it with
`python3 scripts/install_agent_layer.py --vault . --hermes-home "$HERMES_HOME"`. The installer refuses
a target without `99-Playbook/Rules.md` and refuses to overwrite an existing skill unless `--update`
is passed. The repo copy is a snapshot, not runtime: when this skill changes, sync the updated skill
back into `agent/` before tagging a release. README must state the source, installer command,
`/pm status` smoke test, and expected result; the vault must remain usable without the skill. The
full setup and operating manual is `99-Playbook/Agent-Manual.md`; keep README, Architecture, and
Dashboard linked to it.

### `/pm doctor`
Read-only setup check for a human operator. Run:
`python3 scripts/doctor.py --vault . --hermes-home "$HERMES_HOME"`
Report PASS / WARN / FAIL and one next action. Do not edit files. A warning about an empty first
problem or a draft compliance scope is expected, not a failure.

### `/pm start`
Guided first run. Ask three questions: new or existing product, who has the problem, and what was
observed. Then create a blank problem scaffold:
`python3 scripts/new_artifact.py --vault . --type problem --title "<title>" --slug "<slug>"`
Fill the Problem Statement, User / Segment, JTBD, Evidence, and Next evidence sections from the
answers. Leave `confidence: low`, `frequency: unknown`, `severity: unknown`, and `Buyer: Unresolved`
when the answer is not evidenced. Do not write a PRD or decision.

### `/pm status`
Read-only. Report, in this order, and keep it tight:
1. Product health — objective, top metric, current priority thesis (cite the file)
2. Top 3 problems by severity × evidence strength
3. Top 3 opportunities by score, flagging any with no evidence table
4. Roadmap Now items and whether each has a validated opportunity behind it
5. Open decisions awaiting outcome (from `05-Decisions`)
6. Experiments in flight
7. Stale artifacts (>30 days since `updated:`, or past `review_after`)
8. **Recommended next action — one, with the reason**

No files are written. If the vault is thin, say what is missing rather than padding.

### `/pm discover`
Find problems and opportunities. Inputs: vault, web research, GitHub issues, user-provided sources.
Procedure:
1. Restate the discovery question in one sentence
2. Gather signal — quote sources with URLs and dates
3. Cluster into candidate problems; state who has the problem and how often
4. For each candidate, write `02-Problems/PROB-NNN.md` from the template
5. Rank by severity × frequency × evidence strength, then propose at most 3 worth pursuing
6. Update `03-Opportunities/Discovery Map.md` by linking the new canonical notes under the
   relevant desired outcome. Do not paste their content into the map.
7. If `Goals.md` has no approved objective, do not draw an opportunity tree and do not invent the
   desired outcome. Link the candidate problems as discovery candidates, mark the outcome `TBD`,
   and leave the coverage check unchecked. A blocked map is correct; a fabricated goal is not.

Rules: a problem with no source is an assumption — label it `confidence: low` and put it in
`Unknowns`. Never fabricate a quote, a metric, or a competitor claim. Say `Evidence unavailable.`

### `/pm analyze <ID>`
Deep-dive an `OPP-NNN` (or the opportunity implied by a `PROB-NNN`). Sections, in order:
Evidence audit (supporting/contradicting, with strength ratings) → impact (customer/business/
strategic) → alternatives → risks → unknowns → cheapest experiment.
Always end with the explicit gaps: "what would change this recommendation".

### `/pm challenge <ID>`
Adversarial review. Write it into the opportunity's `## Adversarial challenge` section:
- What if we are wrong? Name the load-bearing assumption.
- What evidence contradicts this? If none found, say where you looked.
- Which claims are unsupported?
- Are we solving the right problem, or a symptom?
- What would invalidate the opportunity outright?
- What is the cheapest way to find out?

Be genuinely adversarial. A challenge that validates everything has failed. Do not soften it to
be agreeable — the value of the harness is friction here.

### `/pm prd <ID>`
Draft `07-Delivery/PRDs/PRD-NNN.md`. Refuse (and say why) if the validation gate is unmet:
no evidence table, no challenge run, no baseline metric. When refusing, offer the experiment
that would unblock it.

Set `opportunity`, `decision`, `experiment`, `baseline_metric`, and a non-empty `evidence` list in
the frontmatter, and include a `## Challenge` section and at least one sourced Evidence row. The
three references must resolve to existing notes of the right type; the linked experiment's `status`
must be `completed` or `passed`. The validator rejects a live PRD that is missing any of these; the
prompt refusal is only the pre-check.

Evidence is a YAML list with `source_type`, `pointer`, `date`, and `strength`. `agent-inferred` never
counts toward the gate. If a quote names a stored transcript, the quote must appear in it.

### `/pm decide <question>`
Write `05-Decisions/DEC-NNN.md` — decision criteria (3–6, weighted when consequential), options
with hard constraints, a tradeoffs table for summary, prose detail for every criterion, what each
option gives up, rationale, assumptions, reversibility, residual risk/dissent, expected outcome
(measurable, with a date), and review date. Propose it; the human accepts. Never mark a decision
`accepted` on the human's behalf.

An accepted decision requires `approved_by` listed in `05-Decisions/approvers.yaml`, `approved_at`
(YYYY-MM-DD), and a matching row in `05-Decisions/_Approvals.md`. The validator rejects an accepted
decision without all three.

### `/pm review`
Vault-wide audit. Findings grouped, each with the file and the concrete gap:
- **Stale** — files past `review_after` / `review_cadence_days` / 30 days untouched
- **Orphaned** — problems with no opportunity, opportunities with no decision, PRDs with no experiment
- **Unsupported** — assumptions with no evidence row
- **Contradictions** — Strategy priority vs. roadmap composition, metric vs. goal, decision vs. roadmap
- **Missing metrics** — PRDs with no measurable criteria or no baseline
- **Unrecorded outcomes** — accepted decisions past `review_date` with `actual_outcome: Pending`
- **Research gaps** — recurring assumptions with no research note behind them; a report cited only
  inside a template with no live `04-Research/` note
- **Map integrity** — Discovery Map branches with no desired outcome, missing canonical links,
  single-solution branches despite high uncertainty, or solutions that exist only in the map
- **Goal/metric gaps** — OKRs with unmeasurable KRs; a North Star without a precise definition,
  source, inputs or guardrails
- **Compliance gaps** — PHI/PII work without a live `11-Compliance` scope that is `approved` or
  `active` (template presence is not a gate); missing classification, jurisdiction, named owner,
  BAA, risk assessment, incident plan, or compliance review

End with the three highest-leverage fixes and a proposed edit for each. Do not make the edits
unless asked.

When reporting freshness, treat these states separately: **overdue**, **missing date**, and
**current**. Coverage includes Product, Users/Personas/JTBD/Feedback, Problems, Opportunities,
Research, Decisions, delivery artifacts, Roadmap, and Reviews. Do not hide notes without `updated:`
merely because no overdue rule matches. Missing required review deadlines on open opportunities and
accepted-but-unresolved decisions are separate findings from stale `updated:` dates.
