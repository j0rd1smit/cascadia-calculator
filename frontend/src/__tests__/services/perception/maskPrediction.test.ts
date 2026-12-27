import {expect, test} from "vitest";
import MaskPrediction from "../../../services/perception/maskPrediction";
import {Polygon} from "../../../types/perception";



test('IMaskPrediction.containsMostOf should return true for fully contained mask prediction', () => {
    const maskPrediction1 = createMaskPrediction([[0, 0], [0, 1], [1, 1], [1, 0], [0, 0]]);
    const maskPrediction2 = createMaskPrediction([[0.25, 0.25], [0.25, 0.75], [0.75, 0.75], [0.75, 0.25], [0.25, 0.25]]);

    expect(maskPrediction1.containsMostOf(maskPrediction2)).toBe(true);
});

function createMaskPrediction(
    polygon: Polygon | undefined = undefined,
    label: string = "label",
    score: number = 0.5
): MaskPrediction {
    if (polygon === undefined) {
        polygon = [[0, 0], [0, 1], [1, 1], [1, 0], [0, 0]];
    }

    return new MaskPrediction(label, score, polygon);
}

test("IMaskPrediction.containsMostOf should return false for a mask that is mostly outside", () => {
    const maskPrediction1 = createMaskPrediction([[0, 0], [0, 1], [1, 1], [1, 0], [0, 0]]);
    const maskPrediction2 = createMaskPrediction([[0.5, 0.5], [0.5, 1.5], [1.5, 1.5], [1.5, 0.5], [0.5, 0.5]]);

    expect(maskPrediction1.containsMostOf(maskPrediction2)).toBe(false);
})

test("IMaskPrediction.containsMostOf should return true for a mask that sticks out a bit", () => {
    const tile = createMaskPrediction([[0, 0], [0, 1], [1, 1], [1, 0], [0, 0]]);
    const habitat = createMaskPrediction([[0.5, 0], [0.5, 1], [1.1, 1], [1.1, 0], [0.5, 0]]);

    expect(tile.containsMostOf(habitat)).toBe(true);
});

test("IMaskPrediction.containsMostOf should return false for non-overlapping mask prediction", () => {
    const maskPrediction1 = createMaskPrediction([[0, 0], [0, 1], [1, 1], [1, 0], [0, 0]]);
    const maskPrediction2 = createMaskPrediction([[2, 2], [2, 3], [3, 3], [3, 2], [2, 2]]);

    expect(maskPrediction1.containsMostOf(maskPrediction2)).toBe(false);
});

test("IMaskPrediction.containsMostOf should return true for equal mask predictions", () => {
    const maskPrediction1 = createMaskPrediction([[0, 0], [0, 1], [1, 1], [1, 0], [0, 0]]);
    const maskPrediction2 = createMaskPrediction([[0, 0], [0, 1], [1, 1], [1, 0], [0, 0]]);

    expect(maskPrediction1.containsMostOf(maskPrediction2)).toBe(true);
});

test("IMaskPrediction.toConvexHull should return convex hull of mask prediction", () => {
    const maskPrediction = createMaskPrediction([
        [0, 0],
        [0, 0.001],
        [0, 1],
        [0.001, 1],
        [1, 1],
        [1, 0],
        [0, 0]
    ]);

    const expected = createMaskPrediction([
        [1, 0],
        [0, 0],
        [0, 1],
        [1, 1],
        [1, 0]
    ]);

    expect(maskPrediction.toConvexHull().polygon).toEqual(expected.polygon);
});
