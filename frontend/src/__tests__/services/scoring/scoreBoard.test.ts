import {readdirSync, readFileSync} from "fs";
import {join} from "path";
import {describe, expect, test} from "vitest";
import {TileDetection} from "../../../services/scoring/board";
import {scoreDetections} from "../../../services/scoring/scoreBoard";
import {AnimalToken, HabitatType, ScoreCard} from "../../../types/cascadiaDomain";
import {Polygon} from "../../../types/perception";
import {GameScore} from "../../../types/scores";
import {BoardDescription, makeDetections} from "../../../testHelpers/makeDetections";

const FIXTURES = join(process.cwd(), "..", "fixtures");

interface RuleCase extends BoardDescription {
    card: string;
    name: string;
    expected: number;
}

const {cases}: { cases: RuleCase[] } = readJson("rule_cases.json");
const labelledBoards = readdirSync(join(FIXTURES, "boards")).sort();

function readJson(path: string) {
    return JSON.parse(readFileSync(join(FIXTURES, path), "utf8"));
}

/** `card` is an animal and a letter, such as `bear_a`, or `habitat_` and a habitat. */
function getCardScore(scores: GameScore, card: string): number {
    const [name, detail] = card.split("_");
    return name === "habitat" ? scores.habitats[detail as HabitatType] : scores.animal[detail.toUpperCase() as ScoreCard][name as AnimalToken];
}

describe("scoreDetections", () => {
    test.each(cases.map((ruleCase): [string, RuleCase] => [`${ruleCase.card}: ${ruleCase.name}`, ruleCase]))("follows the printed card, %s", (_, ruleCase) => {
        // arrange
        const detections = makeDetections(ruleCase);

        // act
        const scores = scoreDetections(detections);

        // assert
        expect(getCardScore(scores, ruleCase.card)).toBe(ruleCase.expected);
    });

    test.each(labelledBoards)("matches the scores counted by hand, %s", (file) => {
        // arrange
        const board: { scores: Record<string, number>; croppedMaskPredictions: TileDetection[] } = readJson(join("boards", file));

        // act
        const scores = scoreDetections(board.croppedMaskPredictions);

        // assert
        const found = Object.fromEntries(Object.keys(board.scores).map((card) => [card, getCardScore(scores, card)]));
        expect(found).toEqual(board.scores);
    });

    test.each([0.5, 1, 1.78])("gives the same scores for every rotation, photo stretched by %s", (stretch) => {
        // arrange
        const board: BoardDescription = {
            tokens: {bear: [[0, 0], [1, 0]], hawk: [[3, 0], [0, 3]], fox: [[1, 1]], wapiti: [[2, 0], [0, 1], [0, 2]]},
            empty: [[1, 2], [2, 1]],
            habitats: {river: [[1, 0], [0, 1]], forest: [[1, 1]]},
            sides: {"0,0": ["river", "river", "river", "forest", "forest", "forest"]},
        };
        const angles = Array.from({length: 24}, (_, i) => 15 * i);
        const expected = scoreDetections(makeDetections(board));

        // act
        const scores = angles.map((angle) => scoreDetections(makeDetections(board, {angle, stretch})));

        // assert
        expect(scores).toEqual(angles.map(() => expected));
    });

    test.each([0, 10, 20, 30, 40, 50])("keeps a board together on a steep photo, turned by %s degrees", (angle) => {
        // arrange
        const range = [-2, -1, 0, 1, 2];
        const forest = range.flatMap((q) => range.map((r): [number, number] => [q, r])).filter(([q, r]) => Math.abs(q + r) <= 2);
        const detections = makeDetections({habitats: {forest}}, {angle, tilt: 50});

        // act
        const scores = scoreDetections(detections);

        // assert
        expect(scores.habitats.forest).toBe(19);
    });

    test("does not fill a missing habitat with the other half", () => {
        // arrange
        const board = makeDetections({
            habitats: {forest: [[-1, 0], [0, -1], [1, -1]]},
            sides: {"0,0": ["forest", "forest", "forest", "river", "river", "river"]},
        });
        const withoutRiver = board.map((tile) => ({...tile, maskPredictions: tile.maskPredictions.filter(({label}) => label !== "river")}));

        // act
        const scores = scoreDetections(withoutRiver);

        // assert
        expect(scores.habitats.forest).toBe(3);
    });

    test("uses the token with the highest score", () => {
        // arrange
        const [bear] = makeDetections({tokens: {bear: [[0, 0]]}});
        const {polygon} = bear.maskPredictions.find(({label}) => label === "bear")!;
        const maskPredictions = [{label: "fox", score: 0.6, polygon}, ...bear.maskPredictions, {label: "hawk", score: 0.7, polygon}];

        // act
        const scores = scoreDetections([{...bear, maskPredictions}]);

        // assert
        expect(scores).toEqual(scoreDetections([bear]));
    });

    test("ignores a sure token without area", () => {
        // arrange
        const [bear] = makeDetections({tokens: {bear: [[0, 0]]}});
        const line = {label: "fox", score: 0.99, polygon: [[0.4, 0.4], [0.6, 0.6], [0.5, 0.5]] as Polygon};

        // act
        const scores = scoreDetections([{...bear, maskPredictions: [line, ...bear.maskPredictions]}]);

        // assert
        expect(scores).toEqual(scoreDetections([bear]));
    });

    test("uses the tile in the middle of the crop", () => {
        // arrange
        const board = makeDetections({tokens: {bear: [[0, 0], [1, 0]]}});
        const [otherTile] = makeDetections({empty: [[4, 0]]});
        const withOtherTile = {...board[0], maskPredictions: [...otherTile.maskPredictions, ...board[0].maskPredictions]};

        // act
        const scores = scoreDetections([withOtherTile, board[1]]);

        // assert
        expect(scores).toEqual(scoreDetections(board));
    });

    const withoutArea: [string, Polygon][] = [["empty", []], ["a line", [[0.4, 0.4], [0.6, 0.6]]], ["a point", [[0.5, 0.5], [0.5, 0.5], [0.5, 0.5], [0.5, 0.5]]]];
    test.each(withoutArea)("skips a tile whose outline is %s", (_, polygon) => {
        // arrange
        const board = makeDetections({tokens: {bear: [[0, 0], [1, 0]]}});
        const flatTile = {...board[0], maskPredictions: [{label: "tile", score: 0.9, polygon}]};

        // act
        const scores = scoreDetections([flatTile, ...board]);

        // assert
        expect(scores).toEqual(scoreDetections(board));
    });

    test("gives 0 without tiles", () => {
        // act
        const scores = scoreDetections([]);

        // assert
        expect([...Object.values(scores.habitats), ...Object.values(scores.animal).flatMap(Object.values)]).toEqual(Array(25).fill(0));
    });

    test("skips a detection without a tile", () => {
        // arrange
        const board = makeDetections({tokens: {bear: [[0, 0], [1, 0]]}});
        const withoutTile = {...board[0], maskPredictions: board[0].maskPredictions.filter(({label}) => label !== "tile")};

        // act
        const scores = scoreDetections([withoutTile, ...board]);

        // assert
        expect(scores).toEqual(scoreDetections(board));
    });

    test("scores 30 elk in one compact herd without delay", () => {
        // arrange
        const herd = Array.from({length: 30}, (_, i): [number, number] => [i % 6, Math.floor(i / 6)]);
        const detections = makeDetections({tokens: {wapiti: herd}});
        const start = performance.now();

        // act
        scoreDetections(detections);

        // assert
        expect(performance.now() - start).toBeLessThan(1000);
    });
});
