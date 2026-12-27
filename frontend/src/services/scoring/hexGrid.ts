import {Polygon, TwoDPoint} from "../../types/perception";
import {distanceBetweenConvexPolygons, median, polygonMoments, subtract} from "./geometry";

/** Tiles that are not connected by touching tiles are on different islands. */
export interface Hex {
    readonly island: number;
    readonly q: number;
    readonly r: number;
}

/** Clockwise in a photo, where y points down. The opposite of side i is side (i + 3) % 6. */
const SIDE_OFFSETS: readonly TwoDPoint[] = [[1, 0], [0, 1], [-1, 1], [-1, 0], [0, -1], [1, -1]];
export const SIDES = [0, 1, 2, 3, 4, 5] as const;

export function hexAt({island, q, r}: Hex, side: number, steps = 1): Hex {
    const [dq, dr] = SIDE_OFFSETS[side];
    return {island, q: q + dq * steps, r: r + dr * steps};
}

export function hexKey({island, q, r}: Hex): string {
    return `${island},${q},${r}`;
}

export interface TileGrid {
    hexes: Hex[];
    /** Tile centers after `flatten`. */
    centers: TwoDPoint[];
    /** Undoes the camera angle and the photo's proportions. Afterwards a tile is a regular hexagon of width 1. */
    flatten: (point: TwoDPoint) => TwoDPoint;
}

// Distances are in tile widths, measured between two opposite flat sides.
const MAX_GAP = 0.1;
const MAX_PLACEMENT_ERROR = 0.45;
const STEP_FIT_RADIUS = 2;

// Second moment of a regular hexagon of width 1, the same along every axis.
const HEXAGON_MOMENT = 5 / 72;

/** Expects convex polygons with an area above 0. */
export function placeOnGrid(tiles: Polygon[]): TileGrid {
    if (tiles.length === 0) {
        return {hexes: [], centers: [], flatten: (point) => point};
    }

    const flatten = findFlattening(tiles);
    const flatTiles = tiles.map((tile) => tile.map(flatten));
    const centers = flatTiles.map((tile) => polygonMoments(tile).centroid);
    return {hexes: placeTiles(flatTiles, centers), centers, flatten};
}

/** A tile is a regular hexagon, so the average shape of the tiles tells how the photo is stretched. */
function findFlattening(tiles: Polygon[]): TileGrid["flatten"] {
    const moments = tiles.map(polygonMoments);
    // The median ignores the tiles that are cut off by the edge of the photo.
    const xx = median(moments.map((moment) => moment.xx)) / HEXAGON_MOMENT;
    const xy = median(moments.map((moment) => moment.xy)) / HEXAGON_MOMENT;
    const yy = median(moments.map((moment) => moment.yy)) / HEXAGON_MOMENT;

    // Inverse square root of the symmetric matrix [[xx, xy], [xy, yy]].
    const rootOfDeterminant = Math.sqrt(xx * yy - xy * xy);
    const scale = rootOfDeterminant * Math.sqrt(xx + yy + 2 * rootOfDeterminant);
    const a = (yy + rootOfDeterminant) / scale;
    const b = -xy / scale;
    const d = (xx + rootOfDeterminant) / scale;
    return ([x, y]) => [a * x + b * y, b * x + d * y];
}

/** The offsets to the neighbours on side 0 and side 1. */
type Step = readonly [TwoDPoint, TwoDPoint];

interface PlacedTile {
    tile: number;
    hex: Hex;
    step: Step;
}

