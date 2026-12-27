import {AnimalToken} from "../../../types/cascadiaDomain";
import {Board} from "../board";
import {findAnimalGroups} from "../groups";
import {Cards, pointsFor, sumBy} from "./cards";

function groupSizes(board: Board): number[] {
    return findAnimalGroups(board, AnimalToken.BEAR).map((group) => group.length);
}

function countOfSize(board: Board, size: number): number {
    return groupSizes(board).filter((other) => other === size).length;
}

const ALL_SIZES_BONUS = 3;

export const bearCards: Cards = {
    A: (board) => pointsFor([0, 4, 11, 19, 27], countOfSize(board, 2)),
    B: (board) => 10 * countOfSize(board, 3),
    C: (board) => {
        const sizes = groupSizes(board);
        const hasAllSizes = [1, 2, 3].every((size) => sizes.includes(size));
        return sumBy(sizes, (size) => pointsFor([0, 2, 5, 8, 0], size)) + (hasAllSizes ? ALL_SIZES_BONUS : 0);
    },
    D: (board) => sumBy(groupSizes(board), (size) => pointsFor([0, 0, 5, 8, 13, 0], size)),
};
