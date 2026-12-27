from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property, cache
from pathlib import Path

from cascadia_score_calculator.perception.bbox import BBox
from cascadia_score_calculator.perception.mask_prediction import MaskPrediction
from cascadia_score_calculator.utils.cartesian_utils import clip, expand, normalize

from shapely import Polygon, GEOSException


@dataclass(eq=True, frozen=True, unsafe_hash=True)
class YoloSegmentationLabel:
    label: str
    polygon: tuple[tuple[float, float], ...]
    containment_fraction: float | None = None

    @cached_property
    def bbox(self) -> BBox:
        return BBox(label=self.label, xyxyn=_get_bbox(self.polygon), confidence=1)

    @classmethod
    def from_string(
            cls,
            label: str,
            labels: list[str],
            containment_fraction: float | None = None,
    ) -> YoloSegmentationLabel:
        class_idx, *polygon = label.split()
        class_idx = int(class_idx)
        label = labels[class_idx]
        coordinates = [float(x) for x in polygon]
        polygon = tuple((coordinates[i], coordinates[i + 1]) for i in range(0, len(coordinates), 2))

        return YoloSegmentationLabel(label, polygon, containment_fraction)

    @classmethod
    def from_file(
            cls,
            path: str | Path,
            labels: list[str],
            containment_fraction_path: str | Path | None = None,
    ) -> list[YoloSegmentationLabel]:
        try:
            with open(path) as f:
                lines = f.readlines()
            if containment_fraction_path is not None:
                with open(containment_fraction_path) as f:
                    containment_fractions = f.readlines()
                    containment_fractions = [float(x.strip()) for x in containment_fractions]

            results = []
            for idx, line in enumerate(lines):
                containment_fraction = containment_fractions[idx] if containment_fraction_path is not None else None
                label = cls.from_string(line.strip(), labels, containment_fraction)
                results.append(label)

            return results

        except Exception as e:
            print(f"Error reading file {path}: {e}")
            raise Exception(f"Error reading file {path}: {e}")

    def is_valid(self) -> bool:
        try:
            polygon = Polygon(self.polygon)
            bbox = self.bbox
            return polygon.is_valid and bbox.is_valid()
        except GEOSException:
            return False
        except ValueError:
            return False

    def crop(self, bbox: BBox) -> YoloSegmentationLabel:
        min_x, min_y, max_x, max_y = bbox.xyxyn

        new_polygon = [(normalize(x, min_x, max_x), normalize(y, min_y, max_y)) for x, y in self.polygon]
        new_polygon = [(clip(x, 0, 1), clip(y, 0, 1)) for x, y in new_polygon]

        idx = 0
        while idx < len(new_polygon):
            if new_polygon[idx] == new_polygon[(idx + 1) % len(new_polygon)]:
                new_polygon.pop(idx)
            else:
                idx += 1

        return YoloSegmentationLabel(self.label, tuple(new_polygon), containment_fraction=self.containment_fraction)

    def calc_containment_fraction(self, bbox: BBox) -> float:
        try:
            x1, y1, x2, y2 = bbox.xyxyn
            bbox_polygon = Polygon([(x1, y1), (x1, y2), (x2, y2), (x2, y1), (x1, y1)])

            intersection = Polygon(self.polygon).intersection(bbox_polygon)

            if Polygon(self.polygon).area <= 1e-5:
                return 0

            return intersection.area / Polygon(self.polygon).area
        except GEOSException:
            return 0

    def is_inside(self, bbox: BBox) -> bool:
        min_x, min_y, max_x, max_y = bbox.xyxyn
        bbox_polygon = Polygon([(min_x, min_y), (min_x, max_y), (max_x, max_y), (max_x, min_y)])

        return bbox_polygon.overlaps(Polygon(self.polygon)) or bbox_polygon.contains(
            Polygon(self.polygon)) or bbox_polygon.intersects(Polygon(self.polygon))

    def is_fully_inside(self, bbox: BBox) -> bool:
        min_x, min_y, max_x, max_y = bbox.xyxyn
        bbox_polygon = Polygon([(min_x, min_y), (min_x, max_y), (max_x, max_y), (max_x, min_y)])

        return bbox_polygon.contains(Polygon(self.polygon))

    def expand_polygon(self, n_expandions: int) -> YoloSegmentationLabel:
        new_polygon = self.polygon
        for _ in range(n_expandions):
            new_polygon = expand(new_polygon)
        return YoloSegmentationLabel(self.label, new_polygon, containment_fraction=self.containment_fraction)

    def area(self) -> float:
        if len(self.polygon) < 3:
            return 0

        return Polygon(self.polygon).area

    def size_is_large_x_percentage_of_image(self, x: float) -> bool:
        bbox_area = 1
        return self.area() / bbox_area > x

    def to_yolo_string(self, label_names: list[str]) -> str:
        label_idx = label_names.index(self.label)
        polygon = [f"{x} {y}" for x, y in self.polygon]
        return f"{label_idx} {' '.join(polygon)}"

    @cache
    def to_mask_prediction(self) -> MaskPrediction:
        _polygon = tuple((x, y) for x, y in self.polygon)
        return MaskPrediction(label=self.label, score=1, polygon=_polygon)

    def intersection_over_union(self, other_mask_prediction: MaskPrediction) -> float:
        mask_prediction = self.to_mask_prediction()
        return mask_prediction.intersection_over_union(other_mask_prediction)



def _get_bbox(polygon: tuple[tuple[int | float, int | float], ...]) -> tuple[int, int, int, int]:
    _polygon = Polygon(polygon)

    bbox_coords = list(_polygon.envelope.exterior.coords)
    min_x = min(bbox_coords, key=lambda x: x[0])[0]
    min_y = min(bbox_coords, key=lambda x: x[1])[1]
    max_x = max(bbox_coords, key=lambda x: x[0])[0]
    max_y = max(bbox_coords, key=lambda x: x[1])[1]

    return min_x, min_y, max_x, max_y
