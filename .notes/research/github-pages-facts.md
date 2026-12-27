# GitHub Pages facts

Measured on other sites, or from the docs.
- Gzips `.wasm` on the fly, no brotli. ONNX files: not measured.
- Sends `cache-control: max-age=600` on every file, not configurable. No custom headers at all.
- Site limit 1 GB, soft bandwidth limit 100 GB per month. At about 60 MB per first visit that is roughly 1,600 new visitors.
- A project site lives under `/<repo>/`, a custom domain at `/`.
- Deploy a CI artifact with `actions/upload-pages-artifact` and `actions/deploy-pages`. No `gh-pages` branch, so builds and models never enter git.
- Only a repo admin can switch Pages on, and it must be on before the first deploy.
- The `github-pages` environment deploys from the default branch only, so there are no previews.
