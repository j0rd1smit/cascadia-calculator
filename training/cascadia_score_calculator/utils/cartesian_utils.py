from __future__ import annotations

from typing import Sequence
import math



def distance(p1: tuple[float, float], p2: tuple[float, float]) -> float:
    x1, y1 = p1
    x2, y2 = p2
    return math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)


def average_point(p1: tuple[float, float], p2: tuple[float, float], w=0.5) -> tuple[float, float]:
    # returns weighted average of two points
    return (p1[0] * w + p2[0] * (1 - w), p1[1] * w + p2[1] * (1 - w))


def clip(x: float | int, lo: float | int, hi: float | int) -> float | int:
    return max(lo, min(hi, x))


def normalize(x: float, lo: float, hi: float) -> float:
    return (x - lo) / (hi - lo)


def expand(polygon: list[tuple[float, float]]) -> list[tuple[float, float]]:
    expanded_points = []

    # Loop through each pair of consecutive points, including the last and first point
    for i in range(len(polygon)):
        # The current point
        current_point = polygon[i]

        # The next point (wrapping around the polygon if at the last point)
        next_point = polygon[(i + 1) % len(polygon)]

        # Calculate the midpoint between the current point and the next point
        mid_point_x = (current_point[0] + next_point[0]) / 2
        mid_point_y = (current_point[1] + next_point[1]) / 2

        # Append the current point and the midpoint
        expanded_points.append(current_point)
        expanded_points.append((mid_point_x, mid_point_y))

    return expanded_points


def is_normalized_polygon(polygon: Sequence[tuple[float, float]]) -> bool:
    return all(0.0 <= x <= 1.0 and 0.0 <= y <= 1.0 for x, y in polygon)





def douglas_peucker(points: list[tuple[float, float]], epsilon: float) -> list[tuple[float, float]]:
    # Find the point with the maximum distance
    dmax = 0.0
    index = 0
    for i in range(1, len(points) - 1):
        d = _distance_from_line(points[i], points[0], points[-1])
        if d > dmax:
            index = i
            dmax = d

            # If max distance is greater than epsilon, recursively simplify
    if dmax >= epsilon:
        # Recursive call
        rec_results1 = douglas_peucker(points[:index + 1], epsilon)
        rec_results2 = douglas_peucker(points[index:], epsilon)

        # Build the result list
        result = rec_results1[:-1] + rec_results2
    else:
        result = [points[0], points[-1]]

    return result

def _distance_from_line(
        point: tuple[float, float],
        line_start: tuple[float, float],
        line_end: tuple[float, float]
) -> float:
    # Calculate the distance of point from the line segment (line_start, line_end)
    if line_start == line_end:
        return math.dist(point, line_start)
    else:
        num = abs((line_end[1] - line_start[1]) * point[0] - (line_end[0] - line_start[0]) * point[1] + line_end[0] *
                  line_start[1] - line_end[1] * line_start[0])
        den = math.sqrt((line_end[1] - line_start[1]) ** 2 + (line_end[0] - line_start[0]) ** 2)
        return num / den



def polygon_to_trucated_string(polygon: Sequence[tuple[float, float]]) -> str:
    n = 1
    if len(polygon) > n:
        return f"{polygon[:n]}..."
    return str(polygon)