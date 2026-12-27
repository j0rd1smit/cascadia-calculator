# Cascadia score calculator site

React and TypeScript, built with Vite. Detection (ONNX) and scoring run in a web worker, there is no server.

```bash
python3 ../scripts/fetch_models.py
npm ci
npm start
```

Checks: `npm run lint`, `npm run typecheck`, `npm test`, and after `npm run build` also `npm run test:browser`.
