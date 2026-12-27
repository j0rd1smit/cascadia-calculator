from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np
from shapely import Polygon
from shapely.affinity import affine_transform

# The six sides in clockwise order. Image coordinates have y pointing down.
SIDES = ((1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1))

# Distances are in tile widths, measured between two opposite flat sides.
MAX_GAP = 0.1
MAX_PLACEMENT_ERROR = 0.45
STEP_FIT_RADIUS = 2

# Second moment of a regular hexagon of width 1, the same along every axis.
_HEXAGON_MOMENT = 5 / 72


@dataclass(frozen=True)
class GridPosition:
    """A hex on the grid. Tiles that are not connected by touching tiles are in different islands."""

    island: int
    q: int
    r: int

    def neighbor(self, side: int, steps: int = 1) -> GridPosition:
        dq, dr = SIDES[side]
        return GridPosition(self.island, self.q + dq * steps, self.r + dr * steps)


@dataclass(frozen=True)
class TileGrid:
    """
    Where every tile lies on a hex grid.

    A tile is a regular hexagon, so the average shape of the tiles in the photo tells how the photo is stretched.
    `flattened` coordinates undo that: a camera angle or a photo that is not square changes nothing for the scorer.
    """

    positions: list[GridPosition]
    centers: np.ndarray
    flatten_matrix: np.ndarray

    def flatten(self, polygon: Sequence[tuple[float, float]]) -> Polygon:
        return _transform(Polygon(polygon), self.flatten_matrix)

    @classmethod
    def from_polygons(cls, polygons: Sequence[Sequence[tuple[float, float]]]) -> TileGrid:
        """Expects convex polygons with an area above 0."""
        if len(polygons) == 0:
            return cls([], np.empty((0, 2)), np.eye(2))

        shapes = [Polygon(polygon) for polygon in polygons]
        flatten_matrix = _find_flatten_matrix(shapes)
        flat_shapes = [_transform(shape, flatten_matrix) for shape in shapes]
        centers = np.array([shape.centroid.coords[0] for shape in flat_shapes])

        return cls(_place(flat_shapes, centers), centers, flatten_matrix)


def _transform(polygon: Polygon, matrix: np.ndarray) -> Polygon:
    (a, b), (c, d) = matrix.tolist()
    return affine_transform(polygon, (a, b, c, d, 0, 0))


def _find_flatten_matrix(shapes: list[Polygon]) -> np.ndarray:
    # The median ignores the tiles that are cut off by the edge of the photo.
    moments = np.median([_second_moments(shape) for shape in shapes], axis=0) / _HEXAGON_MOMENT

    # Inverse square root of a symmetric 2x2 matrix.
    root_of_determinant = np.sqrt(np.linalg.det(moments))
    root = (moments + root_of_determinant * np.eye(2)) / np.sqrt(np.trace(moments) + 2 * root_of_determinant)
    return np.linalg.inv(root)


def _second_moments(shape: Polygon) -> np.ndarray:
    points = np.array(shape.exterior.coords) - shape.centroid.coords[0]
    x, y = points[:-1].T
    next_x, next_y = points[1:].T
    cross = x * next_y - next_x * y

    xx = np.sum(cross * (x * x + x * next_x + next_x * next_x)) / 12
    yy = np.sum(cross * (y * y + y * next_y + next_y * next_y)) / 12
    xy = np.sum(cross * (x * next_y + 2 * x * y + 2 * next_x * next_y + next_x * y)) / 24
    return np.array([[xx, xy], [xy, yy]]) / (np.sum(cross) / 2)


def _place(shapes: list[Polygon], centers: np.ndarray) -> list[GridPosition]:
    count = len(shapes)
    touching = [[j for j in range(count) if j != i and shapes[i].distance(shapes[j]) <= MAX_GAP] for i in range(count)]
    average_step = _average_step(touching, centers)
    average_length = np.hypot(*average_step[0])

    from_middle = np.hypot(*(centers - centers.mean(axis=0)).T)
    positions: dict[int, GridPosition] = {}
    island = 0
    for start in sorted(range(count), key=lambda i: from_middle[i]):
        if start in positions:
            continue

        placed = {start: GridPosition(island, 0, 0)}
        steps = {start: average_step}
        while (found := _best_next_tile(placed, steps, positions, touching, centers, average_length)) is not None:
            tile, position = found
            steps[tile] = _fit_step(tile, position, placed, centers, average_step)
            placed[tile] = position

        positions |= placed
        island += 1

    return [positions[i] for i in range(count)]


def _average_step(touching: list[list[int]], centers: np.ndarray) -> np.ndarray:
    """The steps along side 0 and side 1, as rows. Angles between neighbours repeat every 60 degrees."""
    links = np.array([centers[j] - centers[i] for i, others in enumerate(touching) for j in others])
    if len(links) == 0:
        return np.eye(2)

    angles = np.arctan2(links[:, 1], links[:, 0])
    angle = np.arctan2(np.sin(6 * angles).sum(), np.cos(6 * angles).sum()) / 6
    length = np.median(np.hypot(*links.T))
    return length * np.array([[np.cos(a), np.sin(a)] for a in (angle, angle + np.pi / 3)])


def _best_next_tile(
        placed: dict[int, GridPosition],
        steps: dict[int, np.ndarray],
        done: dict[int, GridPosition],
        touching: list[list[int]],
        centers: np.ndarray,
        average_length: float,
) -> tuple[int, GridPosition] | None:
    """The best fitting tile goes first, so one badly shaped tile cannot push its neighbours to the wrong hex."""
    taken = set(placed.values())
    best = None
    lowest_error = MAX_PLACEMENT_ERROR
    for tile, position in placed.items():
        for other in touching[tile]:
            if other in placed or other in done:
                continue
            link = centers[other] - centers[tile]
            # Close to the camera tiles are larger than average, and so are the errors.
            scale = max(average_length, np.hypot(*link))
            for side in range(6):
                candidate = position.neighbor(side)
                error = np.hypot(*(link - np.array(SIDES[side]) @ steps[tile])) / scale
                if error < lowest_error and candidate not in taken:
                    lowest_error = error
                    best = other, candidate
    return best


def _fit_step(
        tile: int,
        position: GridPosition,
        placed: dict[int, GridPosition],
        centers: np.ndarray,
        average_step: np.ndarray,
) -> np.ndarray:
    """Steps get smaller further from the camera, so fit them on the tiles nearby. The average step counts as one tile."""
    offsets = []
    distances = []
    for other, other_position in placed.items():
        q, r = other_position.q - position.q, other_position.r - position.r
        if max(abs(q), abs(r), abs(q + r)) <= STEP_FIT_RADIUS:
            offsets.append((q, r))
            distances.append(centers[other] - centers[tile])

    a = np.array(offsets, dtype=float)
    return np.linalg.solve(a.T @ a + np.eye(2), a.T @ np.array(distances) + average_step)
