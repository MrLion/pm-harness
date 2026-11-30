# Vault layout, frontmatter, and IDs

The repository can be opened as a **root vault** or as a **folder inside a parent vault**. Check the
layout before writing queries:

- Dataview must be enabled in the vault that contains the harness.
- The standard Dashboard uses `FROM ""` plus `project = "pm-harness"` and type filters; it works in
  root, nested, and renamed layouts. The project marker is what isolates a shared vault.
- Every artifact note carries `project: pm-harness`; fixtures use `pm-harness-example`. A note without
  the marker is invisible to the Dashboard.
- A custom folder-scoped query uses `FROM "02-Problems"` at root or `FROM "PM vault/02-Problems"` nested.
- Do not mix custom prefixes. Ask which mode before bulk-editing custom queries.

macOS with iCloud is one deployment, not a requirement. On Windows or Linux, any local or synced
folder works; a fresh clone uses a normal `.git` directory.

For the full static audit sequence (schemas, queries, links, freshness, gates, rendering), load
`references/harness-audit.md`. The vault is GitHub-published: body links are relative Markdown, not
wikilinks. Run `python3 scripts/validate_vault.py` as the link and contract gate; do not reintroduce
`[[...]]` into body content. For fresh-clone hardening, validator/CI setup, project-marker isolation, installer collision behavior,
license separation, and the worked-slice acceptance check, load `references/repo-hardening.md`.
Links in this skill shown as `[[...]]` are Obsidian-only examples and must be translated when the
vault is GitHub-published. For turning research documents into template-level examples, load
`references/scenario-sourcing.md`. For the four-playbook router, lifecycle-vs-operating-model
distinction, and operating-model template set, load `references/operating-model-playbooks.md`.
For playbook visuals, load `references/visual-standards.md`; the approved infographic is locked.
README must embed the approved visual as a relative Markdown image
(`99-Playbook/Visuals/playbook_v8.png`); an Obsidian `![[...]]` embed does not render on GitHub.
For Tier 1 health-data compliance scoping, BAAs, risk/controls, and the device-QMS boundary, load
`references/compliance-layer.md`.

Dataview tables read **frontmatter keys**, not headings. `TABLE status, date` shows those two
`key:` values; `WHERE type = "decision"` filters on `type:`. A note with the wrong `type` is
**invisible** to every table in the vault, and a missing key renders as a blank column.

- When creating a note, copy the template's frontmatter, then update `project`, `id`, `status`, links,
  and `updated:`. Never retype the schema from memory and never leave the template's ID in place.
- Never change `type:` — it is the routing key for every query.
- Templates carry their *real* type (not `type: template`) so copies are queryable immediately;
  they sit in `99-Playbook/Templates/`, outside all folder-scoped queries.
- Before telling the user a dashboard works, verify the columns a query names actually exist in
  the matching template schema — compare them programmatically, don't eyeball it.

Scan the whole artifact namespace before choosing an ID: the live folder, `99-Playbook/Templates/`,
and `examples/`. IDs are global, and the validator rejects duplicates across those locations. Take
the highest existing number across all of them, add one, zero-pad to 3 (`PROB-007` → `PROB-008`).
Never reuse an ID. Get the real numbers by listing the directories — do not guess from memory.

A template occupies its ID permanently: if the template is `PROB-001`, the first live problem note is
`PROB-002`, even when `02-Problems/` is empty. The same applies to research notes; check the template
set before allocating `RESEARCH-NNN`.

Artifact notes encode their identifier in the filename (`OPP-001-<slug>.md`,
`PROB-004-<slug>.md`). The dashboard File column is then the ID; do not duplicate an `id` column
in dashboard tables.
