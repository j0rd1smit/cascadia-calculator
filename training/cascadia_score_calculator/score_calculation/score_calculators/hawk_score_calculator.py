from __future__ import annotations

from dataclasses import dataclass
from functools import cache

from cascadia_score_calculator.score_calculation.data_models.animal_group import AnimalGroup
from cascadia_score_calculator.score_calculation.data_models.board import Board
from cascadia_score_calculator.score_calculation.data_models.neighbor_direction import NeighborDirection
from cascadia_score_calculator.score_calculation.data_models.tile import Tile
from cascadia_score_calculator.score_calculation.data_models.token_type import TokenType


def hawk_score_calculator_a(board: Board) -> int:
    animal_groups = AnimalGroup.find_all_groups_for(board, TokenType.hawk)

    lone_hawks = [group for group in animal_groups if len(group.tiles) == 1]
    n_lonely_hawks = len(lone_hawks)

    if n_lonely_hawks == 1:
        return 2
    if n_lonely_hawks == 2:
        return 5
    if n_lonely_hawks == 3:
        return 8
    if n_lonely_hawks == 4:
        return 11
    if n_lonely_hawks == 5:
        return 14
    if n_lonely_hawks == 6:
        return 18
    if n_lonely_hawks == 7:
        return 22
    if n_lonely_hawks >= 8:
        return 26
    return 0


def hawk_score_calculator_b(board: Board) -> int:
    lone_hawks = {tile for group in AnimalGroup.find_all_groups_for(board, TokenType.hawk) if group.size == 1 for tile in group.tiles}
    hawks_in_sight = {hawk for line_of_sight in find_line_of_sights(board) for hawk in line_of_sight.hawks}

    n_hawks_with_line_of_sight = len(lone_hawks & hawks_in_sight)
    if n_hawks_with_line_of_sight == 2:
        return 5
    if n_hawks_with_line_of_sight == 3:
        return 9
    if n_hawks_with_line_of_sight == 4:
        return 12
    if n_hawks_with_line_of_sight == 5:
        return 16
    if n_hawks_with_line_of_sight == 6:
        return 20
    if n_hawks_with_line_of_sight == 7:
        return 24
    if n_hawks_with_line_of_sight >= 8:
        return 28
    return 0


def hawk_score_calculator_c(board: Board) -> int:
    return len(find_line_of_sights(board)) * 3


@dataclass(frozen=True)
class LineOfSight:
    hawks: tuple[Tile, Tile]
    tiles_between: tuple[Tile, ...]


def find_line_of_sights(board: Board) -> list[LineOfSight]:
    """Every pair of hawks that see each other, once. Hexes without a tile do not block the view."""
    line_of_sights = []
    for hawk in board.tiles:
        if hawk.token_type != TokenType.hawk:
            continue

        # The other three directions find the same lines from the other side.
        for direction in NeighborDirection.clockwise()[:3]:
            if board.get_neighbors(hawk).get(direction) is not None and board.get_neighbors(hawk)[direction].token_type == TokenType.hawk:
                continue

            tiles_between = []
            for tile in board.get_tiles_in_direction(hawk, direction):
                if tile.token_type == TokenType.hawk:
                    line_of_sights.append(LineOfSight((hawk, tile), tuple(tiles_between)))
                    break
                tiles_between.append(tile)

    return line_of_sights


def hawk_score_calculator_d(board: Board) -> int:
    # Each hawk is in one pair at most, so try every way to pick pairs and keep the best.
    line_of_sights = find_line_of_sights(board)

    @cache
    def best_score(index: int, used_hawks: frozenset[Tile]) -> int:
        if index == len(line_of_sights):
            return 0

        line_of_sight = line_of_sights[index]
        score = best_score(index + 1, used_hawks)
        if used_hawks.isdisjoint(line_of_sight.hawks):
            score = max(score, _get_line_of_sight_score_d(line_of_sight) + best_score(index + 1, used_hawks.union(line_of_sight.hawks)))
        return score

    return best_score(0, frozenset())


def _get_line_of_sight_score_d(line_of_sight: LineOfSight) -> int:
    animals = {tile.token_type for tile in line_of_sight.tiles_between if tile.token_type is not None}
    if len(animals) == 1:
        return 4
    if len(animals) == 2:
        return 7
    if len(animals) >= 3:
        return 9
    return 0
