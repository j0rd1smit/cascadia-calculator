# Cascadia score calculator

Take a photo of your [Cascadia](https://www.flatout.games/cascadia) board and get the score for every scoring card.

**Try it: [cascadia.jordismit.com](https://cascadia.jordismit.com/)**

- Scores wildlife cards A to D, all five habitats and the majority bonuses, for up to 6 players.
- Everything runs in your browser. Your photos are not uploaded.
- Nature tokens and Landmarks points are typed in, a photo does not show them.
- A wrong score? Correct it in the table, and [report it](https://github.com/j0rd1smit/cascadia-score-calculator-issues/issues).

For a good result, photograph the whole board from above, in good light, with all tiles in view.

## How it works
1. A YOLOv8 model finds the tiles.
2. Two more find the animals and habitats on every tile.
3. The tiles are placed on a hex grid, which also corrects for the camera angle.
4. Every scoring card is computed on that grid.

The models run with ONNX Runtime in a web worker. There is no server.

## Folders
| Folder | What |
|---|---|
| [`frontend/`](frontend/README.md) | the site: React, TypeScript, detection and scoring |
| [`training/`](training/README.md) | datasets, labelling, training and evaluation of the models, and the original Python scorer |
| `fixtures/` | boards with known scores, used by the tests of both |
| `design/` | where the project is heading |

## Run it locally
You need Node 22 and Python 3.

```bash
python3 scripts/fetch_models.py  # downloads the models from the releases
cd frontend
npm ci
npm start
```

## License
[AGPL-3.0](LICENSE). The models are trained with [Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics), which has the same license.
Parts of the code come from other projects: [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

This is an unofficial fan project, not affiliated with the makers of Cascadia. Their artwork is not covered by the license.
