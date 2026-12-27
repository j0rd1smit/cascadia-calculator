import {describe, expect, test} from "vitest";
import {compare} from "../../../scripts/compare";

describe("compare", () => {
    test.each([
        ["another whole number", {a: 1}, {a: 2}],
        ["another number", {a: 0.5}, {a: 0.50001}],
        ["another text", ["bear"], ["fox"]],
        ["null against 0", [null], [0]],
        ["a missing item", [1, 2], [1]],
        ["an extra key", {}, {a: 1}],
        ["not a number", [0.5], [NaN]],
    ])("finds %s", (_, expected, actual) => {
        // act
        const differences = compare(expected, actual);

        // assert
        expect(differences).toHaveLength(1);
    });

    test("accepts rounding differences", () => {
        // act
        const differences = compare({a: [0.1 + 0.2, null, "x"]}, {a: [0.3, null, "x"]});

        // assert
        expect(differences).toEqual([]);
    });
});
