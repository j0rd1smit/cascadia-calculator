# Commands

Training tasks run in `training/` as `invoke <task>`, defined in `training/tasks.py`. Python 3.13, uv: `uv sync` for the scorer and tests, `--group <name>` for the rest (`training/pyproject.toml`).

| Task | Does | Touches |
|---|---|---|
| `evaluate` | score the labelled boards with the `.pt` models | local, needs models and photos |
| `start-prediction-visualizer` | Streamlit viewer | local |
| `ingest-data` | rotate, predict, upload to Label Studio, then moves the input folder | Label Studio write |
| `export-label-studio-dataset` | build a new dataset version | Label Studio read |
| `transform-to-single-tile-per-image-dataset` | crop per tile | local |
| `train-tile-cropper`, `train-object-masker`, `train-habitat-masker` | train on this machine, MPS on a Mac, and store `best.pt` as the newest version in `training/models/`. Needs the `training` group. 1 epoch scores near 0, 10 epochs reach about 0.95 for the cropper | local, hours |
| `export-onnx-models` | export the `.pt` models to ONNX and put them in `frontend/public/onnx/` | local |
| `release-models` | export, score the labelled boards, publish the ONNX files, write `frontend/models.json` | GitHub release, asks first |

Parity: `python scripts/export_parity.py <folder> --random 300 --requests <files>` in `training/`, then `npx tsx scripts/parity.ts <folder>` in `frontend/`. Run both after any change to either scorer.
Site evaluation: `npx tsx scripts/evaluate.ts ../dev-data/boards/images [board number ...]` in `frontend/`, 10 to 20 s per board.
Scorer tests: `.venv/bin/python -m pytest` in `training/`, about 15 s.

`training/tasks.py` reads model names from environment variables, listed in `training/.env.example`.

Frontend scripts run in `frontend/` with npm ([[frontend-toolchain]]):

| Script | Does |
|---|---|
| `start`, `build`, `preview` | Vite. `BASE_PATH=/<repository>/` builds for a site that does not live at `/` |
| `lint`, `typecheck`, `test` | ESLint, tsc over source, tests and scripts, Vitest |
| `test:browser` | Playwright on the build. Needs `build` first, and the models. Uses the photos in `fixtures/photos/`. About a minute |

CI (`.github/workflows/ci.yml`) runs all of these, pytest and the parity check on every push. On `main`, `.github/workflows/deploy.yml` runs it, then builds and deploys only when the push changed `frontend/`, `scripts/fetch_models.py`, `training/onnx_yolov8_components/` or the workflow itself. Its browser job downloads the models of `frontend/models.json`.
