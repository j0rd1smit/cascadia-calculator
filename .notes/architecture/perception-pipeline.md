# Perception pipeline

Photo to one `CroppedMaskPrediction` per tile:
1. Tile cropper (960 px) finds tile boxes, each widened by a margin.
2. Object masker and habitat masker (480 px) run on each crop.
3. Masks outside the centre-most tile mask are dropped. Without a tile mask the crop is skipped.

Score request: `{croppedMaskPredictions: [{bbox: {label, confidence, xyxyn}, maskPredictions: [{label, score, polygon}]}]}`.
Polygons are normalised to the crop, 0 to 1. The scorer maps them back to the photo with the box.

## Browser and Python differ
The browser pipeline is what users get. The Python one only serves evaluation and pre-labelling.

| | Browser | Python |
|---|---|---|
| code | `frontend/src/services/perception/onnxCroppedImageSegmentationModel.ts` | `training/cascadia_score_calculator/perception/cropped_image_segementation_model.py` |
| margin 0.1 | 10% of the size on each side | 5% on each side |
| mask kept when | over half of its area is inside the tile hull | inside, or IoU with the hull above 0.15 |
| tile masks | only the centre-most, as hull | all, the scorer picks |
| contours | mask dilated 3x3, largest contour | Ultralytics |
| duplicates | none removed | non-tile masks with IoU above 0.95 removed |

- `invoke evaluate` measures the Python pipeline, `frontend/scripts/evaluate.ts` the site's.
- Measured on the 5 labelled boards with the current scorer: both 125 of 125 ([[python-scorer-audit]]).
- The 5 labelled boards are training photos, so both numbers are optimistic for detection on new photos.
- Own habitat masks often stick a few percent out of the tile hull. Requiring 95% inside cost 4 of the 125 labels, anything from 20% to 70% gets all of them.
  On 6 validation boards, against scores from the annotations (150): 95% gives 123, 80% to 50% gives 134 or 135, below 50% neighbours leak in.
- One board takes 12 to 18 s in Chrome on a laptop, three at a time.
- The 134 training photos through the site: 103 give detections that score, 23 "no tile found" (correct, they have no tile labels), and 8 needed the guard for empty detections.
- A detection whose floored width or height is 0 makes the mask head fail (`OrtRun`, `Resize`), which would abort the whole photo. `frontend/src/services/perception/onnxSegmentationModel.ts` skips those. Two of the validation photos have one.
- Turf's `intersect` throws on about 1 in 1200 masks, one board in five. The area inside the hull comes from `shareInsideConvex` in `frontend/src/services/scoring/geometry.ts` instead.
- The saved detections in `dev-data/browser/` were made with the 95% rule: 98 tiles lack one of two habitats, 15 lack all.
- Running Ultralytics on the ONNX files needs the image size passed in (960 detect, 480 segment). It then gives the same scores as the `.pt` weights.
- The habitat model's own class name is `prarie`. The browser maps by index and sends `prairie`, Python uses the model's name and maps it in `training/cascadia_score_calculator/score_calculation/board_parser.py`.
- ONNX Runtime uses the threaded WASM build but runs single-threaded: threads need COOP and COEP headers, which the current server does not send.
