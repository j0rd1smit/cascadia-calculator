import {expect, test} from "vitest";
import {convexHull, distanceBetweenConvexPolygons, shareInsideConvex} from "../../../services/scoring/geometry";
import {Polygon} from "../../../types/perception";

const SQUARE: Polygon = [[0, 0], [1, 0], [1, 1], [0, 1]];
const U_SHAPE: Polygon = [[0, 0.5], [0, 2], [1, 2], [1, 0.5], [0.8, 0.5], [0.8, 1.8], [0.2, 1.8], [0.2, 0.5]];

const CASES: [string, Polygon, number][] = [
    ["inside", [[0.2, 0.2], [0.8, 0.2], [0.8, 0.8]], 1],
    ["the same", SQUARE, 1],
    ["outside", [[2, 2], [3, 2], [3, 3]], 0],
    ["touching", [[1, 0], [2, 0], [2, 1], [1, 1]], 0],
    ["around it", [[-1, -1], [2, -1], [2, 2], [-1, 2]], 1 / 9],
    ["half outside", [[0.5, 0], [1.5, 0], [1.5, 1], [0.5, 1]], 0.5],
    ["half outside, clockwise and closed", [[0.5, 0], [0.5, 1], [1.5, 1], [1.5, 0], [0.5, 0]], 0.5],
    ["with only its two legs inside", U_SHAPE, 0.2 / (2 * 0.2 * 1.5 + 0.6 * 0.2)],
    ["without area", [[0.1, 0.1], [0.9, 0.9]], 0],
];

test.each(CASES)("shareInsideConvex of a polygon %s", (_, polygon, expected) => {
    expect(shareInsideConvex(polygon, SQUARE)).toBeCloseTo(expected, 12);
});

const TALL: Polygon = [[0.4, -1], [0.6, -1], [0.6, 2], [0.4, 2]];
const WIDE: Polygon = [[-1, 0.4], [2, 0.4], [2, 0.6], [-1, 0.6]];
const PAIRS: [string, Polygon, Polygon, number][] = [
    ["cross without a corner inside", TALL, WIDE, 0],
    ["are nested", SQUARE, [[0.4, 0.4], [0.6, 0.4], [0.5, 0.6]], 0],
    ["share a side", SQUARE, [[1, 0], [2, 0], [2, 1], [1, 1]], 0],
    ["lie apart", SQUARE, [[1.25, 0], [2, 0], [2, 1], [1.25, 1]], 0.25],
    ["lie apart diagonally", SQUARE, [[1.3, 1.4], [2, 1.4], [2, 2]], 0.5],
];

test.each(PAIRS)("distanceBetweenConvexPolygons of polygons that %s", (_, a, b, expected) => {
    expect(distanceBetweenConvexPolygons(convexHull(a), convexHull(b))).toBeCloseTo(expected, 12);
    expect(distanceBetweenConvexPolygons(convexHull(b), convexHull(a))).toBeCloseTo(expected, 12);
});
