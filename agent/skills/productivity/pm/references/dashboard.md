# Dashboard queries

When adding an example dashboard to `99-Playbook/Templates/`:

- Point example queries at the templates folder with `FROM ""` plus
  `contains(file.folder, "99-Playbook/Templates")` and `project = "pm-harness"` so they work in either
  layout, and state the canonical paths to use on real notes.
- Make the sample data exercise every filter. Name the `Pending` subset **pending recommendation**, not **no recommendation**: `Pending` is a recommendation value. The folder needs at least one `Pending` and one non-`Pending` opportunity; with one row the filtered and unfiltered tables look identical and teach nothing.
- Avoid two full opportunity lists. One canonical table plus one explicitly labelled subset or action queue is enough.
- When a dashboard section looks wrong, inspect the query predicate and the actual rows before explaining the field. Report the exact row set (“both tables return OPP-001 because it is the only opportunity and its recommendation is Pending”) instead of restating the definition.
- Do not add an `id` column when the filename already encodes the identifier; the clickable File column is the identity.
