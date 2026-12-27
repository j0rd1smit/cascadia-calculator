from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from PIL import Image
from ultralytics import YOLO

from cascadia_score_calculator.perception.mask_prediction import MaskPrediction
from cascadia_score_calculator.perception.model_utils import get_device


class ABCSegmentationModel(ABC):
    @abstractmethod
    def predict(
            self,
            image: Image.Image,
    ) -> list[MaskPrediction]:
        pass

    @abstractmethod
    def predict_batch(
            self,
            images: list[Image.Image],
    ) -> list[list[MaskPrediction]]:
        pass

    def __call__(self, image: Image.Image) -> list[MaskPrediction]:
        return self.predict(image)


class SegmentationModel(ABCSegmentationModel):
    def __init__(
            self,
            model: YOLO,
            iou_removal_threshold: float = 0.95,
    ) -> None:
        self.model = model
        self.iou_removal_threshold = iou_removal_threshold

    @classmethod
    def from_path(cls, model_path: str|Path, verbose: bool = False) -> SegmentationModel:
        model = YOLO(str(model_path), task="segment", verbose=verbose)
        return cls(model)

    def predict(
            self,
            image: Image.Image,
            verbose: bool = False,
    ) -> list[MaskPrediction]:
        prediction = self.model(image, device=get_device(), verbose=verbose)[0]

        predictions = MaskPrediction.from_ultralytics_result(prediction)
        predictions = self._remove_overlapping_masks(predictions)

        return predictions

    def predict_batch(
            self,
            images: list[Image.Image],
            verbose: bool = False,
    ) -> list[list[MaskPrediction]]:
        results = []
        predictions = self.model(images, device=get_device(), verbose=verbose)
        for prediction in predictions:
            mask_predictions = MaskPrediction.from_ultralytics_result(prediction)
            mask_predictions = self._remove_overlapping_masks(mask_predictions)
            results.append(mask_predictions)
        return results

    def _remove_overlapping_masks(self, predictions: list[MaskPrediction]) -> list[MaskPrediction]:
        high_iou_prediction_pairs = []

        for i in range(len(predictions)):
            prediction_i = predictions[i]
            is_tile_i = "tile" in prediction_i.label
            for j in range(i + 1, len(predictions)):
                is_tile_j = "tile" in predictions[j].label
                prediction_j = predictions[j]
                if not is_tile_i and not is_tile_j and prediction_i.intersection_over_union(prediction_j) > self.iou_removal_threshold:
                    high_iou_prediction_pairs.append((predictions[i], predictions[j]))

        for prediction1, prediction2 in high_iou_prediction_pairs:
            to_remove = prediction1 if prediction1.score < prediction2.score else prediction2
            keep = prediction1 if prediction1.score >= prediction2.score else prediction2
            print(f"Removing {to_remove.label} with score {to_remove.score} in favor of {keep.label} with score {keep.score} due to iou {to_remove.intersection_over_union(keep)}.")
            if to_remove in predictions:
                predictions.remove(to_remove)

        return predictions





class MultiSegmentationModel(ABCSegmentationModel):
    def __init__(
            self,
            models: list[ABCSegmentationModel],
    ) -> None:
        self.models = models

    @classmethod
    def from_paths(cls, model_paths: list[str|Path]) -> MultiSegmentationModel:
        models = [SegmentationModel.from_path(model_path) for model_path in model_paths]
        return cls(models)

    def predict(
            self,
            image: Image.Image,
    ) -> list[MaskPrediction]:
        predictions = []
        for model in self.models:
            predictions += model.predict(image)
        return predictions

    def predict_batch(
            self,
            images: list[Image.Image],
    ) -> list[list[MaskPrediction]]:
        results = [[] for _ in range(len(images))]
        for model in self.models:
            model_predictions = model.predict_batch(images)

            for i, predictions in enumerate(model_predictions):
                results[i] += predictions

        return results
