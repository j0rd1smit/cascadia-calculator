import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import tqdm
from PIL import Image

from cascadia_score_calculator.perception.cropped_image_segementation_model import CroppedImageSegmentationModel
from cascadia_score_calculator.perception.cropper import Cropper
from cascadia_score_calculator.perception.segmentation_model import MultiSegmentationModel
from cascadia_score_calculator.score_calculation.board_parser import parse_board
from cascadia_score_calculator.score_calculation.data_models.habitat_type import HabitatType
from cascadia_score_calculator.score_calculation.score_calculators.bear_score_calculator import \
    bear_score_calculator_a, bear_score_calculator_b, bear_score_calculator_c, bear_score_calculator_d
from cascadia_score_calculator.score_calculation.score_calculators.fox_score_calculator import fox_score_calculator_a, \
    fox_score_calculator_b, fox_score_calculator_c, fox_score_calculator_d
from cascadia_score_calculator.score_calculation.score_calculators.habitat_size_calculator import \
    habitat_size_calculator_for
from cascadia_score_calculator.score_calculation.score_calculators.hawk_score_calculator import \
    hawk_score_calculator_c, hawk_score_calculator_a, hawk_score_calculator_b, hawk_score_calculator_d
from cascadia_score_calculator.score_calculation.score_calculators.salmon_score_calculators import \
    salmon_score_calculator_c, salmon_score_calculator_a, salmon_score_calculator_b, salmon_score_calculator_d
from cascadia_score_calculator.score_calculation.score_calculators.wapiti_score_calculator import \
    wapiti_score_calculator_c, wapiti_score_calculator_d, wapiti_score_calculator_a, wapiti_score_calculator_b
from cascadia_score_calculator.utils.visualization_utils import create_habitat_figure, \
    create_neighborhood_figure, create_token_mask_figure, create_tile_mask_figure

ROOT_FOLDER = Path(__file__).parent.parent


