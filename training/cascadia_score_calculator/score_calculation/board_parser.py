from __future__ import annotations

from shapely import Polygon

from cascadia_score_calculator.score_calculation.data_models.habitat_type import HabitatType
from cascadia_score_calculator.score_calculation.data_models.token_type import TokenType
from cascadia_score_calculator.perception.cropped_mask_prediction import CroppedMaskPrediction
from cascadia_score_calculator.perception.mask_prediction import MaskPrediction
from cascadia_score_calculator.score_calculation.data_models.board import Board
from cascadia_score_calculator.score_calculation.data_models.habitat import Habitat
from cascadia_score_calculator.score_calculation.data_models.tile import Tile
from cascadia_score_calculator.score_calculation.data_models.token import Token
from cascadia_score_calculator.utils.cartesian_utils import distance

# The habitat model was trained with a typo in this class name.
_LABEL_TO_HABITAT = {habitat.value: habitat for habitat in HabitatType} | {"prarie": HabitatType.PRAIRIE}


def parse_board(predictions: list[CroppedMaskPrediction], threshold: float = 0.5) -> Board:
    """Skips predictions without a usable tile mask."""
    tiles = []

    for prediction in predictions:
        prediction = prediction.with_score_above(threshold)
        prediction = CroppedMaskPrediction(prediction.bbox, [mask for mask in prediction.mask_predictions if _has_area(mask)])
        outlines = [mask.to_convex_hull() for mask in prediction.get_mask_predictions_with("tile")]
        if len(outlines) == 0:
            continue

        # The crop is centred on its own tile. Pieces of other tiles are near the edge.
        outline = min(outlines, key=lambda mask: distance(mask.center, (0.5, 0.5)))
        tile_prediction = outline.map_to_original_image(prediction.bbox).to_convex_hull()
        tiles.append(Tile(
            polygon=tile_prediction.polygon,
            score=tile_prediction.score,
            token=_extract_token(prediction),
            habitats=tuple(_extract_habits(prediction)),
        ))

    return Board(tiles)


def _has_area(prediction: MaskPrediction) -> bool:
    return len(prediction.polygon) >= 3 and Polygon(prediction.polygon).convex_hull.area > 0


def _extract_token(prediction: CroppedMaskPrediction) -> Token | None:
    masked_predictions = prediction.get_mask_predictions_original_image_with(tuple(TokenType.values()))

    if len(masked_predictions) == 0:
        return None

    masked_prediction = max(masked_predictions, key=lambda mp: mp.score)
    assert masked_prediction.label in TokenType.values(), f"Expected token type: {TokenType.values()}, got {masked_prediction.label}"
    token_type = TokenType(masked_prediction.label)

    return Token(
        polygon=masked_prediction.polygon,
        score=masked_prediction.score,
        token_type=token_type,
    )


def _extract_habits(prediction: CroppedMaskPrediction) -> list[Habitat]:
    return [
        Habitat(
            polygon=habitat_prediction.polygon,
            score=habitat_prediction.score,
            habitat_type=_LABEL_TO_HABITAT[habitat_prediction.label],
        )
        for habitat_prediction in prediction.get_mask_predictions_original_image_with(tuple(_LABEL_TO_HABITAT))
    ]
