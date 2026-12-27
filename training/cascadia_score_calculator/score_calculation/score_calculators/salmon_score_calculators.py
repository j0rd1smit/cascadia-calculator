from __future__ import annotations

from cascadia_score_calculator.score_calculation.data_models.animal_group import AnimalGroup
from cascadia_score_calculator.score_calculation.data_models.board import Board
from cascadia_score_calculator.score_calculation.data_models.token_type import TokenType


def salmon_score_calculator_a(board: Board) -> int:
    score = 0

    groups = _get_straight_line_salmon_group(board)
    for group in groups:
        score += _get_a_score_for_group(group)

    return score


def salmon_score_calculator_b(board: Board) -> int:
    score = 0

    groups = _get_straight_line_salmon_group(board)
    for group in groups:
        score += _get_b_score_for_group(group)

    return score


def salmon_score_calculator_c(board: Board) -> int:
    score = 0

    groups = _get_straight_line_salmon_group(board)
    for group in groups:
        score += _get_c_score_for_group(group)

    return score


def salmon_score_calculator_d(board: Board) -> int:
    score = 0

    groups = _get_straight_line_salmon_group(board)
    for group in groups:
        if group.size >= 3:
            salmon_tiles = group.tiles
            neighbor_tiles = group.get_neighbors_with_tokens(board)

            countable_tiles = set(salmon_tiles).union(neighbor_tiles)
            score += len(countable_tiles)

    return score



def _get_straight_line_salmon_group(board: Board) -> list[AnimalGroup]:
    groups = AnimalGroup.find_all_groups_for(board, TokenType.salmon)

    return [group for group in groups if not contains_loop(board, group)]


def contains_loop(board: Board, group: AnimalGroup) -> bool:
    for tile in group.tiles:
        neighbor_of_same_type = [neighbor for neighbor in board.get_neighbors(tile).values() if
                                 neighbor.token_type == group.token_type]
        n_neighbor_of_same_type = len(neighbor_of_same_type)

        if n_neighbor_of_same_type > 2:
            return True

    return False


def _get_a_score_for_group(group: AnimalGroup) -> int:
    if group.size == 1:
        return 2

    if group.size == 2:
        return 5

    if group.size == 3:
        return 8

    if group.size == 4:
        return 12

    if group.size == 5:
        return 16

    if group.size == 6:
        return 20

    if group.size >= 7:
        return 25

    return 0


def _get_b_score_for_group(group: AnimalGroup) -> int:
    if group.size == 1:
        return 2

    if group.size == 2:
        return 4

    if group.size == 3:
        return 9

    if group.size == 4:
        return 11

    if group.size >= 5:
        return 17

    return 0


def _get_c_score_for_group(group: AnimalGroup) -> int:
    if group.size == 3:
        return 10

    if group.size == 4:
        return 12

    if group.size >= 5:
        return 15

    return 0
