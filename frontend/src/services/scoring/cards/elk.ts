import {AnimalToken} from "../../../types/cascadiaDomain";
import {bestSplitScore, Shape} from "../bestSplit";
import {Board} from "../board";
import {findAnimalGroups} from "../groups";
import {SIDES} from "../hexGrid";
import {Cards, pointsFor, sumBy} from "./cards";

/** Returns every shape that starts at this elk. `next` gives the elk on a side of another elk. */
type ShapeFinder = (elk: number, next: (elk: number, side: number) => number | null) => Shape[];

const HERD_POINTS = [0, 2, 4, 7, 10, 14, 18, 23, 28];

export const elkCards: Cards = {
    A: (board) => scoreBestSplit(board, findLines),
    B: (board) => scoreBestSplit(board, findBlocks),
    C: (board) => sumBy(findAnimalGroups(board, AnimalToken.WAPITI), (herd) => pointsFor(HERD_POINTS, herd.length)),
    D: (board) => scoreBestSplit(board, findRingParts),
};

/** Each elk counts once, the best way to split a herd in shapes counts. */
function scoreBestSplit(board: Board, findShapes: ShapeFinder): number {
    const next = (elk: number, side: number): number | null => {
        const neighbor = board.tiles[elk].neighbors[side];
        return neighbor !== null && board.tiles[neighbor].token === AnimalToken.WAPITI ? neighbor : null;
    };

    return sumBy(findAnimalGroups(board, AnimalToken.WAPITI), (herd) => {
        const rowByRow = herd.sort((a, b) => board.tiles[a].hex.q - board.tiles[b].hex.q || board.tiles[a].hex.r - board.tiles[b].hex.r);
        return bestSplitScore(rowByRow, rowByRow.flatMap((elk) => findShapes(elk, next)));
    });
}

const findLines: ShapeFinder = (elk, next) =>
    // The other three directions give the same lines.
    [0, 1, 2].flatMap((side) => walk(elk, next, () => side, [2, 5, 9, 13]));

const findRingParts: ShapeFinder = (elk, next) =>
    // Clockwise only, counterclockwise gives the same parts.
    SIDES.flatMap((side) => walk(elk, next, (stepsTaken) => (side + stepsTaken) % 6, [2, 5, 8, 12, 16, 21]));

const findBlocks: ShapeFinder = (elk, next) =>
    SIDES.flatMap((side) => {
        const shapes: Shape[] = [{tiles: [elk], points: 2}];
        const [a, b, c] = [0, 1, 2].map((turn) => next(elk, (side + turn) % 6));
        if (a !== null) {
            shapes.push({tiles: [elk, a], points: 5});
            if (b !== null) {
                shapes.push({tiles: [elk, a, b], points: 9});
                if (c !== null) {
                    shapes.push({tiles: [elk, a, b, c], points: 13});
                }
            }
        }
        return shapes;
    });

/** Every shape on a path, from the first elk until the path has no elk or all points are used. */
function walk(
    start: number,
    next: (elk: number, side: number) => number | null,
    sideAfter: (stepsTaken: number) => number,
    pointsPerLength: number[],
): Shape[] {
    const shapes: Shape[] = [];
    const tiles: number[] = [];
    let elk: number | null = start;
    for (const points of pointsPerLength) {
        if (elk === null) {
            break;
        }
        tiles.push(elk);
        shapes.push({tiles: [...tiles], points});
        elk = next(elk, sideAfter(tiles.length - 1));
    }
    return shapes;
}
