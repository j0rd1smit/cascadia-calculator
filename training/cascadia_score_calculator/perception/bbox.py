from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from PIL import Image

try:
    from ultralytics.engine.results import Results
except ImportError:
    pass

from cascadia_score_calculator.utils.cartesian_utils import clip


@dataclass(unsafe_hash=True, frozen=True)
class BBox:
    label: str
    xyxyn: tuple[float, float, float, float]
    confidence: float

    def __post_init__(self):
        if not all(0.0 <= value <= 1.0 for value in self.xyxyn):
            raise ValueError(f"All values in 'xyxyn' must be between 0 and 1. Got {self.xyxyn}.")

        if not isinstance(self.xyxyn, tuple):
            raise ValueError(f"'xyxyn' must be a tuple but is {type(self.xyxyn)}.")

    def is_valid(self) -> bool:
        x1, y1, x2, y2 = self.xyxyn
        w = x2 - x1
        h = y2 - y1
        return (
                x1 < x2
                and y1 < y2
                and 0 <= x1 <= 1
                and 0 <= x2 <= 1
                and 0 <= y1 <= 1
                and 0 <= y2 <= 1
                and w > 0
                and h > 0
        )

    def center(self) -> tuple[float, float]:
        x1, y1, x2, y2 = self.xyxyn
        return (x1 + x2) / 2, (y1 + y2) / 2

    def with_margin(self, margin: float) -> BBox:
        x1, y1, x2, y2 = self.xyxyn
        x1 = clip(x1 - (x2 - x1) * (margin) / 2, 0, 1)
        x2 = clip(x2 + (x2 - x1) * (margin) / 2, 0, 1)
        y1 = clip(y1 - (y2 - y1) * (margin) / 2, 0, 1)
        y2 = clip(y2 + (y2 - y1) * (margin) / 2, 0, 1)

        return BBox(self.label, (x1, y1, x2, y2), self.confidence)

    def crop(self, image: Image.Image) -> Image.Image:
        x1, y1, x2, y2 = self.xyxyn

        x1 = clip(x1, 0, 1) * image.width
        y1 = clip(y1, 0, 1) * image.height
        x2 = clip(x2, 0, 1) * image.width
        y2 = clip(y2, 0, 1) * image.height
        return image.crop((x1, y1, x2, y2))

    def iou(self, other: BBox) -> float:
        x1, y1, x2, y2 = self.xyxyn
        x1_other, y1_other, x2_other, y2_other = other.xyxyn

        x1_intersection = max(x1, x1_other)
        y1_intersection = max(y1, y1_other)
        x2_intersection = min(x2, x2_other)
        y2_intersection = min(y2, y2_other)

        intersection = max(0, x2_intersection - x1_intersection) * max(0, y2_intersection - y1_intersection)

        area_self = (x2 - x1) * (y2 - y1)
        area_other = (x2_other - x1_other) * (y2_other - y1_other)
        union = area_self + area_other - intersection

        return intersection / union

    @property
    def xywh(self) -> tuple[float, float, float, float]:
        x1, y1, x2, y2 = self.xyxyn
        return x1, y1, x2 - x1, y2 - y1

    @classmethod
    def from_ultralytics_result(cls, result: Results) -> list[BBox]:
        predicted_labels = [result.names[int(class_idx)] for class_idx in result.boxes.cls.tolist()]
        xyxyns = result.boxes.xyxyn.tolist()
        scores = result.boxes.conf.tolist()

        bboxes = []
        for label, xyxyn, score in zip(predicted_labels, xyxyns, scores):
            bboxes.append(cls(label, tuple(xyxyn), score))

        return bboxes

    def to_dict(self) -> dict[str, Any]:
        return {
            "label": self.label,
            "xyxyn": self.xyxyn,
            "confidence": self.confidence,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> BBox:
        return cls(
            label=data["label"],
            confidence=data["confidence"],
            xyxyn=tuple(data["xyxyn"]),
        )
