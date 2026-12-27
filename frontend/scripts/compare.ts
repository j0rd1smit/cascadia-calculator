/** The paths where two JSON values differ. Whole numbers must be equal, other numbers nearly. */
export function compare(expected: unknown, actual: unknown, path = "$"): string[] {
    if (typeof expected === "number" && typeof actual === "number") {
        const isEqual = expected === actual || (!Number.isInteger(expected) && Math.abs(expected - actual) <= 1e-12 + 1e-9 * Math.abs(expected));
        return isEqual ? [] : [`${path}: ${expected} against ${actual}`];
    }
    if (isObject(expected) && isObject(actual) && Array.isArray(expected) === Array.isArray(actual)) {
        const keys = Array.from(new Set([...Object.keys(expected), ...Object.keys(actual)]));
        return keys.flatMap((key) => compare(expected[key], actual[key], `${path}.${key}`));
    }
    return expected === actual ? [] : [`${path}: ${JSON.stringify(expected)} against ${JSON.stringify(actual)}`];
}

function isObject(value: unknown): value is Record<string, unknown> {
    return typeof value === "object" && value !== null;
}
