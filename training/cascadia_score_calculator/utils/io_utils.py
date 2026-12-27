from pathlib import Path

from cascadia_score_calculator.perception.cropped_mask_prediction import CroppedMaskPrediction


def get_latest_model_path(model_dir: Path | str) -> Path:
    model_dir = Path(model_dir)
    if not model_dir.exists():
        raise FileNotFoundError(f"Model directory {model_dir} does not exist")

    model_path = None
    model_version = -1

    for path in model_dir.iterdir():
        if path.is_dir() and path.name.isdigit():
            version = int(path.name)

            if version > model_version:
                model_path = path
                model_version = version

    if model_path is None:
        raise FileNotFoundError(f"No model found for model version found in {model_dir}")

    return model_path


def roboflow_image_name_to_original_image_name(image_path: Path) -> str:
    if ".rf." not in image_path.name:
        return image_path.name

    name = image_path.name.split(".rf.")[0]
    return name.replace("_jpg", ".jpg").replace("_png", ".png")


