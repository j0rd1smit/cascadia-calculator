from __future__ import annotations

from cascadia_score_calculator.score_calculation.data_models.animal_group import AnimalGroup
from cascadia_score_calculator.score_calculation.data_models.board import Board
from cascadia_score_calculator.score_calculation.data_models.token_type import TokenType


def bear_score_calculator_a(board: Board) -> int:
    groups = AnimalGroup.find_all_groups_for(board, TokenType.bear)
    groups_of_size_2 = [group for group in groups if group.size == 2]
    n_groups_of_size_2 = len(groups_of_size_2)

    if n_groups_of_size_2 == 1:
        return 4

    if n_groups_of_size_2 == 2:
        return 11

    if n_groups_of_size_2 == 3:
        return 19

    if n_groups_of_size_2 >= 4:
        return 27

    return 0


def bear_score_calculator_b(board: Board) -> int:
    groups = AnimalGroup.find_all_groups_for(board, TokenType.bear)
    groups_of_size_3 = [group for group in groups if group.size == 3]
    n_groups_of_size_3 = len(groups_of_size_3)

    return n_groups_of_size_3 * 10


def bear_score_calculator_c(board: Board) -> int:
    bear_groups = AnimalGroup.find_all_groups_for(board, TokenType.bear)
    return sum(_get_c_score_for_group(group) for group in bear_groups) + _get_c_bonus_score(bear_groups)


def _get_c_score_for_group(group: AnimalGroup) -> int:
    if group.size == 1:
        return 2

    if group.size == 2:
        return 5

    if group.size == 3:
        return 8

    return 0


def _get_c_bonus_score(groups: list[AnimalGroup]) -> int:
    has_all_sizes = {1, 2, 3} <= {group.size for group in groups}
    return 3 if has_all_sizes else 0


def bear_score_calculator_d(board: Board) -> int:
    bear_groups = AnimalGroup.find_all_groups_for(board, TokenType.bear)
    return sum(_get_d_score_for_group(group) for group in bear_groups)


def _get_d_score_for_group(group: AnimalGroup) -> int:
    if group.size == 2:
        return 5

    if group.size == 3:
        return 8

    if group.size == 4:
        return 13

    return 0
