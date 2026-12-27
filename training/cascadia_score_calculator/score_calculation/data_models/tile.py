from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property
from typing import Sequence

from shapely import Polygon

from cascadia_score_calculator.score_calculation.data_models.habitat import Habitat
from cascadia_score_calculator.score_calculation.data_models.token_type import TokenType
from cascadia_score_calculator.score_calculation.data_models.token import Token
from cascadia_score_calculator.utils.cartesian_utils import polygon_to_trucated_string


@dataclass(frozen=True, eq=True, unsafe_hash=True)
class Tile:
    polygon: tuple[tuple[float, float], ...]
    score: float
    token: Token | None
    habitats: Sequence[Habitat]

    def __post_init__(self) -> None:
        assert isinstance(self.polygon, tuple), f"Expected tuple, got {type(self.polygon)}"
        assert isinstance(self.habitats, tuple), f"Expected tuple, got {type(self.habitats)}"

    @property
    def token_type(self) -> TokenType | None:
        if self.token is not None:
            return self.token.token_type
        return None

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

    def __str__(self) -> str:
        return f"Tile(polygon={polygon_to_trucated_string(self.polygon)}, score={self.score}, token={self.token}, habitats={self.habitats})"
