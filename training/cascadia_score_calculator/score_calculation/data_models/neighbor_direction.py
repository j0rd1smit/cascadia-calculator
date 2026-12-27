from __future__ import annotations

import enum


@enum.unique
class NeighborDirection(enum.Enum):
    NORTH_NORTH_EAST = "north_north_east"
    EAST = "east"
    SOUTH_SOUTH_EAST = "south_south_east"
    SOUTH_SOUTH_WEST = "south_south_west"
    WEST = "west"
    NORTH_NORTH_WEST = "north_north_west"

    @staticmethod
    def clockwise() -> list[NeighborDirection]:
        return [
            NeighborDirection.NORTH_NORTH_EAST,
            NeighborDirection.EAST,
            NeighborDirection.SOUTH_SOUTH_EAST,
            NeighborDirection.SOUTH_SOUTH_WEST,
            NeighborDirection.WEST,
            NeighborDirection.NORTH_NORTH_WEST,
        ]

    @property
    def side(self) -> int:
        return NeighborDirection.clockwise().index(self)

    def opposite(self) -> NeighborDirection:
        direction_opposites = {
            "north_north_east": "south_south_west",
            "east": "west",
            "south_south_east": "north_north_west",
            "south_south_west": "north_north_east",
            "west": "east",
            "north_north_west": "south_south_east",
        }
        return NeighborDirection(direction_opposites[self.value])

    def __str__(self):
        string_mapping = {
            "north_north_east": "NNE",
            "east": "E",
            "south_south_east": "SSE",
            "south_south_west": "SSW",
            "west": "W",
            "north_north_west": "NNW",
        }
        return string_mapping[self.value]

