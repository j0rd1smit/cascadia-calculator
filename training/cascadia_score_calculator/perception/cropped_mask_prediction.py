from __future__ import annotations

from functools import cached_property
from typing import Sequence, Any

from cascadia_score_calculator.perception.bbox import BBox
from cascadia_score_calculator.perception.mask_prediction import MaskPrediction
from cascadia_score_calculator.utils.cartesian_utils import distance






class CroppedMaskPrediction:
    def __init__(self, bbox: BBox, mask_predictions: list[MaskPrediction]) -> None:
        self._bbox = bbox
        self._mask_predictions = mask_predictions

    @property
    def bbox(self) -> BBox:
        return self._bbox

    @property
    def mask_predictions(self) -> list[MaskPrediction]:
        return self._mask_predictions

    @cached_property
    def mask_predictions_original_image(self) -> list[MaskPrediction]:
        return [mask_prediction.map_to_original_image(self._bbox) for mask_prediction in self._mask_predictions]

    def with_label(self, labels: str | list[str]) -> CroppedMaskPrediction:
        if isinstance(labels, str):
            labels = [labels]

        return CroppedMaskPrediction(self._bbox, self.get_mask_predictions_with(labels))

    def get_mask_predictions_with(self, labels: str | Sequence[str]) -> list[MaskPrediction]:
        labels = _cast_tuple(labels)
        labels = [label.lower() for label in labels]
        return [mask_prediction for mask_prediction in self._mask_predictions if mask_prediction.label.lower() in labels]


    def get_mask_predictions_original_image_with(self, labels: str | Sequence[str]) -> list[MaskPrediction]:
        labels = _cast_tuple(labels)
        labels = [label.lower() for label in labels]
        return [mask_prediction for mask_prediction in self.mask_predictions_original_image if
                mask_prediction.label.lower() in labels]

    def get_center_most_mask_with(self, labels: str | Sequence[str]) -> MaskPrediction | None:
        labels = _cast_tuple(labels)
        mask_predictions = self.get_mask_predictions_with(labels)
        if not mask_predictions:
            return None
        return min(mask_predictions, key=lambda prediction: distance(prediction.center, (0.5, 0.5)))

    def get_center_most_mask_original_image_with(self, labels: str | Sequence[str]) -> MaskPrediction | None:
        labels = _cast_tuple(labels)
        center_most_mask = self.get_center_most_mask_with(labels)
        if center_most_mask is None:
            return None
        return center_most_mask.map_to_original_image(self._bbox)

    def with_predictions_within(self, prediction: MaskPrediction, iou_threshold: float = 0.15) -> CroppedMaskPrediction:
        assert 0 <= iou_threshold <= 1, f"iou_threshold must be between 0 and 1. Got {iou_threshold}."

        remaining_predictions = []
        for mask_prediction in self._mask_predictions:
            if (
                    prediction == mask_prediction
                    or prediction.contains(mask_prediction)
                    or prediction.intersection_over_union(mask_prediction) > iou_threshold
            ):
                remaining_predictions.append(mask_prediction)

        return CroppedMaskPrediction(self._bbox, remaining_predictions)

    def with_score_above(self, score: float) -> CroppedMaskPrediction:
        return CroppedMaskPrediction(self._bbox, [MaskPrediction(prediction.label, prediction.score, prediction.polygon) for prediction in self._mask_predictions if prediction.score >= score])


    def to_convex_hull(self, labels: str | Sequence[str] = None) -> CroppedMaskPrediction:
        labels = _cast_tuple(labels)
        if labels is None:
            labels = [label.lower() for label in labels]

        predictions = []
        for mask_prediction in self._mask_predictions:
            if mask_prediction.label.lower() in labels:
                predictions.append(mask_prediction.to_convex_hull())
            else:
                predictions.append(mask_prediction)

        return CroppedMaskPrediction(self._bbox, predictions)

    def to_dict(self) -> dict[str, Any]:
        return {
            "bbox": self.bbox.to_dict(),
            "mask_predictions": [mask_prediction.to_dict() for mask_prediction in self.mask_predictions]
        }

    @classmethod
    def from_dict(self, data: dict[str, Any]) -> CroppedMaskPrediction:
        return CroppedMaskPrediction(
            bbox=BBox.from_dict(data["bbox"]),
            mask_predictions=[MaskPrediction.from_dict(item) for item in data["maskPredictions"]]
        )




def _cast_tuple(v: str | Sequence[str]) -> tuple[str, ...]:
    if isinstance(v, str):
        return v,
    if isinstance(v, list):
        return tuple(v)

    return tuple(v)
