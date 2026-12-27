import {AnimalToken} from "../../../types/cascadiaDomain";
import {bestSplitScore} from "../bestSplit";
import {Board} from "../board";
import {findAnimalGroups, tilesWith} from "../groups";
import {Cards, pointsFor} from "./cards";

interface LineOfSight {
    hawks: [number, number];
    tilesBetween: number[];
}

/** Every pair of hawks that see each other, once. Hexes without a tile do not block the view. */
function findLinesOfSight(board: Board): LineOfSight[] {
    const isHawk = (tile: number) => board.tiles[tile].token === AnimalToken.HAWK;

    return tilesWith(board, AnimalToken.HAWK).flatMap((hawk) =>
        // The other three directions find the same lines from the other side.
        [0, 1, 2].flatMap((side): LineOfSight[] => {
            const line = board.tilesInDirection(hawk, side);
            const nearestHawk = line.findIndex(isHawk);
            const isAdjacent = line[nearestHawk] === board.tiles[hawk].neighbors[side];
            if (nearestHawk === -1 || isAdjacent) {
                return [];
            }
            return [{hawks: [hawk, line[nearestHawk]], tilesBetween: line.slice(0, nearestHawk)}];
        })
    );
}

function findLoneHawks(board: Board): number[] {
    return findAnimalGroups(board, AnimalToken.HAWK).filter((group) => group.length === 1).flat();
}

function countAnimalTypes(board: Board, tiles: number[]): number {
    return new Set(tiles.map((tile) => board.tiles[tile].token).filter((token) => token !== null)).size;
}

export const hawkCards: Cards = {
    A: (board) => pointsFor([0, 2, 5, 8, 11, 14, 18, 22, 26], findLoneHawks(board).length),
    B: (board) => {
        const inSight = new Set(findLinesOfSight(board).flatMap(({hawks}) => hawks));
        const count = findLoneHawks(board).filter((hawk) => inSight.has(hawk)).length;
        return pointsFor([0, 0, 5, 9, 12, 16, 20, 24, 28], count);
    },
    C: (board) => 3 * findLinesOfSight(board).length,
    D: (board) => {
        const pairs = findLinesOfSight(board).map(({hawks, tilesBetween}) => ({
            tiles: hawks,
            points: pointsFor([0, 4, 7, 9], countAnimalTypes(board, tilesBetween)),
        }));
        return bestSplitScore(tilesWith(board, AnimalToken.HAWK), pairs);
    },
};
