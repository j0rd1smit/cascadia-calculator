from __future__ import annotations

from cascadia_score_calculator.score_calculation.data_models.board import Board
from cascadia_score_calculator.score_calculation.data_models.habitat_type import HabitatType
from cascadia_score_calculator.score_calculation.data_models.tile import Tile


def habitat_size_calculator_for(board: Board, habitat_type: HabitatType) -> int:
    corridors = _find_corridors(board, habitat_type)
    return max((len(corridor) for corridor in corridors), default=0)


def _find_corridors(board: Board, habitat_type: HabitatType) -> list[set[Tile]]:
    corridors: list[set[Tile]] = []
    visited: set[Tile] = set()

    for start in board.tiles:
        has_habitat = any(habitat.habitat_type == habitat_type for habitat in start.habitats)
        if start in visited or not has_habitat:
            continue

        corridor = {start}
        queue = [start]
        while queue:
            for neighbor in _get_connected_neighbors(board, queue.pop(), habitat_type):
                if neighbor not in corridor:
                    corridor.add(neighbor)
                    queue.append(neighbor)

        visited |= corridor
        corridors.append(corridor)

    return corridors


def _get_connected_neighbors(board: Board, tile: Tile, habitat_type: HabitatType) -> list[Tile]:
    edges = board.get_habitat_edges_for(tile)
    return [
        neighbor
        for direction, neighbor in board.get_neighbors(tile).items()
        if edges[direction] == habitat_type and board.get_habitat_edges_for(neighbor)[direction.opposite()] == habitat_type
    ]
