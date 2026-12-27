# Notes index

One line per note. Grep, then open only what you need. Rules: `.notes/CLAUDE.md`.

## Index
.notes/architecture/code-map.md: what lives where in `frontend/` and `training/`.
.notes/architecture/commands-reference.md: every invoke task, npm script and CI, which ones touch Azure or other services.
.notes/architecture/perception-pipeline.md: photo to masks in browser and Python, score request shape, where the pipelines differ, measured accuracy of both, which photos fail and why.
.notes/architecture/scoring-pipeline.md: masks to scores: flattening, hex grid placement, neighbours, habitat sides, thresholds, the two implementations.
.notes/architecture/data-and-models.md: files outside git, which ONNX files are deployed with checksums, the labelled boards.
.notes/atomic_notes/cascadia-scoring-rules.md: rules and points per scoring card, corridors and majority bonuses, checked against the official rulebook.
.notes/preferences/code-style.md: how the developer wants code, tests and docs written.
.notes/research/github-pages-facts.md: compression, caching, limits, base path, deploy method of GitHub Pages.
.notes/research/python-scorer-audit.md: scorer accuracy against labels and annotations, why the hex grid and the habitat method were chosen, elk timings.
.notes/research/frontend-toolchain.md: traps of Vite, Vitest, OpenCV.js, Jimp and the dependency versions.
