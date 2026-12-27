import {AnimalToken, HabitatType, OtherGameObjects} from "../../types/cascadiaDomain";
import {Polygon, TwoDPoint} from "../../types/perception";
import {convexHull, distanceToPolygon, polygonMoments, subtract} from "./geometry";
import {Hex, SIDES, hexAt, hexKey, placeOnGrid, TileGrid} from "./hexGrid";

/** What the models found on the crop of one tile. Polygons are relative to the crop, from 0 to 1. */
export interface TileDetection {
    bbox: { readonly xyxyn: readonly [number, number, number, number] };
    maskPredictions: readonly Mask[];
}

interface Mask {
    readonly label: string;
    readonly score: number;
    readonly polygon: Polygon;
}

export interface Tile {
    hex: Hex;
    /** In tile widths, with the camera angle undone. */
    center: TwoDPoint;
    token: AnimalToken | null;
    habitats: HabitatType[];
    /** Per side the index of the neighbour. */
    neighbors: (number | null)[];
    /** Per side the habitat, only on sides with a neighbour. */
    habitatOnSide: (HabitatType | null)[];
}

export interface Board {
    tiles: Tile[];
    /** The indices of all tiles in a straight line, nearest first. Skips hexes without a tile. */
    tilesInDirection: (tile: number, side: number) => number[];
}

const MIN_SCORE = 0.5;

// How far from the tile's center to the middle of a side to look for the habitat. At the side itself masks are ragged.
const HABITAT_POINT = 0.8;
// On a tile with two halves the point is 0.2 from the other half, which may not count when a mask is missing.
const MAX_HABITAT_DISTANCE = 0.15;

const ANIMALS: readonly string[] = Object.values(AnimalToken);
const HABITATS: readonly string[] = Object.values(HabitatType);

interface TileMasks {
    outline: Polygon;
    token: AnimalToken | null;
    habitats: { type: HabitatType; polygon: Polygon }[];
}

/** Skips detections without a usable tile mask. */
export function readBoard(detections: readonly TileDetection[]): Board {
    const masks = detections.map(readTileMasks).filter((tile): tile is TileMasks => tile !== null);
    const grid = placeOnGrid(masks.map((tile) => tile.outline));
    const tileAt = new Map(grid.hexes.map((hex, i) => [hexKey(hex), i]));

    const tiles = masks.map(({token, habitats}, i): Tile => {
        const neighbors = SIDES.map((side) => tileAt.get(hexKey(hexAt(grid.hexes[i], side))) ?? null);
        return {
            hex: grid.hexes[i],
            center: grid.centers[i],
            token,
            habitats: habitats.map(({type}) => type),
            neighbors,
            habitatOnSide: findHabitatOnSides(i, neighbors, habitats, grid),
        };
    });

    const tilesInDirection = (tile: number, side: number): number[] =>
        // Two connected tiles are never further apart than the number of tiles.
        tiles.flatMap((_, i) => tileAt.get(hexKey(hexAt(tiles[tile].hex, side, i + 1))) ?? []);

    return {tiles, tilesInDirection};
}

function readTileMasks({bbox, maskPredictions}: TileDetection): TileMasks | null {
    const [x1, y1, x2, y2] = bbox.xyxyn;
    const toPhoto = ([x, y]: TwoDPoint): TwoDPoint => [x1 + x * (x2 - x1), y1 + y * (y2 - y1)];

    const masks = maskPredictions.filter(({score, polygon}) => score >= MIN_SCORE && convexHull(polygon).length >= 3);
    const tile = minBy(masks.filter(({label}) => label === OtherGameObjects.TILE), distanceToCropCenter);
    if (tile === null) {
        return null;
    }

    const token = minBy(masks.filter(({label}) => ANIMALS.includes(label)), ({score}) => -score);
    return {
        outline: convexHull(tile.polygon.map(toPhoto)),
        token: token === null ? null : token.label as AnimalToken,
        habitats: masks
            .filter(({label}) => HABITATS.includes(label))
            .map(({label, polygon}) => ({type: label as HabitatType, polygon: polygon.map(toPhoto)})),
    };
}

function distanceToCropCenter({polygon}: Mask): number {
    return Math.hypot(...subtract(polygonMoments(convexHull(polygon)).centroid, [0.5, 0.5]));
}

function findHabitatOnSides(
    tile: number,
    neighbors: Tile["neighbors"],
    habitats: TileMasks["habitats"],
    {centers, flatten}: TileGrid,
): Tile["habitatOnSide"] {
    const flatHabitats = habitats.map(({type, polygon}) => ({type, polygon: polygon.map(flatten)}));
    const [x, y] = centers[tile];

    return neighbors.map((neighbor) => {
        if (neighbor === null) {
            return null;
        }

        const [dx, dy] = subtract(centers[neighbor], centers[tile]);
        const point: TwoDPoint = [x + dx / 2 * HABITAT_POINT, y + dy / 2 * HABITAT_POINT];
        const distances = flatHabitats.map(({type, polygon}) => ({type, distance: distanceToPolygon(point, polygon)}));
        const nearest = minBy(distances, ({distance}) => distance);
        return nearest !== null && nearest.distance <= MAX_HABITAT_DISTANCE ? nearest.type : null;
    });
}

/** The first of the items with the lowest value. */
function minBy<T>(items: T[], valueOf: (item: T) => number): T | null {
    let best: T | null = null;
    let lowest = Infinity;
    for (const item of items) {
        const value = valueOf(item);
        if (value < lowest) {
            lowest = value;
            best = item;
        }
    }
    return best;
}
