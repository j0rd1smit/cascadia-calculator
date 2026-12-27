from __future__ import annotations

from typing import Any

from cascadia_score_calculator.perception.cropped_mask_prediction import CroppedMaskPrediction
from cascadia_score_calculator.score_calculation.board_parser import parse_board
from cascadia_score_calculator.score_calculation.data_models.habitat_type import HabitatType
from cascadia_score_calculator.score_calculation.score_calculators.bear_score_calculator import (
    bear_score_calculator_a,
    bear_score_calculator_b,
    bear_score_calculator_c,
    bear_score_calculator_d,
)
from cascadia_score_calculator.score_calculation.score_calculators.fox_score_calculator import (
    fox_score_calculator_a,
    fox_score_calculator_b,
    fox_score_calculator_c,
    fox_score_calculator_d,
)
from cascadia_score_calculator.score_calculation.score_calculators.habitat_size_calculator import habitat_size_calculator_for
from cascadia_score_calculator.score_calculation.score_calculators.hawk_score_calculator import (
    hawk_score_calculator_a,
    hawk_score_calculator_b,
    hawk_score_calculator_c,
    hawk_score_calculator_d,
)
from cascadia_score_calculator.score_calculation.score_calculators.salmon_score_calculators import (
    salmon_score_calculator_a,
    salmon_score_calculator_b,
    salmon_score_calculator_c,
    salmon_score_calculator_d,
)
from cascadia_score_calculator.score_calculation.score_calculators.wapiti_score_calculator import (
    wapiti_score_calculator_a,
    wapiti_score_calculator_b,
    wapiti_score_calculator_c,
    wapiti_score_calculator_d,
)


def score_board(cropped_mask_predictions: list[CroppedMaskPrediction]) -> dict[str, Any]:
    """The score of every habitat and every scoring card, in the shape the frontend uses."""
    board = parse_board(cropped_mask_predictions)

    return {
        "habitats": {
            "forest": habitat_size_calculator_for(board, HabitatType.FOREST),
            "mountain": habitat_size_calculator_for(board, HabitatType.MOUNTAIN),
            "prairie": habitat_size_calculator_for(board, HabitatType.PRAIRIE),
            "river": habitat_size_calculator_for(board, HabitatType.RIVER),
            "wetland": habitat_size_calculator_for(board, HabitatType.WETLAND),
        },
        "animal": {
            "A": {
                "bear": bear_score_calculator_a(board),
                "fox": fox_score_calculator_a(board),
                "hawk": hawk_score_calculator_a(board),
                "salmon": salmon_score_calculator_a(board),
                "wapiti": wapiti_score_calculator_a(board),
            },
            "B": {
                "bear": bear_score_calculator_b(board),
                "fox": fox_score_calculator_b(board),
                "hawk": hawk_score_calculator_b(board),
                "salmon": salmon_score_calculator_b(board),
                "wapiti": wapiti_score_calculator_b(board),
            },
            "C": {
                "bear": bear_score_calculator_c(board),
                "fox": fox_score_calculator_c(board),
                "hawk": hawk_score_calculator_c(board),
                "salmon": salmon_score_calculator_c(board),
                "wapiti": wapiti_score_calculator_c(board),
            },
            "D": {
                "bear": bear_score_calculator_d(board),
                "fox": fox_score_calculator_d(board),
                "hawk": hawk_score_calculator_d(board),
                "salmon": salmon_score_calculator_d(board),
                "wapiti": wapiti_score_calculator_d(board),
            },
        },
        "natureTokenPoints": 0,
        "landmarkPoints": 0,
    }
