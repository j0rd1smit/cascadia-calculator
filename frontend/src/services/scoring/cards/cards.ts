import {ScoreCard} from "../../../types/cascadiaDomain";
import {Board} from "../board";

/** One animal's scoring cards. */
export type Cards = Record<ScoreCard, (board: Board) => number>;

/** `points[count]`, or the last entry above that. */
export function pointsFor(points: readonly number[], count: number): number {
    return points[Math.min(count, points.length - 1)];
}

export function sumBy<T>(items: readonly T[], valueOf: (item: T) => number): number {
    return items.reduce((sum, item) => sum + valueOf(item), 0);
}