function placeTiles(tiles: Polygon[], centers: TwoDPoint[]): Hex[] {
    const touching = tiles.map((tile, i) =>
        tiles.flatMap((other, j) => (i !== j && distanceBetweenConvexPolygons(tile, other) <= MAX_GAP ? [j] : []))
    );
    const averageStep = findAverageStep(touching, centers);
    const middle: TwoDPoint = [average(centers.map(([x]) => x)), average(centers.map(([, y]) => y))];
    const fromMiddle = centers.map((center) => Math.hypot(...subtract(center, middle)));

    const hexes: Hex[] = new Array(tiles.length);
    let island = 0;
    for (const start of tiles.map((_, i) => i).sort((a, b) => fromMiddle[a] - fromMiddle[b])) {
        if (hexes[start] !== undefined) {
            continue;
        }

        const placed: PlacedTile[] = [];
        let next: Omit<PlacedTile, "step"> | null = {tile: start, hex: {island, q: 0, r: 0}};
        while (next !== null) {
            hexes[next.tile] = next.hex;
            placed.push({...next, step: fitStep(next.tile, next.hex, placed, centers, averageStep)});
            next = findBestNextTile(placed, hexes, touching, centers, Math.hypot(...averageStep[0]));
        }
        island += 1;
    }
    return hexes;
}

function average(values: number[]): number {
    return values.reduce((sum, value) => sum + value, 0) / values.length;
}

/** Angles between neighbours repeat every 60 degrees. */
function findAverageStep(touching: number[][], centers: TwoDPoint[]): Step {
    const links = touching.flatMap((others, i) => others.map((j) => subtract(centers[j], centers[i])));
    if (links.length === 0) {
        return [[1, 0], [0, 1]];
    }

    const angles = links.map(([x, y]) => Math.atan2(y, x));
    const angle = Math.atan2(average(angles.map((a) => Math.sin(6 * a))), average(angles.map((a) => Math.cos(6 * a)))) / 6;
    const length = median(links.map((link) => Math.hypot(...link)));
    const stepAt = (a: number): TwoDPoint => [length * Math.cos(a), length * Math.sin(a)];
    return [stepAt(angle), stepAt(angle + Math.PI / 3)];
}

/** The best fitting tile goes first, so one badly shaped tile cannot push its neighbours to the wrong hex. */
function findBestNextTile(
    placed: PlacedTile[],
    hexes: Hex[],
    touching: number[][],
    centers: TwoDPoint[],
    averageLength: number,
): Omit<PlacedTile, "step"> | null {
    const taken = new Set(placed.map(({hex}) => hexKey(hex)));
    let best: Omit<PlacedTile, "step"> | null = null;
    let lowestError = MAX_PLACEMENT_ERROR;
    for (const {tile, hex, step} of placed) {
        for (const other of touching[tile]) {
            if (hexes[other] !== undefined) {
                continue;
            }
            const [x, y] = subtract(centers[other], centers[tile]);
            // Close to the camera tiles are larger than average, and so are the errors.
            const scale = Math.max(averageLength, Math.hypot(x, y));
            for (const side of SIDES) {
                const [dq, dr] = SIDE_OFFSETS[side];
                const error = Math.hypot(x - dq * step[0][0] - dr * step[1][0], y - dq * step[0][1] - dr * step[1][1]) / scale;
                const candidate = hexAt(hex, side);
                if (error < lowestError && !taken.has(hexKey(candidate))) {
                    lowestError = error;
                    best = {tile: other, hex: candidate};
                }
            }
        }
    }
    return best;
}

/**
 * Steps get smaller further from the camera, so fit them on the tiles nearby.
 * Least squares, with the average step counting as one tile.
 */
function fitStep(tile: number, hex: Hex, placed: PlacedTile[], centers: TwoDPoint[], averageStep: Step): Step {
    let qq = 1, qr = 0, rr = 1;
    let [[qx, qy], [rx, ry]] = averageStep;
    for (const other of placed) {
        const q = other.hex.q - hex.q;
        const r = other.hex.r - hex.r;
        if (Math.max(Math.abs(q), Math.abs(r), Math.abs(q + r)) > STEP_FIT_RADIUS) {
            continue;
        }
        const [x, y] = subtract(centers[other.tile], centers[tile]);
        qq += q * q;
        qr += q * r;
        rr += r * r;
        qx += q * x;
        qy += q * y;
        rx += r * x;
        ry += r * y;
    }

    const determinant = qq * rr - qr * qr;
    return [
        [(rr * qx - qr * rx) / determinant, (rr * qy - qr * ry) / determinant],
        [(qq * rx - qr * qx) / determinant, (qq * ry - qr * qy) / determinant],
    ];
}
