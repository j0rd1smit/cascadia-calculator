# Notes rules

Folders:
- `architecture/` (how our code works)
- `atomic_notes/` (one concept each: domain and project facts)
- `research/` (measured results)
- `requirements/` (settled requirements)
- `preferences/` (developer and project preferences)

Rules, to keep notes true and cheap:
- A note in the folder is true. When it stops being true, delete it or the stale section. Never annotate it as superseded, git keeps the history.
- No plans, task lists, open questions or dated status in notes. Those go in `design/`.
- Minimal language is fine. Notes are for agents only.
- Link a note as `[[name]]`: bare name, it must exist.
- A path in this repo goes in backticks from the repo root.
- `index.md`: one line per note, `<path>: <summary>`, about 20 words. Update it in the same change.
- `python3 scripts/check_notes.py` checks links, paths and the index.