def main() -> None:
    args = parse_args()

    dataset_folder = args.dataset_folder
    assert dataset_folder.is_dir() and dataset_folder.exists(), f"Path {dataset_folder} is not a directory"

    output_folder = Path(args.output_folder)
    output_folder.mkdir(parents=True, exist_ok=True)

    cropper = Cropper.from_path(args.tile_cropper_model)
    segementation_model = MultiSegmentationModel.from_paths([args.object_masker_model, args.habitat_masker_model])
    model = CroppedImageSegmentationModel(cropper, segementation_model, "tile")

    all_predictions = {}
    correct_predictions = {}
    all_labels = {}
    mistakes = {}

    for image_path, label_path in tqdm.tqdm(_get_image_and_label_path(dataset_folder), desc="Evaluating images"):
        image = Image.open(image_path)
        cropped_mask_predictions = model.predict(image)
        board = parse_board(cropped_mask_predictions)

        tile_figure = create_tile_mask_figure(image, board.tiles)
        tile_figure.savefig(output_folder / f"{image_path.stem}_tiles.png")
        plt.close(tile_figure)

        token_figure = create_token_mask_figure(image, board.tiles)
        token_figure.savefig(output_folder / f"{image_path.stem}_tokens.png")
        plt.close(token_figure)

        neighborhood_figure = create_neighborhood_figure(image, board)
        neighborhood_figure.savefig(output_folder / f"{image_path.stem}_neighborhood.png")
        plt.close(neighborhood_figure)

        habitat_figure = create_habitat_figure(image, board)
        habitat_figure.savefig(output_folder / f"{image_path.stem}_habitat.png")
        plt.close(habitat_figure)

        with open(label_path, "r") as f:
            labeled_scores = json.load(f)
            all_labels[image_path.name] = labeled_scores

        predicted_scores = {
            "habitat_forest": habitat_size_calculator_for(board, HabitatType.FOREST),
            "habitat_mountain": habitat_size_calculator_for(board, HabitatType.MOUNTAIN),
            "habitat_prarie": habitat_size_calculator_for(board, HabitatType.PRAIRIE),
            "habitat_river": habitat_size_calculator_for(board, HabitatType.RIVER),
            "habitat_wetland": habitat_size_calculator_for(board, HabitatType.WETLAND),
            # A cards
            "bear_a": bear_score_calculator_a(board),
            "fox_a": fox_score_calculator_a(board),
            "hawk_a": hawk_score_calculator_a(board),
            "salmon_a": salmon_score_calculator_a(board),
            "wapiti_a": wapiti_score_calculator_a(board),
            # B cards
            "bear_b": bear_score_calculator_b(board),
            "fox_b": fox_score_calculator_b(board),
            "hawk_b": hawk_score_calculator_b(board),
            "salmon_b": salmon_score_calculator_b(board),
            "wapiti_b": wapiti_score_calculator_b(board),

            # C cards
            "bear_c": bear_score_calculator_c(board),
            "fox_c": fox_score_calculator_c(board),
            "hawk_c": hawk_score_calculator_c(board),
            "salmon_c": salmon_score_calculator_c(board),
            "wapiti_c": wapiti_score_calculator_c(board),
            # D cards
            "bear_d": bear_score_calculator_d(board),
            "fox_d": fox_score_calculator_d(board),
            "hawk_d": hawk_score_calculator_d(board),
            "salmon_d": salmon_score_calculator_d(board),
            "wapiti_d":  wapiti_score_calculator_d(board)
        }
        all_predictions[image_path.name] = predicted_scores
        predicted_keys = set(predicted_scores.keys())
        labeled_keys = set(labeled_scores.keys())
        assert predicted_keys == labeled_keys, f"Keys do not match: {predicted_keys} vs {labeled_keys}"

        for key in sorted(predicted_keys):
            predicted_value = predicted_scores[key]
            labeled_value = labeled_scores[key]

            if key not in correct_predictions:
                correct_predictions[key] = 0

            if predicted_value == labeled_value:
                correct_predictions[key] += 1
            else:
                if image_path.name not in mistakes:
                    mistakes[image_path.name] = []

                mistakes[image_path.name].append({
                    "type": key,
                    "predicted": predicted_value,
                    "labeled": labeled_value
                })

    accuracies = {key: correct_predictions[key] / len(all_predictions) for key in correct_predictions}

    overall_accuracy = _average(accuracies.values())

    accuracies_per_card_group = {card_letter: _get_accuracies_per_card_group(accuracies, card_letter) for card_letter in
                                 ["a", "b", "c", "d"]}

    result = {
        "cropper_model": _get_model_name(args.tile_cropper_model),
        "object_masker_model": _get_model_name(args.object_masker_model),
        "habitat_masker_model": _get_model_name(args.habitat_masker_model),
        "overall_accuracy": overall_accuracy,
        "accuracies": accuracies,
        "accuracies_per_card_group": accuracies_per_card_group,
        "mistakes": mistakes
    }

    with open(output_folder / "results.json", "w") as f:
        json.dump(result, f, indent=2)


def _get_model_name(model_path: Path) -> str:
    model_version = model_path.parent.parent.name
    model_name = model_path.parent.parent.parent.name

    return f"{model_name}:{model_version}"


def _average(lst: list[float | int]) -> float:
    if len(lst) == 0:
        return 0
    return sum(lst) / len(lst)


def _get_image_and_label_path(folder: Path) -> list[tuple[Path, Path]]:
    image_folder = folder / "images"
    label_folder = folder / "labels"

    assert image_folder.is_dir() and image_folder.exists(), f"Path {image_folder} is not a directory"
    assert label_folder.is_dir() and label_folder.exists(), f"Path {label_folder} is not a directory"

    image_paths = list(image_folder.glob("*.jpg"))
    results = []
    for path in image_paths:
        label_path = label_folder / (path.stem + ".json")
        assert label_path.exists(), f"Label path {label_path} does not exist"

        results.append((path, label_path))

    return results


def _get_accuracies_per_card_group(all_accuracies, card_letter: str):
    assert card_letter in ["a", "b", "c", "d"], f"Invalid card letter: {card_letter}"
    results = {}
    for key, value in all_accuracies.items():
        if "habitat" in key or f"_{card_letter}" not in key:
            continue

        if key not in results:
            results[key] = 0

        results[key] = value

    return _average(results.values())


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset_folder", type=Path, required=True)
    parser.add_argument("--output_folder", type=Path, required=True)
    parser.add_argument("--tile_cropper_model", type=Path, required=True)
    parser.add_argument("--object_masker_model", type=Path, required=True)
    parser.add_argument("--habitat_masker_model", type=Path, required=True)
    parser.add_argument("--margin", type=float, default=0.1)

    return parser.parse_args()


if __name__ == "__main__":
    main()
