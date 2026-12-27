# Code map

## frontend/
| Path | What |
|---|---|
| `frontend/src/services/prediction/worker.ts` | the web worker the UI uses: loads models, predicts, scores |
| `frontend/src/services/prediction/predictionService.ts` | photo to detections to scores, no server call |
| `frontend/src/services/perception/` | ONNX inference, masks, contours: [[perception-pipeline]] |
| `frontend/src/services/scoring/` | the scorer: `scoreBoard.ts` is the entry, `board.ts` reads detections, `hexGrid.ts` places tiles, `cards/` has one file per animal, `bestSplit.ts` solves elk herds and hawk pairs exactly |
| `frontend/scripts/parity.ts` | compares every stage with the Python scorer's export |
| `frontend/scripts/evaluate.ts` | runs the site's detection and scoring in Node on the labelled photos |
| `frontend/src/ui/common/utils/score_utils.ts` | habitat majority bonuses and totals, already client-side |
| `frontend/src/types/scores.ts` | `GameScore`, the scorer's output shape |


## training/
| Path | What |
|---|---|
| `training/cascadia_score_calculator/score_calculation/` | the scorer: [[scoring-pipeline]] |
| `training/cascadia_score_calculator/perception/` | the `.pt` pipeline, for evaluation and pre-labelling only |
| `training/cascadia_score_calculator/dataset/`, `training/cascadia_score_calculator/utils/` | YOLO dataset and Label Studio helpers, geometry helpers, plots |
| `training/scripts/` | ingest, export, train, evaluate: [[commands-reference]] |
| `training/onnx_yolov8_components/` | NMS and mask-head ONNX graphs, tracked in git |
| `training/ui/prediction_visualizer.py` | Streamlit viewer, uses the Python scorer |

The Python scorer has three users besides parity: `training/scripts/evaluate_scoring.py`, the Streamlit viewer and the plots.
