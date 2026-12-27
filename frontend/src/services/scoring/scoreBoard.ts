import {AnimalToken, HabitatType, ScoreCard} from "../../types/cascadiaDomain";
import {AnimalScores, GameScore, HabitatsScores} from "../../types/scores";
import {Board, readBoard, TileDetection} from "./board";
import {bearCards} from "./cards/bear";
import {Cards} from "./cards/cards";
import {elkCards} from "./cards/elk";
import {foxCards} from "./cards/fox";
import {hawkCards} from "./cards/hawk";
import {salmonCards} from "./cards/salmon";
import {largestCorridor} from "./corridors";

const CARDS: Record<AnimalToken, Cards> = {
    [AnimalToken.BEAR]: bearCards,
    [AnimalToken.WAPITI]: elkCards,
    [AnimalToken.HAWK]: hawkCards,
    [AnimalToken.FOX]: foxCards,
    [AnimalToken.SALMON]: salmonCards,
};

/** The score of every habitat and every scoring card. */
export function scoreDetections(detections: readonly TileDetection[]): GameScore {
    return scoreBoard(readBoard(detections));
}

export function scoreBoard(board: Board): GameScore {
    const scoreAnimals = (card: ScoreCard) => mapEnum(AnimalToken, (animal) => CARDS[animal][card](board)) as AnimalScores;

    return {
        habitats: mapEnum(HabitatType, (habitat) => largestCorridor(board, habitat)) as HabitatsScores,
        animal: mapEnum(ScoreCard, scoreAnimals),
        natureTokenPoints: 0,
        landmarkPoints: 0,
    };
}

function mapEnum<K extends string, V>(keys: Record<string, K>, valueOf: (key: K) => V): Record<K, V> {
    return Object.fromEntries(Object.values(keys).map((key) => [key, valueOf(key)])) as Record<K, V>;
}
