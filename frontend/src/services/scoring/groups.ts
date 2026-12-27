import {AnimalToken} from "../../types/cascadiaDomain";
import {Board} from "./board";

export function tilesWith(board: Board, animal: AnimalToken): number[] {
    return board.tiles.flatMap((tile, i) => (tile.token === animal ? [i] : []));
}

export function neighborsOf(board: Board, tile: number): number[] {
    return board.tiles[tile].neighbors.filter((neighbor): neighbor is number => neighbor !== null);
}

/** Groups of tiles with the same animal next to each other. */
export function findAnimalGroups(board: Board, animal: AnimalToken): number[][] {
    return findConnected(tilesWith(board, animal), (tile) =>
        neighborsOf(board, tile).filter((neighbor) => board.tiles[neighbor].token === animal)
    );
}

export function findConnected(tiles: number[], linksOf: (tile: number) => number[]): number[][] {
    const visited = new Set<number>();
    const groups: number[][] = [];
    for (const start of tiles) {
        if (visited.has(start)) {
            continue;
        }
        visited.add(start);
        const group = [start];
        // The loop also visits the tiles that are added on the way.
        for (const tile of group) {
            for (const other of linksOf(tile)) {
                if (!visited.has(other)) {
                    visited.add(other);
                    group.push(other);
                }
            }
        }
        groups.push(group);
    }
    return groups;
}
