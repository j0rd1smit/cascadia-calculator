from __future__ import annotations

from collections import Counter
from functools import cache
from typing import Iterable

from cascadia_score_calculator.score_calculation.data_models.animal_group import AnimalGroup
from cascadia_score_calculator.score_calculation.data_models.board import Board
from cascadia_score_calculator.score_calculation.data_models.tile import Tile
from cascadia_score_calculator.score_calculation.data_models.token_type import TokenType


def fox_score_calculator_a(board: Board) -> int:
    fox_tiles = [tile for tile in board.tiles if tile.token_type == TokenType.fox]

    return sum(_get_a_score_for_fox(board, tile) for tile in fox_tiles)


def _get_a_score_for_fox(board: Board, tile: Tile) -> int:
    unique_neighbor_types = set()
    for neighbor in board.get_neighbors(tile).values():
        if neighbor.token_type is not None:
            unique_neighbor_types.add(neighbor.token_type)

    return len(unique_neighbor_types)


def fox_score_calculator_b(board: Board) -> int:
    score = 0

    fox_tiles = [tile for tile in board.tiles if tile.token_type == TokenType.fox]
    for fox_tile in fox_tiles:
        neighbors = [neighbor for neighbor in board.get_neighbors(fox_tile).values() if neighbor.token_type is not None]
        non_fox_neighbors = [neighbor for neighbor in neighbors if neighbor.token_type != TokenType.fox]
        amount_of_surrounding_pairs = _count_unique_pairs(non_fox_neighbors)

        if amount_of_surrounding_pairs == 1:
            score += 3
        elif amount_of_surrounding_pairs == 2:
            score += 5
        elif amount_of_surrounding_pairs == 3:
            score += 7

    return score


def fox_score_calculator_c(board: Board) -> int:
    fox_tiles = [tile for tile in board.tiles if tile.token_type == TokenType.fox]

    return sum(_get_score_for_tile_c(board, tile) for tile in fox_tiles)


def _get_score_for_tile_c(board: Board, tile: Tile) -> int:
    neighbor_types = [neighbor.token_type for neighbor in board.get_neighbors(tile).values()]
    other_animals = [neighbor for neighbor in neighbor_types if neighbor not in (None, TokenType.fox)]

    how_many_of_each_type = Counter(other_animals)
    return max(how_many_of_each_type.values(), default=0)


def fox_score_calculator_d(board: Board) -> int:
    return sum(_best_pairs_score(board, group) for group in AnimalGroup.find_all_groups_for(board, TokenType.fox))


def _best_pairs_score(board: Board, group: AnimalGroup) -> int:
    # Each fox is in one pair at most, so try every way to pick pairs and keep the best.
    @cache
    def best_score(foxes: frozenset[Tile]) -> int:
        if len(foxes) < 2:
            return 0

        fox = min(foxes, key=lambda tile: tile.center)
        others = foxes - {fox}
        partners = [tile for tile in board.get_neighbors(fox).values() if tile in others]
        return max([best_score(others), *(_get_pair_score_d(board, fox, partner) + best_score(others - {partner}) for partner in partners)])

    return best_score(frozenset(group.tiles))


def _get_pair_score_d(board: Board, fox: Tile, partner: Tile) -> int:
    around = {*board.get_neighbors(fox).values(), *board.get_neighbors(partner).values()}
    others = [tile for tile in around if tile.token_type not in (None, TokenType.fox)]
    return (0, 5, 7, 9, 11)[_count_unique_pairs(others)]


def _count_unique_pairs(tiles: Iterable[Tile]) -> int:
    token_types = [tile.token_type for tile in tiles]
    amount_of_each_type = Counter(token_types)
    n_pairs = 0
    for amount in amount_of_each_type.values():
        if amount >= 2:
            n_pairs += 1

    return n_pairs
