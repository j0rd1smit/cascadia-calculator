# Commands

Training tasks run in `training/` as `invoke <task>`, defined in `training/tasks.py`. Python 3.11, Poetry.

| Task | Does | Touches |
|---|---|---|
| `evaluate` | score the labelled boards with the `.pt` models | local, needs models and photos |
| `start-prediction-visualizer` | Streamlit viewer | local |
| `ingest-data` | rotate, predict, upload to Label Studio, then moves the input folder | Label Studio write |
| `export-label-studio-dataset` | build a new dataset version | Label Studio read |
| `transform-to-single-tile-per-image-dataset` | crop per tile | local |
| `upload-dataset-to-azureml` | upload a dataset | AzureML write |
| `train-tile-cropper`, `train-object-masker`, `train-habitat-masker` | submit GPU jobs | AzureML, costs money |
| `download-model`, `download-all-models` | fetch weights | AzureML read |
| `export-onnx-models` | export the `.pt` models to ONNX and put them in `frontend/public/onnx/` | local |
| `release-models` | export, score the labelled boards, publish the ONNX files, write `frontend/models.json`. Only in a public repo | GitHub release, asks first |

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

CI (`.github/workflows/ci.yml`) runs all of these, pytest and the parity check on every push. On `main`, `.github/workflows/deploy.yml` runs it before it deploys. Its browser job downloads the models of `frontend/models.json`.
