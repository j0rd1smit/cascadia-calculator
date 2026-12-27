from __future__ import annotations

from dataclasses import dataclass

from cascadia_score_calculator.score_calculation.data_models.board import Board
from cascadia_score_calculator.score_calculation.data_models.tile import Tile
from cascadia_score_calculator.score_calculation.data_models.token_type import TokenType


@dataclass
class AnimalGroup:
    token_type: TokenType
    # In the order they were found. A set of tiles has a different order in every process.
    tiles: list[Tile]

    @property
    def size(self) -> int:
        return len(self.tiles)

    @staticmethod
    def find_all_groups_for(board: Board, token_type: TokenType) -> list[AnimalGroup]:
        visted: set[Tile] = set()
        groups: list[list[Tile]] = []
        current_group: list[Tile] = []
        neighbors_queue = []

        for tile in board.tiles:
            if tile not in visted and tile.token_type == token_type:
                neighbors_queue.append(tile)
                while neighbors_queue:
                    current_tile = neighbors_queue.pop()
                    if current_tile in visted:
                        continue

                    current_group.append(current_tile)
                    visted.add(current_tile)

                    for neighbor in board.get_neighbors(current_tile).values():
                        if neighbor.token_type == token_type:
                            neighbors_queue.append(neighbor)

                groups.append(current_group)
                current_group = []

        return [AnimalGroup(token_type=token_type, tiles=group) for group in groups]

    def get_neighbors_with_tokens(self, board: Board) -> set[Tile]:
        neighbors = set()
        for tile in self.tiles:
            for neighbor in board.get_neighbors(tile).values():
                if neighbor.token_type is not None:
                    neighbors.add(neighbor)
        return neighbors

