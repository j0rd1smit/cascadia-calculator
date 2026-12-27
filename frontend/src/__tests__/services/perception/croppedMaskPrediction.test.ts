import {expect, test} from "vitest";
import BBox from "../../../services/perception/bbox";
import CroppedMaskPrediction from "../../../services/perception/croppedMaskPrediction";
import MaskPrediction from "../../../services/perception/maskPrediction";

/** A band over the full height of the crop. */
function makeBand(label: string, left: number, right: number): MaskPrediction {
    return new MaskPrediction(label, 0.9, [[left, 0], [left, 1], [right, 1], [right, 0], [left, 0]]);
}

test("withPredictionsWithin keeps the masks that lie for more than half in the tile", () => {
    // arrange
    const tile = makeBand("Tile", 0, 0.5);
    const inside = makeBand("river", 0.1, 0.3);
    const sticksOut = makeBand("forest", 0.2, 0.7);
    const mostlyOutside = makeBand("prairie", 0.3, 0.75);
    const neighbour = makeBand("wetland", 0.6, 0.9);
    const crop = new CroppedMaskPrediction(new BBox("Tile", 0.9, 0, 0, 1, 1), [tile, inside, sticksOut, mostlyOutside, neighbour]);

    // act
    const result = crop.withPredictionsWithin(tile);

    // assert
    expect(result.maskPredictions.map(({label}) => label)).toEqual(["Tile", "river", "forest"]);
});

test("findCenterMostMaskPredictionWith gives the mask in the middle of the crop", () => {
    // arrange
    const masks = [makeBand("Tile", 0, 0.2), makeBand("Tile", 0.3, 0.8), makeBand("river", 0.4, 0.6)];
    const crop = new CroppedMaskPrediction(new BBox("Tile", 0.9, 0, 0, 1, 1), masks);

    // act
    const tile = crop.findCenterMostMaskPredictionWith(["Tile"]);

    // assert
    expect(tile).toBe(masks[1]);
});
