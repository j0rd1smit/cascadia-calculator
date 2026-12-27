from __future__ import annotations

from pathlib import Path

from PIL import Image
from ultralytics import YOLO

from cascadia_score_calculator.perception.bbox import BBox
from cascadia_score_calculator.perception.model_utils import get_device


class Cropper:
    def __init__(
            self,
            model: YOLO,
    ) -> None:
        self.model = model

    @classmethod
    def from_path(
            cls,
            model_path: str | Path
    ) -> Cropper:
        model = YOLO(str(model_path), task="detect", verbose=False)
        return cls(model)


    def __call__(
            self,
            image: Image,
            labels: list[str],
            margin: float = 0.0,
            verbose: bool = False,
    ) -> list[BBox]:
        assert isinstance(labels, list), f"Labels should be a list of strings but is {type(labels)}"
        labels = [label.lower() for label in labels]

        predictions = self.model(image, verbose=verbose, device=get_device())
        prediction = predictions[0]
        predicted_labels = [prediction.names[idx] for idx in prediction.boxes.cls.tolist()]
        confidences = prediction.boxes.conf.tolist()

        boxes = []
        for box, label, confidence in zip(prediction.boxes, predicted_labels, confidences):
            if label.lower() not in labels:
                continue

            x1, y1, x2, y2 = box.xyxyn[0].tolist()
            bbox = BBox(label, (x1, y1, x2, y2), confidence)
            if abs(margin) > 0:
                bbox = bbox.with_margin(margin)

            boxes.append(bbox)

        return boxes

