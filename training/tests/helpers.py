from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Mapping, Sequence

from cascadia_score_calculator.perception.bbox import BBox
from cascadia_score_calculator.perception.cropped_mask_prediction import CroppedMaskPrediction
from cascadia_score_calculator.perception.mask_prediction import MaskPrediction

FIXTURES = Path(__file__).parent.parent.parent / "fixtures"

Hex = tuple[int, int]
Point = tuple[float, float]


def make_predictions(
        tokens: Mapping[str, Sequence[Sequence[int]]] | None = None,
        empty: Sequence[Sequence[int]] = (),
        habitats: Mapping[str, Sequence[Sequence[int]]] | None = None,
        sides: Mapping[str, Sequence[str]] | None = None,
        *,
        angle: float = 10,
        stretch: float = 1,
        tilt: float = 0,
) -> list[CroppedMaskPrediction]:
    """What the models would find on a photo of this board. The arguments are explained in fixtures/rule_cases.json.

    `tilt` is the camera angle from straight down, 5 tile widths from hex (0, 0).
    """
    token_at = {(q, r): token for token, hexes in (tokens or {}).items() for q, r in hexes}
    sides_at = {(q, r): (habitat,) * 6 for habitat, hexes in (habitats or {}).items() for q, r in hexes}
    sides_at |= {_parse_hex(key): tuple(value) for key, value in (sides or {}).items()}
    hexes = list(dict.fromkeys([*token_at, *sides_at, *((q, r) for q, r in empty)]))

    return [_make_tile(hex_, token_at.get(hex_), sides_at.get(hex_, ()), angle, stretch, tilt) for hex_ in hexes]


def get_card_score(scores: Mapping[str, Any], card: str) -> int:
    """`card` is an animal and a letter, such as `bear_a`, or `habitat_` and a habitat."""
    name, detail = card.split("_")
    score = scores["habitats"][detail] if name == "habitat" else scores["animal"][detail.upper()][name]
    assert isinstance(score, int)
    return score


def load_rule_cases() -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = json.loads((FIXTURES / "rule_cases.json").read_text())["cases"]
    return cases


def load_labelled_boards() -> dict[str, tuple[list[CroppedMaskPrediction], dict[str, int]]]:
    """Detections on real photos, with the scores a person counted."""
    boards = {}
    for path in sorted((FIXTURES / "boards").glob("*.json")):
        content = json.loads(path.read_text())
        predictions = [CroppedMaskPrediction.from_dict(item) for item in content["croppedMaskPredictions"]]
        boards[path.stem] = (predictions, content["scores"])
    return boards


def _parse_hex(key: str) -> Hex:
    q, r = key.split(",")
    return int(q), int(r)


def _make_tile(hex_: Hex, token: str | None, habitat_per_side: tuple[str, ...], angle: float, stretch: float, tilt: float) -> CroppedMaskPrediction:
    width = 0.015  # Small enough for the widest rule case

    def to_photo(x: float, y: float) -> Point:
        cos, sin = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        x, y = x * cos - y * sin, x * sin + y * cos
        depth = 1 - y * math.sin(math.radians(tilt)) / 5
        return 0.5 + width * x / depth / stretch, 0.5 + width * y * math.cos(math.radians(tilt)) / depth

    center_x = hex_[0] + hex_[1] / 2
    center_y = hex_[1] * math.sqrt(3) / 2
    corners = [
        (center_x + 0.99 * math.cos(math.radians(60 * i - 30)) / math.sqrt(3), center_y + 0.99 * math.sin(math.radians(60 * i - 30)) / math.sqrt(3))
        for i in range(7)
    ]
    masks = [("tile", [to_photo(*corner) for corner in corners[:6]])]
    if token is not None:
        square = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        masks.append((token, [to_photo(center_x + 0.2 * x, center_y + 0.2 * y) for x, y in square]))
    for side, habitat in enumerate(habitat_per_side):
        masks.append((habitat, [to_photo(center_x, center_y), to_photo(*corners[side]), to_photo(*corners[side + 1])]))

    return _crop(masks)


def _crop(masks: list[tuple[str, list[Point]]]) -> CroppedMaskPrediction:
    xs, ys = zip(*masks[0][1])
    left, top, right, bottom = min(xs), min(ys), max(xs), max(ys)

    def to_crop(point: Point) -> Point:
        return min(max((point[0] - left) / (right - left), 0.0), 1.0), min(max((point[1] - top) / (bottom - top), 0.0), 1.0)

    return CroppedMaskPrediction(
        bbox=BBox("tile", (left, top, right, bottom), 0.9),
        mask_predictions=[MaskPrediction(label, 0.9, tuple(to_crop(point) for point in polygon)) for label, polygon in masks],
    )
