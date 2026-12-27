import {AnimalToken} from "../../../types/cascadiaDomain";
import {Board} from "../board";
import {findAnimalGroups, neighborsOf} from "../groups";
import {Cards, pointsFor, sumBy} from "./cards";

const MIN_RUN_WITH_NEIGHBORS = 3;

/** A run is a group where every salmon touches at most two others. */
function findRuns(board: Board): number[][] {
    return findAnimalGroups(board, AnimalToken.SALMON).filter((group) =>
        group.every((tile) => neighborsOf(board, tile).filter((neighbor) => group.includes(neighbor)).length <= 2)
    );
}

function scoreRuns(points: number[]): (board: Board) => number {
    return (board) => sumBy(findRuns(board), (run) => pointsFor(points, run.length));
}

export const salmonCards: Cards = {
    A: scoreRuns([0, 2, 5, 8, 12, 16, 20, 25]),
    B: scoreRuns([0, 2, 4, 9, 11, 17]),
    C: scoreRuns([0, 0, 0, 10, 12, 15]),
    D: (board) => {
        const longRuns = findRuns(board).filter((run) => run.length >= MIN_RUN_WITH_NEIGHBORS);
        return sumBy(longRuns, (run) => {
            const animalsAround = run.flatMap((tile) => neighborsOf(board, tile)).filter((tile) => board.tiles[tile].token !== null);
            return new Set([...run, ...animalsAround]).size;
        });
    },
};
