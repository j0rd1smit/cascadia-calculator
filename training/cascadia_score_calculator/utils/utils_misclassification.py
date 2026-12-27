from __future__ import annotations
import dataclasses
from typing import Iterable

import matplotlib.pyplot as plt
from PIL import Image

from cascadia_score_calculator.dataset.yolo_segmentation_label import YoloSegmentationLabel
from cascadia_score_calculator.perception.bbox import BBox
from cascadia_score_calculator.perception.mask_prediction import MaskPrediction
from cascadia_score_calculator.utils.visualization_utils import draw_bounding_box, draw_polygon

MaskPredictionPair = tuple[MaskPrediction | None, MaskPrediction | None]

@dataclasses.dataclass
class PredictionLabelMatches:
    wrong: list[tuple[MaskPrediction | None, YoloSegmentationLabel | None]]
    correct: list[tuple[MaskPrediction, YoloSegmentationLabel]]

    def with_above_containment_fraction(self, threshold: float) -> PredictionLabelMatches:
        return PredictionLabelMatches(
            wrong=[(prediction, label) for prediction, label in self.wrong if label is not None and label.containment_fraction >= threshold],
            correct=[(prediction, label) for prediction, label in self.correct if label.containment_fraction >= threshold]
        )

    @property
    def ious(self) -> list[float]:
        ious = []
        for prediction, label in self.correct:
            ious.append(label.intersection_over_union(prediction))

        for _ in self.wrong:
            ious.append(0)
        return ious

def _find_mask_label(
        mask_prediction: MaskPrediction,
        labels: Iterable[YoloSegmentationLabel],
        iou_threshold: float
) -> YoloSegmentationLabel | None:
    best_iou = 0
    best_label = None

    for label in labels:
        iou = label.intersection_over_union(mask_prediction)
        if iou >= iou_threshold and iou > best_iou:
            best_label = label
            best_iou = iou

    return best_label


def find_misclassification_masks(
        mask_predictions: list[MaskPrediction],
        labels: list[YoloSegmentationLabel],
        iou_threshold: float
) -> PredictionLabelMatches:
    misclassifications: list[tuple[MaskPrediction | None, YoloSegmentationLabel | None]] = []
    correct_predictions: list[tuple[MaskPrediction, YoloSegmentationLabel]] = []
    unmatched_labels = set(labels)

    for prediction in sorted(mask_predictions, key=lambda x: x.score, reverse=True):
        label = _find_mask_label(prediction, unmatched_labels, iou_threshold)
        if label is None or label.label != prediction.label:
            misclassifications.append((prediction, label))
        else:
            correct_predictions.append((prediction, label))

        if label is not None and label in unmatched_labels:
            unmatched_labels.remove(label)

    for label in unmatched_labels:
        misclassifications.append((None, label))

    return PredictionLabelMatches(
        wrong=misclassifications,
        correct=correct_predictions
    )


def _find_label(prediction: BBox, labels: Iterable[BBox], iou_threshold) -> BBox | None:
    best_iou = 0
    best_label = None
    for label in labels:
        iou = label.iou(prediction)
        if iou >= iou_threshold and iou > best_iou:
            best_label = label
            best_iou = iou
    return best_label


def find_misclassifications(
        predictions: list[BBox],
        labels: list[BBox],
        iou_threshold: float
) -> list[tuple[BBox | None, BBox | None]]:
    misclassifications = []
    unmatched_labels = set(labels)
    for prediction in sorted(predictions, key=lambda x: x.confidence, reverse=True):
        label = _find_label(prediction, unmatched_labels, iou_threshold)
        if label is None or label.label != prediction.label:
            misclassifications.append((prediction, label))

        if label is not None and label in unmatched_labels:
            unmatched_labels.remove(label)

    for label in unmatched_labels:
        misclassifications.append((None, label))

    return misclassifications


def visualize_misclassifications(
        image: Image.Image,
        prediction: BBox | MaskPrediction | None,
        true_label: BBox | MaskPrediction | None,
        title: str | None = None
) -> plt.Figure:
    n_rows = 1
    n_cols = 2
    figure = plt.figure(figsize=(6.4 * n_cols, 4.8 * n_rows))

    if title is not None:
        figure.suptitle(title)

    # plot the prediction
    plt.subplot(n_rows, n_cols, 1)
    plt.imshow(image)
    plt.axis("off")
    if prediction is None:
        plt.gca().set_title("Prediction: background")
    elif isinstance(prediction, MaskPrediction):
        plt.gca().set_title(f"Prediction: {prediction.label} - {prediction.score:.2f}")
        draw_polygon(plt.gca(), prediction.polygon, image.width, image.height, linewidth=3, color="red", alpha=1.0)
    elif isinstance(prediction, BBox):
        draw_bounding_box(plt.gca(), prediction.xyxyn, image_width=image.width, image_height=image.height, linewidth=3,
                          color="red", alpha=0.75)
        plt.gca().set_title(f"Prediction: {prediction.label} - {prediction.confidence:.2f}")
    else:
        raise ValueError(f"Unknown type of prediction: {type(prediction)}. Only support {BBox} and {MaskPrediction}")

    # plot the true label
    plt.subplot(n_rows, n_cols, 2)
    plt.imshow(image)
    plt.axis("off")
    if true_label is None:
        plt.gca().set_title("True label: background")

    elif isinstance(true_label, MaskPrediction):
        plt.gca().set_title(f"True label: {true_label.label}")
        draw_polygon(plt.gca(), true_label.polygon, image.width, image.height, linewidth=3, color="red", alpha=0.75)

    elif isinstance(true_label, BBox):
        draw_bounding_box(plt.gca(), true_label.xyxyn, image_width=image.width, image_height=image.height,
                          linewidth=3, color="red", alpha=1.0)
        plt.gca().set_title(f"True label: {true_label.label}")
    else:
        raise ValueError(f"Unknown type of true label: {type(true_label)}. Only support {BBox} and {MaskPrediction}")

    return figure


def _get_label_name(bbox: BBox | None) -> str:
    if bbox is None:
        return "background"
    return bbox.label
