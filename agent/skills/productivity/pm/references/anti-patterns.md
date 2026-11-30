# Anti-patterns this harness exists to prevent

| Temptation | Correct behaviour |
|---|---|
| Turn a feature request into a spec | Convert to a problem first |
| Fill an empty evidence table | Leave it empty, flag `confidence: low` |
| Write a PRD because the user asked for a doc | Check the gate, refuse, offer the experiment |
| Agree with an opportunity to be helpful | Challenge it, hard |
| Report status as a full inventory | Report health + one recommended action |
| Treat a scenario page or example callout as the requested deliverable | Check the actual artifact folder or pre-filled template set; if the user cannot see it, it does not exist for them |
| Announce the harness is working because the files are visible | Confirm the vault is registered and Dataview loaded |
| Add compliance as a fifth product loop | Treat it as a cross-cutting rail; Tier 2 only after medical-device/SaMD classification |
| Treat a report named in a template as a live source | Create a `04-Research/RESEARCH-NNN` note with the source URL and link it from the evidence rows |
| Treat a compliance template as the gate | Require a live `11-Compliance` scope with `approved`/`active`, resolved classification/jurisdiction, and a named owner |
| Call a coverage metric a North Star | Keep coverage as the leading metric and add a customer-outcome metric; coverage can rise while decisions do not improve |
| Keep a release `planned` while the decision is `defer` or the buyer is unresolved | Make it `conditional`, with the decision/buyer/compliance gate, named owners, and a simulated review |
| Write “patients cannot estimate” when the source shows partial estimate receipt | Write “cannot reliably predict,” and split the segment by receipt and accuracy |
| Ship prefilled templates without a case spine | Add `case_id`, a linked Scenario, a journey map, a buyer hypothesis, and a glossary |
| Trust `hermes bundles list` as proof the command is correct | Do not ship a bundle; verify `hermes skills list` shows `pm` and `/pm status` returns a report |
| Ship a bundle beside the skill | Install only the `pm` skill; a same-name bundle makes `/pm` appear twice on desktop |
| Give a live research note the template's ID | Allocate a new live ID (`RESEARCH-002` when the template is `RESEARCH-001`) and repoint evidence rows to it |
| Trust a template-index narrative (“Lantern”, “33 FROM”, “delete [!example]”) | Re-derive the example scenario, clause count, and live artifact counts from the current files |
| Treat the profile-local skill as shipped with the repo | Add the source under `agent/` and install instructions; the `$HERMES_HOME` copy is still required at runtime |
| Assume macOS/iCloud in public setup docs | Document root, nested, and renamed layouts with matching Dataview prefixes; the external git pointer is one deployment |
| Use `[[...]]` in a GitHub-published vault | Use relative Markdown links; GitHub renders literal brackets |
| Treat `obsidian unresolved` as a Markdown link check | It only sees wikilinks; run `python3 scripts/validate_vault.py` after conversion |
| Rely on prompt rules for gates and IDs | Add the executable validator and CI; prose is not enforcement |
| Ship a fresh clone with `PM vault/` prefixes | Use `FROM ""` plus `project = "pm-harness"` and the installer script |
| Let the installer overwrite an existing skill | Refuse collisions by default; require `--update` |
| Rely on `type:` filters to isolate a shared vault | Require `project: pm-harness`; sibling projects can use the same `type` values |
| Accept an approved compliance scope with `Unassigned` or unknown fields | Validate named owner, data classification, and jurisdiction in the validator |
| Call a synthetic fixture a live vertical slice | Mark it `example: true` / `synthetic: true`; keep live outcomes pending |
| Claim one license for a repo with Pichler-derived templates | Split MIT and CC BY-SA in `LICENSE` plus `NOTICE` |
| Invent a plausible metric or quote | `Evidence unavailable.` |
