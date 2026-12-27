import {AnimalToken} from "../../../types/cascadiaDomain";
import {bestSplitScore} from "../bestSplit";
import {Board} from "../board";
import {findAnimalGroups, neighborsOf, tilesWith} from "../groups";
import {Cards, pointsFor, sumBy} from "./cards";

/** How often every animal is next to these tiles. A tile next to several of them counts once. */
function countAnimalsAround(board: Board, tiles: number[]): Map<AnimalToken, number> {
    const counts = new Map<AnimalToken, number>();
    for (const tile of Array.from(new Set(tiles.flatMap((fox) => neighborsOf(board, fox))))) {
        const {token} = board.tiles[tile];
        if (token !== null) {
            counts.set(token, (counts.get(token) ?? 0) + 1);
        }
    }
    return counts;
}

function countOtherAnimalsAround(board: Board, tiles: number[]): number[] {
    const counts = countAnimalsAround(board, tiles);
    counts.delete(AnimalToken.FOX);
    return Array.from(counts.values());
}

function countPairsAround(board: Board, tiles: number[]): number {
    return countOtherAnimalsAround(board, tiles).filter((count) => count >= 2).length;
}

function scorePerFox(score: (board: Board, fox: number) => number): (board: Board) => number {
    return (board) => sumBy(tilesWith(board, AnimalToken.FOX), (fox) => score(board, fox));
}

export const foxCards: Cards = {
    A: scorePerFox((board, fox) => countAnimalsAround(board, [fox]).size),
    B: scorePerFox((board, fox) => pointsFor([0, 3, 5, 7], countPairsAround(board, [fox]))),
    C: scorePerFox((board, fox) => Math.max(0, ...countOtherAnimalsAround(board, [fox]))),
    D: (board) => {
        const foxes = findAnimalGroups(board, AnimalToken.FOX).flat();
        const pairs = foxes.flatMap((fox) => neighborsOf(board, fox)
            .filter((other) => other > fox && board.tiles[other].token === AnimalToken.FOX)
            .map((other) => ({tiles: [fox, other], points: pointsFor([0, 5, 7, 9, 11], countPairsAround(board, [fox, other]))})));
        return bestSplitScore(foxes, pairs);
    },
};
