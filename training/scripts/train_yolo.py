from __future__ import annotations

import shutil
import tempfile
from argparse import ArgumentParser, Namespace
from pathlib import Path

import torch
import yaml
from ultralytics import YOLO

from cascadia_score_calculator.dataset.yolo_dataset import YoloDataset
from cascadia_score_calculator.perception.bbox import BBox
from cascadia_score_calculator.perception.mask_prediction import MaskPrediction
from cascadia_score_calculator.utils.utils_misclassification import find_misclassifications, \
    visualize_misclassifications, find_misclassification_masks
import matplotlib.pyplot as plt
from sklearn.metrics import accuracy_score

from cascadia_score_calculator.utils.visualization_utils import plot_confusion_matrix


def main() -> None:
    args = parse_args()
    task = args.task

    if task == "detect":
        base_model = f"yolov8{args.model_size}.pt"
    elif task == "segment":
        base_model = f"yolov8{args.model_size}-seg.pt"
    else:
        raise ValueError(f"Invalid task: {args.task}")

    device = get_device()

    imgsz = args.imgsz
    epochs = args.epochs
    cache = True
    dropout = 0.1
    use_test_time_augmentation = False
    if device == "mps":
        batch = 16
    else:
        batch = -1

    data_aug = {
        "hsv_h": 0.015,
        "hsv_s": 0.7,
        "hsv_v": 0.4,
        "degrees": 180,
        "translate": 0.1,
        "scale": 0.5,
        "shear": 0,
        "perspective": 0,
        "flipud": 0.5,
        "fliplr": 0.5,
        "mosaic": 1.0,
        "copy_paste": 0.0,
        "close_mosaic": int(epochs * (1 - args.close_mosaic_factor)),
    }

    model = YOLO(base_model, task=args.task)

    dataset_yaml_path = f"{args.data_path}/data.yaml"

    with open(dataset_yaml_path, "r") as f:
        dataset_metadata = yaml.safe_load(f)
        n_classes = dataset_metadata["nc"]
        single_cls = n_classes == 1

    metrics = model.train(
        data=dataset_yaml_path,
        epochs=epochs,
        imgsz=imgsz,
        cache=cache,
        dropout=dropout,
        single_cls=single_cls,
        batch=batch,
        hsv_h=data_aug["hsv_h"],
        hsv_s=data_aug["hsv_s"],
        hsv_v=data_aug["hsv_v"],
        degrees=data_aug["degrees"],
        translate=data_aug["translate"],
        scale=data_aug["scale"],
        shear=data_aug["shear"],
        perspective=data_aug["perspective"],
        flipud=data_aug["flipud"],
        fliplr=data_aug["fliplr"],
        mosaic=data_aug["mosaic"],
        copy_paste=data_aug["copy_paste"],
        device=device,
        augment=use_test_time_augmentation,
        close_mosaic=data_aug["close_mosaic"],
        project=args.runs_folder,
    )

    run_folder = Path(model.trainer.save_dir)
    print(f"fitness: {metrics.fitness}")
    if epochs > 50:
        log_miscassifications(task, model, dataset_yaml_path, run_folder / "misclassifications")

    version_folder = store_model(run_folder / "weights" / "best.pt", Path(args.models_folder) / args.model_name)
    print(f"Stored as {version_folder}, export and evaluate use the newest version.")


def store_model(weights: Path, model_folder: Path) -> Path:
    versions = [int(path.name) for path in model_folder.glob("*") if path.name.isdigit()]
    version_folder = model_folder / str(max(versions, default=0) + 1)
    (version_folder / "weights").mkdir(parents=True)
    shutil.copy(weights, version_folder / "weights" / "best.pt")
    return version_folder


