# Documentation ownership and naming

Each page has one job; the source-of-truth map and drift rules are in
`references/documentation-ownership.md`. In short: `Discovery-to-Delivery.md` owns the chain,
`Rules.md` owns enforcement, `Architecture.md` owns storage/IDs, `Agent-Manual.md` owns setup and
command reference, and `Agent-Walkthrough.md` owns the guided lab. A new guide links to those owners
instead of restating them.

Release/versioning follows the `obsidian-vault-operations` skill: `VERSION`, `CHANGELOG.md`, and
`VERSIONING.md` must agree before a tag; never tag uncommitted work.

Public setup docs must not assume macOS or iCloud. The standard Dashboard uses `FROM ""` plus
`project = "pm-harness"` and type filters; custom folder-scoped queries carry the matching root,
nested, or renamed-folder prefix. Treat the external `.git` pointer as one deployment. Repo copies of
profile-local files must be sanitized: no absolute user paths. The skill resolves the vault at
runtime from the directory that contains `99-Playbook/Rules.md`; no vault path is embedded.

Simplified permission ladders must mirror `Rules.md` Rule 21 exactly. `05-Decisions` is
human-approved only; an agent may prepare options, not write or accept the decision record.

`99-Playbook/Harness-Value.md` owns time-value estimates. Treat every percentage and hour saving as
a hypothesis with assumptions, confidence, and a four-week validation plan — never as a measured
benchmark or a sales claim. Add new value claims there and link them from README rather than
scattering ROI numbers through setup or playbook pages. Do not keep a per-task savings table beside
the weighted roll-up; state one 40-hour roll-up, the overlap/adoption haircut, and the range. Method:
`references/value-estimation.md`.

- No `Hermes` branding in vault file names, page titles, section headings, anchors, or display
  aliases. Use `PM Playbook`, `PM Rules`, `PM Dashboard`; the old `99-Hermes` folder is gone.
- Every core page declares its audience in a callout: `README` and `START-HERE` are
  **For humans**; `PM`, `Rules`, and `Architecture` are **For AI agents only**; `Visual-Standards`,
  `Future-Problem-Statements`, and `Agent-Manual` are shared **For humans and agents**.
- Use `> [!NOTE]` / `> [!WARNING]` in the GitHub-published vault. Obsidian's `[!info]` and `[!warning]`
  render as literal text on GitHub; `[!quote]` is not a GitHub alert.
- When the user asks "is this page for agents/humans?", answer from the page's purpose and grammar
  first. Add or change the callout only when asked; do not silently relabel a page.
