import {HabitatType} from "../../types/cascadiaDomain";
import {Board} from "./board";
import {findConnected} from "./groups";

/** The number of tiles in the largest corridor. A lone tile is a corridor of 1. */
export function largestCorridor(board: Board, habitat: HabitatType): number {
    const tiles = board.tiles.flatMap((tile, i) => (tile.habitats.includes(habitat) ? [i] : []));
    const corridors = findConnected(tiles, (tile) =>
        board.tiles[tile].neighbors.flatMap((neighbor, side) => {
            const isConnected = neighbor !== null
                && board.tiles[tile].habitatOnSide[side] === habitat
                && board.tiles[neighbor].habitatOnSide[(side + 3) % 6] === habitat;
            return isConnected ? [neighbor] : [];
        })
    );
    return Math.max(0, ...corridors.map((corridor) => corridor.length));
}