def log_miscassifications(
        task: str,
        model: YOLO,
        dataset_yaml_path: str | Path,
        output_folder: Path,
        iou_threshold=0.5,
        conf_threshold=0.5,
) -> None:
    datasets = YoloDataset.from_yaml(dataset_yaml_path)


    for dataset_type in ["train", "val"]:
        ious = []
        predicted_labels = []
        true_labels = []
        dataset = datasets[dataset_type]
        for item in dataset:
            image = item["image"]
            labels = item["labels"]

            result = model(image, verbose=False)[0]

            if task == "detect":
                prediction_bboxes = BBox.from_ultralytics_result(result)
                prediction_bboxes = [bbox for bbox in prediction_bboxes if bbox.confidence > conf_threshold]
                label_bboxes = [label.bbox for label in labels]

                misclassifications = find_misclassifications(
                    prediction_bboxes,
                    label_bboxes,
                    iou_threshold=iou_threshold
                )

                for idx, (prediction, true_label) in enumerate(misclassifications):
                    image_stem = item["image_path"].stem

                    title = f"{dataset_type}/{image_stem}"
                    figure = visualize_misclassifications(image, prediction, true_label, title=title)

                    _save_figure(figure, output_folder / dataset_type / f"{image_stem}-{idx}.jpg")

            elif task == "segment":
                prediction_masks = MaskPrediction.from_ultralytics_result(result)
                prediction_masks = [prediction_mask for prediction_mask in prediction_masks if
                                    prediction_mask.score > conf_threshold]

                prediction_label_matches = find_misclassification_masks(
                    prediction_masks,
                    labels,
                    iou_threshold=iou_threshold
                )
                if dataset.has_containment_fractions:
                    print(f"Filtering containment fractions for dataset {dataset_type}")
                    prediction_label_matches = prediction_label_matches.with_above_containment_fraction(0.95)
                else:
                    print(
                        f"Dataset {dataset_type} does not have containment fractions. Skipping containment fraction filtering.")

                ious.extend(prediction_label_matches.ious)
                for prediction, label in prediction_label_matches.correct + prediction_label_matches.wrong:
                    predicted_labels.append(prediction.label if prediction is not None else "background")
                    true_labels.append(label.label if label is not None else "background")

                for idx, (prediction, true_label) in enumerate(prediction_label_matches.wrong):
                    image_stem = item["image_path"].stem

                    title = f"{dataset_type}/{image_stem}"
                    true_label_mask = true_label.to_mask_prediction() if true_label is not None else None
                    figure = visualize_misclassifications(image, prediction, true_label_mask, title=title)

                    _save_figure(figure, output_folder / dataset_type / f"{image_stem}-{idx}.jpg")

            else:
                raise ValueError(f"Invalid task: {task}")

        if len(ious) > 0:
            # TODO build a confusion matrix
            print(f"mean_iou/{dataset_type}: {sum(ious) / len(ious)}")
            print(f"classification_accuracy/{dataset_type}: {accuracy_score(true_labels, predicted_labels)}")
            _save_figure(plot_confusion_matrix(true_labels, predicted_labels), output_folder / f"confusion_matrix-{dataset_type}.jpg")


def _save_figure(figure: plt.Figure, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path)
    figure.clear()
    plt.close(figure)



def get_device() -> str | int:
    if torch.backends.mps.is_available():
        return "mps"

    if torch.cuda.is_available():
        return 0

    return "cpu"



def parse_args() -> Namespace:
    parser = ArgumentParser()
    parser.add_argument("--data_path", type=str, required=True)
    parser.add_argument("--model_name", type=str, required=True)
    parser.add_argument("--models_folder", type=str, required=True)
    parser.add_argument("--runs_folder", type=str, required=True)
    parser.add_argument("--task", type=str, required=True, choices=["detect", "segment"])
    parser.add_argument("--imgsz", type=int, required=True, choices=[320, 480, 640, 960, 1120, 1280])
    parser.add_argument("--model_size", type=str, required=True, choices=["n", "s", "m", "l", "x"])
    parser.add_argument("--epochs", type=int, required=True)
    parser.add_argument("--close_mosaic_factor", type=float, required=True)

    return parser.parse_args()


if __name__ == "__main__":
    main()
