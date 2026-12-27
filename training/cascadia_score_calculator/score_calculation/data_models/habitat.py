from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property

from shapely import Polygon

from cascadia_score_calculator.score_calculation.data_models.habitat_type import HabitatType
from cascadia_score_calculator.utils.cartesian_utils import polygon_to_trucated_string


@dataclass(frozen=True, eq=True)
class Habitat:
    polygon: tuple[tuple[float, float], ...]
    habitat_type: HabitatType
    score: float

    def __post_init__(self):
        assert isinstance(self.polygon, tuple), f"Expected tuple, got {type(self.polygon)}"
        for point in self.polygon:
            assert isinstance(point, tuple), f"Expected tuple, got {type(point)}"
            assert len(point) == 2, f"Expected tuple of length 2, got {point}"

    @cached_property
    def center(self) -> tuple[float, float]:
        center = Polygon(self.polygon).centroid
        return center.x, center.y

    @property
    def x(self) -> float:
        return self.center[0]

    @property
    def y(self) -> float:
        return self.center[1]

    def __repr__(self):
        return f"Habitat(polygon={polygon_to_trucated_string(self.polygon)}, habitat_type={self.habitat_type}, score={self.score})"

    def __str__(self) -> str:
        return f"Habitat(polygon={polygon_to_trucated_string(self.polygon)}, habitat_type={self.habitat_type}, score={self.score})"
