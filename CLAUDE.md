# CLAUDE.md
Cascadia score calculator: upload a photo of a Cascadia board, get the score for every scoring card.
Detection and scoring run in the browser. The Python scorer is the reference until phase 10.
Direction: a fully static site. Phases and decisions: `design/static-port.md`.

## Layout
- `frontend/`: React + TypeScript app, ONNX inference in a web worker.
- `training/cascadia_score_calculator/score_calculation/`: the Python scorer, the reference for the TypeScript port.
- `training/` (the rest): YOLO training on AzureML, Label Studio dataset tooling, model evaluation.
- `fixtures/`: rule cases and labelled boards, shared by the Python and TypeScript tests.
- `design/`: where the system is heading.
- `dev-data/`: git-ignored models, photos and annotations. What and how: `.notes/architecture/data-and-models.md`.
- File by file: `.notes/architecture/code-map.md`.

## Safety
- Never run anything that touches Azure, AzureML, Roboflow or Label Studio without the developer's OK in this session. Per command: `.notes/architecture/commands-reference.md`.
- Never git track board photos other than the two in `fixtures/photos/`, nor trained weights (`.pt`), `.env` or `config.json`.
- Never git track personal information.
- Work on `dev` or a branch from it. Never commit or push to `main`.
- Never force-push a branch with an open PR.
- Merging to `main` is always the developer's.

## Where knowledge lives
| what | where | lifetime |
|---|---|---|
| where the system is heading: phases, decisions, open questions | `design/` | until the direction changes |
| how the system works, why, measured facts, conventions | `.notes/` | until untrue, then deleted |

## Notes
- Before touching source, grep `.notes/index.md` and open only the notes you need.
- Before writing or changing a note, read `.notes/CLAUDE.md`.
- After finishing a phase, ask "what would the next session rediscover?". Only that goes into a note, often nothing.
- A change to something that stays true updates its note and `index.md` in the same change. Find them with `grep -rl <changed path> .notes/`.

## Scoring changes
- A scoring rule changes in this order: the rule case, the Python reference, the TypeScript port.
- Never loosen a parity check to make it pass. A mismatch is a bug in one of the two sides, find out which.
- Rules and their sources: `.notes/atomic_notes/cascadia-scoring-rules.md`.

## Code comments
Style for code, tests and docs: `.notes/preferences/code-style.md`.
- A comment says why the code is shaped this way, or states an assumption the code relies on but does not show.
- Not in comments: what the code does, or decision history.

## While working
- A question that blocks the work: ask the developer, do not guess.
- Out-of-scope bugs: report them, do not fix them in this change.
- Before pushing: `python3 scripts/check_notes.py`, plus the tests of every folder you touched.
