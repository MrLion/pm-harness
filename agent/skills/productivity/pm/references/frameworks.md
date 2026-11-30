# Artifact frameworks

The vault's templates encode two published methods. Use them as written in
`99-Playbook/Templates/` rather than inventing structure:

| Artifact | Framework | Shape |
|---|---|---|
| `00-Product/Product.md` | Pichler | Product Vision Board: VISION · TARGET GROUP · NEEDS · PRODUCT (3–5 stand-out features) · BUSINESS GOALS + extended board |
| `00-Product/Strategy.md` | Pichler | strategy elements + differentiation + priority thesis |
| `00-Product/Goals.md` | Pichler + OKR + Impact Mapping | one Objective, measurable KRs, actor → behaviour change → deliverable map |
| `00-Product/Metrics.md` | Pichler + North Star | primary coverage metric + customer-outcome metric, inputs, guardrails and supporting KPIs |
| `03-Opportunities/Discovery Map.md` | Torres | Opportunity Solution Tree (OST) linking goal → problems → opportunities → solutions → experiments |
| `06-Roadmap/*` | Pichler | GO Product Roadmap rows: NAME · GOAL · METRICS · DATE · FEATURES (max 3–5) |
| `01-Users/Personas/` | Pichler | persona template with evidence count |
| `01-Users/Journey-Maps/` | Journey mapping | stages, actors, touchpoints, pain, evidence, links to Problems and Opportunities; a view, not evidence |
| `01-Users/Feedback/` | none | verbatim signal, source, sentiment and account frequency |
| `07-Delivery/Releases/` | Pichler | shipped goal, measured result, surprises and follow-up |
| `03-Opportunities/` | SVPG | 10-question opportunity assessment + four big risks |
| `07-Delivery/Experiments/` | SVPG | retires one primary named risk, with separately recorded secondary observations |
| `07-Delivery/PRDs/` | Pichler canvas + SVPG | solution brief that links a prototype |

These are **one operating model**, not independent document formats. The canonical product chain
and transition gates live in `99-Playbook/Discovery-to-Delivery.md`; link to that page instead of
restating a second chain here.

Operating-model playbooks use a separate structure-only set under
`99-Playbook/Templates/Operating-Models/`: transformation thesis, capability and value-stream maps,
product taxonomy, funding, adoption, portfolio roadmap, team topology, flow baseline, dependencies,
transition roadmap, and operating-model review. Do not force those into the product-lifecycle
templates above; see `references/operating-model-playbooks.md`.

Tier 1 compliance is a cross-cutting rail, not a fifth playbook. Templates live under
`99-Playbook/Templates/Compliance/`; live notes live in `11-Compliance/`. Start every product that
touches PII/PHI/ePHI with the **live** compliance scope in `11-Compliance` (allocate the next
`COMP-NNN`; `COMP-001` is the structure-only template), then data inventory, risk, controls,
vendor/BAA, incident, and review. A template's presence is not a gate: the live scope must have
`status: approved` or `active`, resolved classification and jurisdiction, and a named owner. If it
is `draft` or `Unassigned`, stop. Tier 2 — ISO 13485, ISO 14971, IEC 62304, device QMS — applies
only after a medical-device/SaMD classification. See `references/compliance-layer.md`.

**Every process flow is a table, not a code-block arrow diagram.** Use `Stage | Question | Artifact`
in README, playbooks, and methods pages. Make every Artifact cell a relative Markdown link to a
template or a named template section (`[Label](relative/path.md#section)`). A plain artifact name is
an incomplete playbook even when the template exists elsewhere. If no exact template exists, create
one or link the closest template section with an anchor and say which section it is. In the
GitHub-published vault, `[[...]]` renders as literal brackets; only use it when the user explicitly
asks for an Obsidian-only copy.

Rules that follow from this:

- **Declare the framework** in frontmatter (`Pichler`, `SVPG`, `Torres`, `North Star`,
  `Impact Mapping`, `OKR`, `none`, or a declared combination).
- **The Discovery Map is a view, not a source of truth.** Link canonical artifacts; never create
  an opportunity or solution that exists only in the map. Show alternative solutions and tests.
