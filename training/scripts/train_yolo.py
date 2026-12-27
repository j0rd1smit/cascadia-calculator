from __future__ import annotations

import tempfile
from argparse import ArgumentParser, Namespace
from pathlib import Path

import mlflow
import torch
import yaml
from ultralytics import YOLO, settings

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

    settings.update({"mlflow": args.use_mlflow})
    model = YOLO(base_model, task=args.task)

    dataset_yaml_path = f"{args.data_path}/data.yaml"

    with open(dataset_yaml_path, "r") as f:
        dataset_metadata = yaml.safe_load(f)
        n_classes = dataset_metadata["nc"]
        single_cls = n_classes == 1

    mlflow.log_param("base_model", base_model)
    mlflow.log_param("img_size", imgsz)
    mlflow.log_param("n_epochs", epochs)
    mlflow.log_param("use_cache", cache)
    mlflow.log_param("dropout_p", dropout)
    mlflow.log_param("batch_size", batch)
    mlflow.log_param("use_single_cls", single_cls)
    mlflow.log_param("use_test_time_augmentation", use_test_time_augmentation)
    for key, value in data_aug.items():
        mlflow.log_param(f"data_aug/{key}", value)

    run_id = mlflow.active_run().info.run_id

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
    )

    with mlflow.start_run(run_id=run_id):
        mlflow.log_metric("fitness", metrics.fitness)
        if epochs > 50:
            log_miscassifications(task, model, dataset_yaml_path)

    selection_metric = "fitness" if task == "detect" else "mean_iou/val"
    register_model_if_better(run_id, selection_metric=selection_metric)


def register_model_if_better(run_id: str, selection_metric: str = "fitness") -> None:
    client = mlflow.tracking.MlflowClient()
    current_run = client.get_run(run_id)
    experiment_id = current_run.info.experiment_id
    experiment = client.get_experiment(experiment_id)
    model_name = experiment.name

    models = client.search_model_versions(f"name='{model_name}'")
    if len(models) == 0:
        print(f"No previous models found for '{model_name}'. Registering new model.")
        _register_model(run_id, model_name)
        return

    latest_model = max(models, key=lambda model: model.version)
    latest_model_run_id = latest_model.run_id
    latest_model_run = client.get_run(latest_model_run_id)
    latest_model_metric = latest_model_run.data.metrics.get(selection_metric, None)

    current_run = client.get_run(run_id)
    current_run_metric = current_run.data.metrics.get(selection_metric, None)

    if current_run_metric is None:
        print(f"Current run does not have a metric '{selection_metric}'. Not registering new model for '{model_name}'.")
        return
    if latest_model_metric is None:
        print(f"Latest model does not have a metric '{selection_metric}'. Registering new model for '{model_name}'.")
        _register_model(run_id, model_name)
        return
    if current_run_metric > latest_model_metric:
        print(
            f"New model is better than the previous one ({current_run_metric} > {latest_model_metric}). Registering new model for '{model_name}'.")
        _register_model(run_id, model_name)
        return

    print(
        f"New model is worse than the previous one ({current_run_metric} <= {latest_model_metric}). Not registering new model for '{model_name}'.")


def _register_model(run_id: str, model_name: str) -> None:
    mlflow.register_model(f"runs:/{run_id}/weights", model_name)


def log_miscassifications(
        task: str,
        model: YOLO,
        dataset_yaml_path: str | Path,
        iou_threshold=0.5,
        conf_threshold=0.5,
) -> None:
    datasets = YoloDataset.from_yaml(dataset_yaml_path)


    for dataset_type in ["train", "val"]:
        ious = []
        predicted_labels = []
        true_labels = []
        dataset = datasets[dataset_type]
        mlflow.log_param(f"has_containment_fractions/{dataset_type}", dataset.has_containment_fractions)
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

                    mlflow.log_figure(figure, f"misclassifications/{dataset_type}/{image_stem}-{idx}.jpg")
                    figure.clear()
                    plt.close(figure)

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

                    mlflow.log_figure(figure, f"misclassifications/{dataset_type}/{image_stem}-{idx}.jpg")
                    figure.clear()
                    plt.close(figure)

            else:
                raise ValueError(f"Invalid task: {task}")

        if len(ious) > 0:
            # TODO build a confusion matrix
            mlflow.log_metric(f"mean_iou/{dataset_type}", sum(ious) / len(ious))
            mlflow.log_metric(f"classification_accuracy/{dataset_type}", accuracy_score(true_labels, predicted_labels))

            fig = plot_confusion_matrix(true_labels, predicted_labels)
            mlflow.log_figure(fig, f"misclassifications/confusion_matrix-{dataset_type}.jpg")
            fig.clear()
            plt.close(fig)



def get_device() -> str | int:
    if torch.backends.mps.is_available():
        return "mps"

    if torch.cuda.is_available():
        return 0

    return "cpu"



def parse_args() -> Namespace:
    parser = ArgumentParser()
    parser.add_argument("--data_path", type=str, required=True)
    parser.add_argument("--no_mlflow", action="store_false", default=True, dest="use_mlflow")
    parser.add_argument("--task", type=str, required=True, choices=["detect", "segment"])
    parser.add_argument("--imgsz", type=int, required=True, choices=[320, 480, 640, 960, 1120, 1280])
    parser.add_argument("--model_size", type=str, required=True, choices=["n", "s", "m", "l", "x"])
    parser.add_argument("--epochs", type=int, required=True)
    parser.add_argument("--close_mosaic_factor", type=float, required=True)

    return parser.parse_args()


if __name__ == "__main__":
    main()
