import {expect, test} from "vitest";
import {basePath} from "../../basePath.mjs";

const CASES: [string | undefined, string][] = [
    [undefined, "/"],
    ["", "/"],
    ["/", "/"],
    ["/repo", "/repo/"],
    ["/repo/", "/repo/"],
];

test.each(CASES)("base path of %j is %s", (value, expected) => {
    expect(basePath(value)).toBe(expected);
});
