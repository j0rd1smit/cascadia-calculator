export interface Shape {
    tiles: number[];
    points: number;
}

/**
 * The highest total of shapes that do not share a tile. Exact.
 *
 * Decides one tile at a time, in the given order. Put tiles that lie close together next to each other:
 * the parts that are left then repeat, and every part is solved once.
 */
export function bestSplitScore(tiles: number[], shapes: Shape[]): number {
    const bitOf = new Map(tiles.map((tile, i) => [tile, BigInt(1) << BigInt(i)]));
    const shapesByFirstTile: { mask: bigint; points: number }[][] = tiles.map(() => []);
    for (const {tiles: shapeTiles, points} of shapes) {
        const first = Math.min(...shapeTiles.map((tile) => tiles.indexOf(tile)));
        const mask = shapeTiles.reduce((sum, tile) => sum | bitOf.get(tile)!, BigInt(0));
        shapesByFirstTile[first].push({mask, points});
    }

    const solved = new Map<string, number>();
    const solve = (index: number, used: bigint): number => {
        if (index === tiles.length) {
            return 0;
        }

        const key = `${index},${used >> BigInt(index)}`;
        const known = solved.get(key);
        if (known !== undefined) {
            return known;
        }

        let best = solve(index + 1, used);
        for (const {mask, points} of shapesByFirstTile[index]) {
            if ((used & mask) === BigInt(0)) {
                best = Math.max(best, points + solve(index + 1, used | mask));
            }
        }
        solved.set(key, best);
        return best;
    };
    return solve(0, BigInt(0));
}
