import argparse
import shutil
from pathlib import Path
from ultralytics import YOLO


def main() -> None:
    args = parse_args()

    export_model(args.tile_cropper_model, args.output_folder / "tile_cropper.onnx")
    export_model(args.object_masker_model, args.output_folder / "object_masker.onnx")
    export_model(args.habitat_masker_model, args.output_folder / "habitat_masker.onnx")


def export_model(input_path: Path, output_path: Path) -> None:
    model = YOLO(input_path)
    result = model.export(format="onnx", task='segment')
    shutil.copy(result, output_path)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output_folder", type=Path, required=True)
    parser.add_argument("--tile_cropper_model", type=Path, required=True)
    parser.add_argument("--object_masker_model", type=Path, required=True)
    parser.add_argument("--habitat_masker_model", type=Path, required=True)
    parser.add_argument("--margin", type=float, default=0.1)

    return parser.parse_args()


if __name__ == "__main__":
    main()
