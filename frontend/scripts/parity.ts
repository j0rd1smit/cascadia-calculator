// Compares every stage of the TypeScript scorer with what training/scripts/export_parity.py wrote.
// npx tsx scripts/parity.ts <folder>
import {readdirSync, readFileSync} from "fs";
import {join} from "path";
import {readBoard, TileDetection} from "../src/services/scoring/board";
import {scoreBoard} from "../src/services/scoring/scoreBoard";
import {compare} from "./compare";

const folder = process.argv[2];
const files = readdirSync(folder).filter((file) => file.endsWith(".json")).sort();
let failed = 0;
let slowest = 0;
for (const file of files) {
    const expected: { detections: TileDetection[]; tiles: unknown[]; scores: unknown } = JSON.parse(readFileSync(join(folder, file), "utf8"));
    const start = performance.now();
    const board = readBoard(expected.detections);
    const scores = scoreBoard(board);
    slowest = Math.max(slowest, performance.now() - start);

    const tiles = board.tiles.map(({token, center, neighbors, habitatOnSide}) => ({token, center, neighbors, habitatOnSide}));
    const differences = compare({tiles: expected.tiles, scores: expected.scores}, {tiles, scores});
    if (differences.length > 0) {
        failed += 1;
        console.log(`${file}: ${differences.length} differences, first: ${differences[0]}`);
    }
}
console.log(`${files.length} boards, ${failed} different, slowest ${slowest.toFixed(0)} ms`);
process.exitCode = failed > 0 || files.length === 0 ? 1 : 0;