- **The map is incomplete if an open or deferred opportunity is missing.** Link every open/deferred
  opportunity; a closed no-go may be omitted. Count the links against the opportunity set before
  calling the map complete.
- **Keep pre-validation solution candidates inside the Opportunity's `Candidate solutions` table.**
  Each row must have a stable global `CAND-NNN` ID. The Discovery Map and PRD must cite that exact
  row (via `[[OPP-NNN#Candidate solutions]]` and `candidate_id:`), never an ad-hoc "Solution A".
  They are discovery artifacts; a PRD/solution brief is delivery-stage and remains gated.
- **Use `one primary named risk` for experiments**, not “exactly one concern of any kind.” Record
  secondary observations separately; only pre-registered observations become decision evidence.
- **Standard values:** confidence `none → low → medium → high`; research reliability
  `weak → medium → strong`; risk type `value/usability/feasibility/viability`; owner `PM/Design/Eng`.
  Sort those ranks meaningfully; do not rely on alphabetical order.
- **`recommendation` is the opportunity verdict, not the decision.** Allowed values are `Pending`
  (not assessed), `go` (worth the next experiment), `defer` (revisit under a named condition), and
  `no-go` (stop, with reason). `Pending` is valid during discovery; do not fill it just to clear a
  dashboard.
- **Store traceable relationships in frontmatter as quoted links** when they are meant to resolve
  (`opportunity: "[[OPP-000]]"` in Obsidian-only copies, or a Markdown link in the GitHub-published
  vault), not as plain IDs.
- **Every material write must set `updated:` to today.** Missing or stale maintenance dates are
  findings, not cosmetic issues.
- **OKRs keep one Objective per horizon** with measurable Key Results. **North Star** requires a
  precise customer-value definition, source, inputs and guardrails. Unknown baselines stay unknown.
- **Coverage metrics fix eligibility at intake.** Do not exclude cancellations from the denominator;
  report cancellations separately so the metric cannot hide them.
- **`/pm analyze` always fills the four risks** — value, usability, feasibility, business
  viability — each with a rating, a **named owner**, and the test that retires it.
- **`/pm challenge` must be willing to recommend no-go.** A challenge that validates everything
  has failed; see `Rules.md` Rule 16.
- **`/pm prd` refuses to produce a solution brief** when the primary metric has no baseline, or
  the opportunity's value risk is still untested.
- **Roadmap rows carry one goal each**, not a feature list with dates.
- **Decision criteria must discriminate across the options.** Use 3–6 criteria with a provisional
  weight only when the decision is consequential; drop criteria that are `unknown` for every option
  or record them as evidence gaps instead of scoring dimensions.
- **A tradeoff table is a summary, not the analysis.** Under the table, write one short bullet per
  criterion: how the options differ materially, why it matters, and the evidence status. Do not
  repeat “what would change” for every criterion — put one global reassessment trigger after the
  bullets. Add a compact “what each option buys / gives up / reversal trigger” table only when the
  decision needs it.
- **Ground feasibility tradeoffs in sources.** For criteria that depend on external facts (data
  access, vendor coverage, contracts, regulation), cite the source and separate Fact from
  Assumption. Do not present relative high/medium/low ratings as measured values; label them
  judgments. Reversibility can remain a judgment if it is labeled as one.
- Product-lifecycle templates are prefilled inline with a fictional worked example. Operating-model and compliance templates are structure-only and intentionally keep `[FILL]` prompts. Never copy an example into a real note — it exists to show shape.
- **Put examples inside each template for the chosen scenario; put unchosen candidates on a
  separate future-problems page.** Pair each example with a short field-by-field explanation of
  ambiguous fields and `[FILL]` placeholders.
- **Use US scenarios by default when pulling examples from the web.** Do not use UK or other non-US
  sources or scenarios unless the user asks for them. Treat published examples as illustrative
  context, never as product evidence.
- **Do not let an example outrun its evidence.** If a source says patients "would likely postpone"
  care, write stated intent — never observed postponement. When an example sets a tolerance or
  threshold, mark it provisional and distinguish a survey's accuracy band from a product standard;
  validate it against user expectations before treating it as a decision rule.
