from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import shapely
from shapely import Polygon
try:
    from ultralytics.engine.results import Results
except ImportError:
    pass

from cascadia_score_calculator.perception.bbox import BBox
from cascadia_score_calculator.utils.cartesian_utils import normalize, douglas_peucker


@dataclass(eq=True, frozen=True, unsafe_hash=True)
class MaskPrediction:
    label: str
    score: float
    polygon: tuple[tuple[float, float], ...]

    def __post_init__(self):
        if not all(0.0 <= x <= 1.0 and 0.0 <= y <= 1.0 for x, y in self.polygon):
            raise ValueError(f"All values in 'polygon' must be between 0 and 1. Got {self.polygon}.")

        if not isinstance(self.polygon, tuple):
            raise ValueError(f"'polygon' must be a tuple but is {type(self.polygon)}.")

        for point in self.polygon:
            if not isinstance(point, tuple):
                raise ValueError(f"All points in 'polygon' must be tuples but got {point} of type {type(point)}.")

            if len(point) != 2:
                raise ValueError(f"All points in 'polygon' must be tuples of length 2 but got {point}.")

            if not all(isinstance(coord, (int, float)) for coord in point):
                raise ValueError(f"All points in 'polygon' must be tuples of numbers but got {point}.")

    @property
    def center(self) -> tuple[float, float]:
        _polygon = Polygon(self.polygon)
        return _polygon.centroid.x, _polygon.centroid.y

    @classmethod
    def from_ultralytics_result(cls, result: Results) -> list[MaskPrediction]:
        if result.masks is None:
            return []

        predicted_labels = [result.names[int(class_idx)] for class_idx in result.boxes.cls.tolist()]
        scores = result.boxes.conf.tolist()

        polygons = []
        for polygon in result.masks.xyn:
            polygon = polygon.tolist()
            polygon = tuple((x, y) for x, y in polygon)
            polygons.append(polygon)

        predictions = [MaskPrediction(label, score, polygon) for label, score, polygon in
                       zip(predicted_labels, scores, polygons)]

        predictions = [prediction for prediction in predictions if prediction.is_valid()]
        return predictions

    def contains(self, other: MaskPrediction) -> bool:
        try:
            _polygon = Polygon(self.polygon)
            return _polygon.contains(Polygon(other.polygon))
        except shapely.errors.GEOSException:
            return False

    def renormalize(self, width: float, height: float) -> MaskPrediction:
        return MaskPrediction(self.label, self.score,
                              tuple((normalize(x * width, 0, 1), normalize(y * height, 0, 1)) for x, y in self.polygon))

    def add_offset(self, x_offset: float, y_offset: float) -> MaskPrediction:
        return MaskPrediction(self.label, self.score, tuple((x + x_offset, y + y_offset) for x, y in self.polygon))

    def map_to_original_image(self, bbox: BBox) -> MaskPrediction:
        x_offset, y_offset, width, height = bbox.xywh
        return self.renormalize(width, height).add_offset(x_offset, y_offset)

    def intersection_over_union(self, other: MaskPrediction) -> float:
        try:
            union = Polygon(self.polygon).union(Polygon(other.polygon)).area
            if union == 0:
                return 0

            return Polygon(self.polygon).intersection(Polygon(other.polygon)).area / union
        except shapely.errors.GEOSException:
            return 0

    def to_downsampled(self, eps: float = 0.0005) -> MaskPrediction:
        if len(self.polygon) < 5:
            return self

        polygon = douglas_peucker(self.polygon, eps)
        return MaskPrediction(self.label, self.score, tuple(polygon))

    def is_valid(self) -> bool:
        try:
            ploygon = Polygon(self.polygon)
            center = ploygon.centroid
            return center.is_valid and not center.is_empty and center.x >= 0 and center.x <= 1 and center.y >= 0 and center.y <= 1

        except Exception as e:
            return False

    def to_convex_hull(self) -> MaskPrediction:
        return MaskPrediction(self.label, self.score, tuple(Polygon(self.polygon).convex_hull.exterior.coords))

    def to_dict(self) -> dict[str, Any]:
        return {
            "label": self.label,
            "score": self.score,
            "polygon": self.polygon,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> MaskPrediction:
        return cls(
            score=data["score"],
            polygon=tuple((x, y) for x, y in data["polygon"]),
            label=data["label"].lower(),
        )