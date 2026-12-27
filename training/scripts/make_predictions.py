import shutil
from argparse import ArgumentParser, Namespace
from pathlib import Path
import yaml

import tqdm
from PIL import Image

from cascadia_score_calculator.perception.cropped_image_segementation_model import CroppedImageSegmentationModel
from cascadia_score_calculator.perception.cropper import Cropper
from cascadia_score_calculator.perception.segmentation_model import MultiSegmentationModel
from cascadia_score_calculator.score_calculation.data_models.habitat_type import HabitatType
from cascadia_score_calculator.score_calculation.data_models.token_type import TokenType
from cascadia_score_calculator.utils.export_utils import to_yolo_format
from cascadia_score_calculator.utils.io_utils import roboflow_image_name_to_original_image_name

LABELS = [label.value for label in HabitatType] + [label.value for label in TokenType] + ["tile", "arrow"]



def main():
    args = parse_args()
    input_folder = Path(args.input_folder)
    output_folder = Path(args.output_folder)
    output_folder_images = output_folder / "images"
    output_folder_labels = output_folder / "labels"
    labels = args.labels
    confidence = args.confidence
    assert 0 <= confidence <= 1, f"Confidence must be between 0 and 1, got {confidence}"

    if not input_folder.exists():
        print(f"Input folder {input_folder} does not exist cannot make predictions")
        return


    output_folder_labels.mkdir(parents=True, exist_ok=True)
    output_folder_images.mkdir(parents=True, exist_ok=True)

    for label in labels:
        if label not in LABELS:
            raise ValueError(f"Unknown label {label}! Available labels are: {', '.join(LABELS)}")


    cropper = Cropper.from_path(args.tile_cropper_model)
    segementation_model = MultiSegmentationModel.from_paths([args.object_masker_model, args.habitat_masker_model])
    model = CroppedImageSegmentationModel(cropper, segementation_model, "Tile")

    data_yml_path = output_folder / "data.yaml"
    data = {
        "names": labels,
        "nc": len(labels),
        "train": f"../images",
    }
    with open(data_yml_path, "w") as f:
        yaml.dump(data, f)



    for path in tqdm.tqdm(list(input_folder.glob("*.jpg")), desc="Predicting"):
        try:
            image_path = output_folder_images / roboflow_image_name_to_original_image_name(path)
            label_path = output_folder_labels / f"{image_path.stem}.txt"

            if not image_path.exists():
                shutil.copy(path, image_path)

            if label_path.exists():
                continue

            image = Image.open(path)
            predictions = model.predict(image, args.margin)
            predictions = [prediction for prediction in predictions if prediction is not None]
            predictions = [prediction.to_convex_hull(["Tile"]) for prediction in predictions]
            predictions = [prediction.with_score_above(confidence) for prediction in predictions]
            predictions = [prediction.with_label(labels) for prediction in predictions]


            with open(label_path, "w") as f:
                f.write(to_yolo_format(predictions, labels))
        except Exception as e:
            print(f"Error processing {path}")
            raise e






def parse_args() -> Namespace:
    parser = ArgumentParser()
    parser.add_argument("--input_folder", type=Path, required=True)
    parser.add_argument("--output_folder", type=Path, required=True)

    parser.add_argument("--label", action="append",dest="labels", type=str, default=LABELS)
    parser.add_argument("--confidence", type=float, default=0.85)
    parser.add_argument("--margin", type=float, default=0.1)
    parser.add_argument("--tile_cropper_model", type=Path, required=True)
    parser.add_argument("--object_masker_model", type=Path, required=True)
    parser.add_argument("--habitat_masker_model", type=Path, required=True)


    return parser.parse_args()


if __name__ == '__main__':
    main()
