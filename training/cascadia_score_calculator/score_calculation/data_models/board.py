from __future__ import annotations

import numpy as np
from shapely import Point

from cascadia_score_calculator.score_calculation.data_models.habitat_type import HabitatType
from cascadia_score_calculator.score_calculation.data_models.neighbor_direction import NeighborDirection
from cascadia_score_calculator.score_calculation.data_models.tile import Tile
from cascadia_score_calculator.score_calculation.data_models.tile_grid import GridPosition, TileGrid

# How far from the tile's centre to the middle of a side to look for the habitat. At the side itself masks are ragged.
_HABITAT_POINT = 0.8
# On a tile with two halves the point is 0.2 from the other half, which may not count when a mask is missing.
_MAX_HABITAT_DISTANCE = 0.15


class Board:
    """
    Tiles on a hex grid.

    Directions are relative to the grid, not to the photo: which of the six sides is called east is arbitrary.
    """

    def __init__(self, tiles: list[Tile]) -> None:
        self.tiles = tiles

        self._grid = TileGrid.from_polygons([tile.polygon for tile in tiles])
        self._index = {tile: i for i, tile in enumerate(tiles)}
        self._tile_at: dict[GridPosition, Tile] = {self._grid.positions[i]: tile for tile, i in self._index.items()}
        self._habitat_edges: dict[Tile, dict[NeighborDirection, HabitatType | None]] = {}

    def get_position(self, tile: Tile) -> GridPosition:
        return self._grid.positions[self._index[tile]]

    def get_neighbors(self, tile: Tile) -> dict[NeighborDirection, Tile]:
        position = self.get_position(tile)
        neighbors = {direction: self._tile_at.get(position.neighbor(direction.side)) for direction in NeighborDirection.clockwise()}
        return {direction: neighbor for direction, neighbor in neighbors.items() if neighbor is not None}

    def get_tiles_in_direction(self, tile: Tile, direction: NeighborDirection) -> list[Tile]:
        """All tiles in a straight line, nearest first. Skips hexes without a tile."""
        start = self.get_position(tile)
        # Two connected tiles are never further apart than the number of tiles.
        hexes = [start.neighbor(direction.side, steps) for steps in range(1, len(self.tiles))]
        return [self._tile_at[hex_] for hex_ in hexes if hex_ in self._tile_at]

    def get_habitat_edges_for(self, tile: Tile) -> dict[NeighborDirection, HabitatType | None]:
        """The habitat on every side that has a neighbour."""
        if tile not in self._habitat_edges:
            self._habitat_edges[tile] = self._find_habitat_edges_for(tile)
        return self._habitat_edges[tile]

    def _find_habitat_edges_for(self, tile: Tile) -> dict[NeighborDirection, HabitatType | None]:
        center = self._grid.centers[self._index[tile]]
        habitats = [(habitat.habitat_type, self._grid.flatten(habitat.polygon)) for habitat in tile.habitats]

        edges = {}
        for direction, neighbor in self.get_neighbors(tile).items():
            middle_of_side = (center + self._grid.centers[self._index[neighbor]]) / 2
            point = Point(center + _HABITAT_POINT * (middle_of_side - center))
            distances = [(polygon.distance(point), habitat_type) for habitat_type, polygon in habitats]
            distance, nearest = min(distances, key=lambda item: item[0], default=(np.inf, None))
            edges[direction] = nearest if distance <= _MAX_HABITAT_DISTANCE else None
        return edges
