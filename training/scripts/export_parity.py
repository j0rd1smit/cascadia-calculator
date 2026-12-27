"""Write what the Python scorer finds at every stage, for `frontend/scripts/parity.ts` to compare with."""
from __future__ import annotations

import argparse
import json
import math
import random
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
from typing import Any

from cascadia_score_calculator.perception.cropped_mask_prediction import CroppedMaskPrediction
from cascadia_score_calculator.score_calculation.board_parser import parse_board
from cascadia_score_calculator.score_calculation.data_models.habitat_type import HabitatType
from cascadia_score_calculator.score_calculation.data_models.neighbor_direction import NeighborDirection
from cascadia_score_calculator.score_calculation.data_models.token_type import TokenType
from cascadia_score_calculator.score_calculation.data_models.tile_grid import SIDES
from cascadia_score_calculator.score_calculation.score_board import score_board

# The Python scorer tries every merge order of a herd, which takes seconds above this.
MAX_ELK = 7


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--requests", type=Path, nargs="*", default=[], help="files with croppedMaskPredictions")
    parser.add_argument("--random", type=int, default=0, help="number of random boards")
    parser.add_argument("--processes", type=int, default=3)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    with ProcessPoolExecutor(args.processes) as executor:
        list(executor.map(partial(_export_request, args.output), args.requests))
        list(executor.map(partial(_export_random, args.output), range(args.random), chunksize=20))


def _export_request(output: Path, path: Path) -> None:
    detections = json.loads(path.read_text().replace('"prarie"', '"prairie"'))["croppedMaskPredictions"]
    _export(output / f"{path.parent.name}-{path.name.split('.')[0]}.json", detections)


def _export_random(output: Path, seed: int) -> None:
    _export(output / f"random-{seed}.json", _make_random_board(random.Random(seed)))


def _export(path: Path, detections: list[dict[str, Any]]) -> None:
    predictions = [CroppedMaskPrediction.from_dict(detection) for detection in detections]
    board = parse_board(predictions)
    index = {tile: i for i, tile in enumerate(board.tiles)}
    sides = NeighborDirection.clockwise()
    tiles = []
    for tile in board.tiles:
        neighbors = board.get_neighbors(tile)
        habitat_edges = board.get_habitat_edges_for(tile)
        tiles.append({
            "token": tile.token_type and tile.token_type.value,
            "center": list(board._grid.centers[index[tile]]),
            "neighbors": [index[neighbors[side]] if side in neighbors else None for side in sides],
            "habitatOnSide": [habitat_edges[side].value if habitat_edges.get(side) else None for side in sides],
        })
    path.write_text(json.dumps({"detections": detections, "tiles": tiles, "scores": score_board(predictions)}))


def _make_random_board(rng: random.Random) -> list[dict[str, Any]]:
    hexes = [(0, 0)]
    for _ in range(rng.randint(0, 30)):
        q, r = rng.choice(hexes)
        dq, dr = rng.choice(SIDES)
        # A longer step leaves a gap, and sometimes a new island.
        step = 2 if rng.random() < 0.05 else 1
        if (q + dq * step, r + dr * step) not in hexes:
            hexes.append((q + dq * step, r + dr * step))

    favorites = rng.sample(TokenType.values(), rng.randint(1, 2))
    tokens = [rng.choice(favorites if rng.random() < 0.75 else TokenType.values()) if rng.random() < 0.85 else None for _ in hexes]
    elk = [i for i, token in enumerate(tokens) if token == "wapiti"]
    for i in elk[MAX_ELK:]:
        tokens[i] = "hawk"

    angle, tilt, stretch, jitter = rng.uniform(0, 2 * math.pi), rng.uniform(0, 1), rng.uniform(0.6, 1.6), rng.uniform(0, 0.05)

    distance = 2 + 1.5 * max(math.hypot(q + r / 2, r * math.sqrt(3) / 2) for q, r in hexes)

    def to_photo(x: float, y: float) -> tuple[float, float]:
        x, y = x * math.cos(angle) - y * math.sin(angle), x * math.sin(angle) + y * math.cos(angle)
        # The camera is just far enough away to have the whole board in front of it.
        depth = 1 - y * math.sin(tilt) / distance
        return 0.5 + 0.03 * x / depth / stretch, 0.5 + 0.03 * y / depth * math.cos(tilt)

    return [_make_random_tile(rng, hex_, token, jitter, to_photo) for hex_, token in zip(hexes, tokens)]


def _make_random_tile(rng: random.Random, hex_: tuple[int, int], token: str | None, jitter: float, to_photo: Any) -> dict[str, Any]:
    center_x, center_y = hex_[0] + hex_[1] / 2, hex_[1] * math.sqrt(3) / 2

    def corner(i: int, size: float) -> tuple[float, float]:
        a = math.radians(60 * i - 30)
        radius = size / math.sqrt(3)
        return to_photo(center_x + radius * math.cos(a) + rng.gauss(0, jitter), center_y + radius * math.sin(a) + rng.gauss(0, jitter))

    # Some tiles are cut off by the edge of the photo.
    corners = 4 if rng.random() < 0.08 else 6
    masks = [("tile", [corner(i, 0.98) for i in range(corners)])]
    if rng.random() < 0.1:
        # Too large, so it overlaps its neighbours.
        masks = [("tile", [corner(i, 1.15) for i in range(corners)])]
    if rng.random() < 0.1:
        # A dent, as in a real mask.
        masks[0][1].insert(1, corner(0, 0.6))
    if rng.random() < 0.1:
        masks[0][1].reverse()
    if rng.random() < 0.1:
        # A piece of the tile next to it, sometimes found first.
        piece = [(x + 0.8 * (masks[0][1][0][0] - masks[0][1][3][0]), y + 0.8 * (masks[0][1][0][1] - masks[0][1][3][1])) for x, y in masks[0][1]]
        masks.insert(rng.randrange(2), ("tile", piece))
    if rng.random() < 0.05:
        masks.append((rng.choice(["bear", "fox", "hawk", "salmon", "tile"]), [corner(0, 0.2)] * 4))
    if token is not None:
        masks.append((token, [corner(i, 0.4) for i in range(6)]))
        # The models sometimes see two animals in one token. Never an extra elk, see MAX_ELK.
        if token != "wapiti" and rng.random() < 0.1:
            masks.append((rng.choice(["bear", "fox", "hawk", "salmon"]), masks[-1][1]))
    habitats, first = rng.sample(HabitatType.values(), 2), rng.randrange(6)
    if rng.random() < 0.3:
        masks.append((habitats[0], [corner(i, 0.9) for i in range(6)]))
    else:
        for half, habitat in enumerate(habitats):
            if rng.random() < 0.95:
                masks.append((habitat, [corner(first + 3 * half + i, 0.9) for i in range(4)]))

    xs, ys = zip(*(point for _, polygon in masks for point in polygon))
    left, top, right, bottom = min(xs), min(ys), max(xs), max(ys)
    return {
        "bbox": {"label": "tile", "confidence": 0.9, "xyxyn": [left, top, right, bottom]},
        "maskPredictions": [
            {"label": label, "score": 0.5 if rng.random() < 0.05 else rng.uniform(0.45, 1), "polygon": [[_clip((x - left) / (right - left)), _clip((y - top) / (bottom - top))] for x, y in polygon]}
            for label, polygon in masks
        ],
    }


def _clip(value: float) -> float:
    return min(max(value, 0.0), 1.0)


if __name__ == "__main__":
    main()
