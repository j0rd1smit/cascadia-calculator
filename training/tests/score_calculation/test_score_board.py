from __future__ import annotations

from typing import Any

import pytest

from cascadia_score_calculator.perception.cropped_mask_prediction import CroppedMaskPrediction
from cascadia_score_calculator.perception.mask_prediction import MaskPrediction
from cascadia_score_calculator.score_calculation.score_board import score_board
from tests.helpers import get_card_score, load_labelled_boards, load_rule_cases, make_predictions


@pytest.mark.parametrize("case", [pytest.param(case, id=f"{case['card']}: {case['name']}") for case in load_rule_cases()])
def test_score_board_follows_the_printed_card(case: dict[str, Any]) -> None:
    # arrange
    predictions = make_predictions(case.get("tokens"), case.get("empty", ()), case.get("habitats"), case.get("sides"))

    # act
    scores = score_board(predictions)

    # assert
    assert get_card_score(scores, case["card"]) == case["expected"]


@pytest.mark.parametrize("angle", range(0, 360, 15))
@pytest.mark.parametrize("stretch", [0.5, 1, 1.78], ids=["tall photo", "square photo", "wide photo"])
def test_score_board_is_the_same_for_every_photo_of_a_board(angle: int, stretch: float) -> None:
    # arrange
    board = {
        "tokens": {"bear": [[0, 0], [1, 0]], "hawk": [[3, 0], [0, 3]], "fox": [[1, 1]], "wapiti": [[2, 0], [0, 1], [0, 2]]},
        "empty": [[1, 2], [2, 1]],
        "sides": {"0,0": ["river"] * 3 + ["forest"] * 3, "1,0": ["river"] * 6, "0,1": ["river"] * 6, "1,1": ["forest"] * 6},
    }
    expected = score_board(make_predictions(**board))

    # act
    scores = score_board(make_predictions(**board, angle=angle, stretch=stretch))

    # assert
    assert scores == expected


@pytest.mark.parametrize("angle", range(0, 60, 10))
def test_score_board_keeps_a_board_together_on_a_steep_photo(angle: int) -> None:
    # arrange
    hexes = [[q, r] for q in range(-2, 3) for r in range(-2, 3) if abs(q + r) <= 2]
    predictions = make_predictions(habitats={"forest": hexes}, angle=angle, tilt=50)

    # act
    scores = score_board(predictions)

    # assert
    assert scores["habitats"]["forest"] == 19


def test_score_board_does_not_fill_a_missing_habitat_with_the_other_half() -> None:
    # arrange
    half_forest = ["forest"] * 3 + ["river"] * 3
    board = make_predictions(habitats={"forest": [[-1, 0], [0, -1], [1, -1]]}, sides={"0,0": half_forest})
    without_river = [CroppedMaskPrediction(item.bbox, [mask for mask in item.mask_predictions if mask.label != "river"]) for item in board]

    # act
    scores = score_board(without_river)

    # assert
    assert scores["habitats"]["forest"] == 3


def test_score_board_uses_the_token_with_the_highest_score() -> None:
    # arrange
    bear = make_predictions({"bear": [[0, 0]]})[0]
    (outline,) = bear.get_mask_predictions_with("bear")
    unsure = [MaskPrediction("fox", 0.6, outline.polygon), *bear.mask_predictions, MaskPrediction("hawk", 0.7, outline.polygon)]

    # act
    scores = score_board([CroppedMaskPrediction(bear.bbox, unsure)])

    # assert
    assert scores == score_board([bear])


def test_score_board_ignores_a_sure_token_without_area() -> None:
    # arrange
    bear = make_predictions({"bear": [[0, 0]]})[0]
    line = MaskPrediction("fox", 0.99, ((0.4, 0.4), (0.6, 0.6), (0.5, 0.5)))

    # act
    scores = score_board([CroppedMaskPrediction(bear.bbox, [line, *bear.mask_predictions])])

    # assert
    assert scores == score_board([bear])


def test_score_board_uses_the_tile_in_the_middle_of_the_crop() -> None:
    # arrange
    board = make_predictions({"bear": [[0, 0], [1, 0]]})
    piece_of_other_tile = MaskPrediction("tile", 0.95, ((0.0, 0.0), (0.1, 0.0), (0.0, 0.1)))
    with_piece = CroppedMaskPrediction(board[0].bbox, [piece_of_other_tile, *board[0].mask_predictions])

    # act
    scores = score_board([with_piece, board[1]])

    # assert
    assert scores == score_board(board)


def test_score_board_reads_the_misspelled_prairie_of_the_habitat_model() -> None:
    # arrange
    board = make_predictions(habitats={"prarie": [[0, 0], [1, 0]]})

    # act
    scores = score_board(board)

    # assert
    assert scores["habitats"]["prairie"] == 2


def test_score_board_without_tiles_is_zero() -> None:
    # act
    scores = score_board([])

    # assert
    assert {score for animals in scores["animal"].values() for score in animals.values()} == {0}
    assert set(scores["habitats"].values()) == {0}


@pytest.mark.parametrize(("predictions", "expected"), load_labelled_boards().values(), ids=load_labelled_boards().keys())
def test_score_board_matches_the_scores_counted_by_hand(predictions: list[CroppedMaskPrediction], expected: dict[str, int]) -> None:
    # act
    scores = score_board(predictions)

    # assert
    assert {card: get_card_score(scores, card) for card in expected} == expected


def test_score_board_skips_a_prediction_without_a_tile() -> None:
    # arrange
    board = make_predictions({"bear": [[0, 0], [1, 0]]})
    without_tile = CroppedMaskPrediction(board[0].bbox, board[0].get_mask_predictions_with("bear"))

    # act
    scores = score_board([without_tile, *board])

    # assert
    assert scores == score_board(board)


@pytest.mark.parametrize("outline", [(), ((0.4, 0.4), (0.6, 0.6)), ((0.5, 0.5),) * 4], ids=["empty", "line", "point"])
def test_score_board_skips_a_tile_without_area(outline: tuple[tuple[float, float], ...]) -> None:
    # arrange
    board = make_predictions({"bear": [[0, 0], [1, 0]]})
    without_area = CroppedMaskPrediction(board[0].bbox, [MaskPrediction("tile", 0.9, outline), *board[0].get_mask_predictions_with("bear")])

    # act
    scores = score_board([without_area, *board])

    # assert
    assert scores == score_board(board)
