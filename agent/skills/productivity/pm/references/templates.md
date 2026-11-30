# Templates and examples

When the user supplies a research document and asks for scenarios/examples:

1. **Extract candidate problems first, not template content.** Pull concrete pain points with the
   exact evidence, numbers, and source context. Do not yet fill any artifact.
2. **Present a scenario menu before touching templates.** Offer the candidate problems and say which
   artifacts each would fit.
3. **Only after the user chooses** prefill the selected templates.
4. **One coherent running example beats scattered template fills.** If the user asks for one scenario
   across the templates, use that single candidate throughout the artifact chain, and collect the
   unchosen candidates on `99-Playbook/Future-Problem-Statements.md` — playbook scope, not
   `00-Product`. Include the source URL for any report those candidate problems rely on.
5. **Pair each artifact with its own concrete example and the relevant ambiguous fields only.** Do not
   repeat a generic ambiguous-field table in every template — that turns the example set into filler
   rather than a coherent case. Show what to fill, not just what the field means.
6. **Use US scenarios by default when pulling examples from the web.** Do not use UK or other
   non-US sources unless the user asks.
7. **Treat published examples as illustrative context, never as product evidence.** Label them as
   such and do not copy them into real artifact notes.
8. **Propagate the scenario's reasoning into every template example.** A strong central scenario note
   does not fix examples that still contradict it. Reuse its evidence wording, decision gates,
   experiment claims, metric definitions and release scope across the whole artifact chain.
9. **When the scenario changes, grep the templates for the old claims before declaring the example
   pass done.** Stale phrases like an observed-behaviour claim, a premature build choice, or a
   deferred capability still listed in the first release are defects even if the scenario page is correct.

When the user says "pre-fill the templates", fill the template body — not just add an example callout.

- Replace every `[FILL]` in the chosen template with scenario data. A collapsible `> [!example]`
  callout above an otherwise blank template is **not** a pre-filled template.
- Give the worked example one `case_id` in `00-Product/Scenario.md` and in every prefilled product
  template; `_Templates.md` names the case spine. Details: `references/scenario-sourcing.md`.
- Before calling the worked case coherent, run the measurement and rehearsal checks: label any
  survey-to-segment transfer, separate comprehension from prediction, define the denominator for
  non-bookers, and record prediction timing. Internal consistency is not enough if the case measures
  the wrong population or asks for recall after the bill.
  Details: `references/scenario-sourcing.md#worked-case-review-measurement-and-rehearsal-traps`.
- **Prediction timing is part of the metric.** Capture the patient's expected dollar amount before
  booking, after the estimate is shown, and before any bill or EOB is visible; compare it with final
  responsibility after adjudication. A retrospective answer measures recall, not prediction.
- **A synthetic rehearsal is not evidence.** Keep it in `99-Playbook/Templates/`, mark it
  `synthetic` with `confidence: none`, link it to the capture form, and leave the live decision
  unchanged. Use it to derive the exact next-test prompt; never let it fill `actual_outcome` or
  silently change a decision.
- Fill the real **product-lifecycle** templates in `99-Playbook/Templates/` in place. Do not create a separate
  `Pre-filled/` folder — the user rejected that shape.
- Keep frontmatter `type:` and section headings intact so the files remain renderable and
  query-compatible. Rename artifact examples so the ID leads the filename (`OPP-001-<slug>.md`);
  the file link is the dashboard identity, so do not add a separate `id` column to compensate.
- Keep the live Discovery Map unfilled. Worked-example IDs and links belong in
  `99-Playbook/Templates/Discovery-Map.md`; `03-Opportunities/Discovery Map.md` stays `[FILL]` until
  real artifacts exist.
- A template link to `00-Product/Goals|Strategy|Metrics` must target a filled doc. If the actual is
  still `[FILL]`, link the prefilled template or label the example illustrative; a resolving link to
  an empty doc is still a defective example.
- Verify the result with `grep -RIn '\[FILL' 99-Playbook/Templates`; expect zero hits in the product-lifecycle template set.
- Adding a new section to an existing product template reintroduces `[FILL]`; rerun the zero-FILL check after every bulk edit, not only at initial prefill.
- The template index page (`_Templates.md`) is part of the deliverable: update its worked-example scenario, its `[!example]` instruction, and any stated `FROM` count whenever the template set or scenario changes.
- Operating-model templates live under `99-Playbook/Templates/Operating-Models/` and are structure-only; their `[FILL]` prompts are intentional. Exclude that subtree from the product-template zero-FILL check.
- After pre-filling, run `python3 scripts/validate_vault.py` from the repository root. It checks
  Markdown links and anchors, frontmatter, ID uniqueness, filename/ID consistency, `project` markers,
  real calendar dates, approved-scope fields, product-template fill markers, open gates, and overdue
  decisions. Use `obsidian unresolved vault=<vault-name>` only as a second target index for legacy
  wikilinks.
- If a link resolves but opens a **template** rather than the canonical artifact, do not call it
  correct. Either create the canonical note or mark the map as illustrative.
- The pre-filled set is illustrative, not product evidence — label it as such.
- In Markdown tables, ordinary Markdown links need no pipe escaping; if a note still uses an
  Obsidian wikilink, write `[[Note\|Alias]]` because the unescaped `|` is parsed as a column separator.
- After a bulk edit in the GitHub-published vault, run `python3 scripts/validate_vault.py`. Do not
  use `check_wikilinks.py` as the link gate; it only sees wikilinks and reports zero after conversion.
