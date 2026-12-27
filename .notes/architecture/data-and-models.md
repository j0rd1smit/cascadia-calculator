# Data and models outside git

All git-ignored. A fresh clone has none of it.

## dev-data/
Only on the developer's laptop. Cloud sessions get the models through `scripts/setup_cloud.sh`, but no photos or labels.

| Folder | Holds |
|---|---|
| `models/` | the 3 deployed ONNX files |
| `boards/images`, `boards/labels` | the labelled boards |
| `boards/requests` | score requests of those boards from the Python pipeline (`prarie` spelling) |
| `browser/` | photos through the site in Chrome: `.request.json` (polygons) and `.response.json` (the Python scorer's answer before any fix), split in `valid` (4), `train` (99, with the 5 labelled boards) and `crash-guard` (8, only with the crash guard in [[perception-pipeline]]). The other 23 photos have no tiles. A failed answer is `{"error": 500}`. `sizes.json`: width and height in pixels of all 134 photos |
| `annotations/train`, `annotations/valid` | YOLO polygon labels of the 134 training photos, class names in `data.yaml` |
| `photos-valid/` | the 10 validation photos |
| `probes/` | throwaway scripts behind the measurements in the notes, `drive.js` uploads photos in Chrome, the scorer probes only run on the Python scorer before the hex grid, `evaluate_onnx.py` evaluates without `.pt` weights |

The paths below are the originals under `training/` on the developer's laptop.

## Deployed models
Exported from the `.pt` weights with `training/scripts/export_models.py`.

| File | Model folder | Bytes | MD5 |
|---|---|---|---|
| `tile_cropper.onnx` | `tile_cropper_small-cascadia_labelstudio-8-cropper-tile/2` | 12448258 | `bf1fe489262953154cb42d2f41b23ad9` |
| `object_masker.onnx` | `object_masker_small-cascadia_labelstudio-9-single_tile_per_image-0_1-overlap-segment/1` | 13187593 | `1d5ba05ff44568f7404e95d61827542c` |
| `habitat_masker.onnx` | `habitat_masker_small-cascadia_labelstudio-9-single_tile_per_image-0_1-overlap-segment/1` | 13186019 | `179294482f5455e1fcdbba4c9d80fa29` |

`frontend/models.json` names the release and hashes of these files, `scripts/fetch_models.py` downloads them.
The site serves these three plus the two graphs in `training/onnx_yolov8_components/` under `/onnx/`.

## Labelled boards
`datasets/cascadia-scoring`: 5 photos, each with a JSON of 25 scores. The same photos are in the training data below.
The JSON keys spell prairie as `habitat_prarie`.
`fixtures/boards/` holds the detections and corrected scores of the same 5 boards, in git, with simplified outlines and no photos.
`fixtures/photos/` holds the only two photos in git: boards 1 and 2, made smaller, without metadata, approved by the developer for publication.
No other photo may be published.

## Training data
`datasets/cascadia_labelstudio-9`: 134 photos (124 train, 10 valid) with polygon labels for tiles, tokens, arrows and habitats.
24 of them have no tile label, 21 of those have no labels at all.
The polygons can feed the scorer without running a model.
Photos stay out of git.
