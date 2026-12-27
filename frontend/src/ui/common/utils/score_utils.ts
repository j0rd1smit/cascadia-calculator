import {GameScore} from "../../../types/scores";
import {range, sum, uniq} from "lodash";
import {AnimalToken, HabitatType, ScoreCard} from "../../../types/cascadiaDomain";
import {ActiveScoreCards} from "../../../types/globalState";

interface HabitatScore {
    score: number;
    bonusScore: number;
}

interface PlayerScore {
    [AnimalToken.BEAR]: number;
    [AnimalToken.WAPITI]: number;
    [AnimalToken.HAWK]: number;
    [AnimalToken.FOX]: number;
    [AnimalToken.SALMON]: number;
    totalAnimalScore: number;

    [HabitatType.FOREST]: HabitatScore;
    [HabitatType.MOUNTAIN]: HabitatScore;
    [HabitatType.PRAIRIE]: HabitatScore;
    [HabitatType.RIVER]: HabitatScore;
    [HabitatType.WETLAND]: HabitatScore;
    totalHabitatScore: number;

    natureTokenScore: number;
    landmarkScore: number;

    totalScore: number;
}

export function calcPlayerDisplayScores(predictionResult: GameScore[], activeScoreCards: ActiveScoreCards, nPlayers: number): PlayerScore[] {
    const habitatBonusScores = calcAllHabitatBonusScores(predictionResult, nPlayers);

    return range(nPlayers).map((playerIndex) => {
        const result = predictionResult[playerIndex];
        const playerScore = createEmptyPlayerScore();

        playerScore.totalAnimalScore = calcTotalAnimalScore(result, activeScoreCards);
        playerScore.totalHabitatScore = sum(Object.values(HabitatType).map((habitatType) => result.habitats[habitatType] + habitatBonusScores[habitatType][playerIndex]));
        playerScore.natureTokenScore = result.natureTokenPoints;
        playerScore.landmarkScore = result.landmarkPoints;
        playerScore.totalScore = playerScore.totalAnimalScore + playerScore.totalHabitatScore + playerScore.natureTokenScore + result.landmarkPoints;

        for (const animal of Object.values(AnimalToken)) {
            playerScore[animal] = result.animal[activeScoreCards[animal]][animal];
        }

        for (const habitatType of Object.values(HabitatType)) {
            const habitatScore = result.habitats[habitatType];
            const bonusScore = habitatBonusScores[habitatType][playerIndex];
            playerScore[habitatType] = {score: habitatScore, bonusScore};
        }

        return playerScore;
    });
}

function createEmptyPlayerScore(): PlayerScore {
    return {
        [AnimalToken.BEAR]: 0,
        [AnimalToken.WAPITI]: 0,
        [AnimalToken.HAWK]: 0,
        [AnimalToken.FOX]: 0,
        [AnimalToken.SALMON]: 0,
        totalAnimalScore: 0,

        [HabitatType.FOREST]: {score: 0, bonusScore: 0},
        [HabitatType.MOUNTAIN]: {score: 0, bonusScore: 0},
        [HabitatType.PRAIRIE]: {score: 0, bonusScore: 0},
        [HabitatType.RIVER]: {score: 0, bonusScore: 0},
        [HabitatType.WETLAND]: {score: 0, bonusScore: 0},
        totalHabitatScore: 0,

        natureTokenScore: 0,
        landmarkScore: 0,

        totalScore: 0,
    };
}

export function calcTotalAnimalScore(predictionResult: GameScore, activeScoreCards: ActiveScoreCards): number {
    let score = 0;

    for (const animal of Object.values(AnimalToken)) {
        const scoreCard = activeScoreCards[animal] as ScoreCard;
        score += predictionResult.animal[scoreCard][animal];
    }

    return score;
}

export function calcAllHabitatBonusScores(predictionResults: GameScore[], nPlayers: number): Record<HabitatType, number[]> {
    const allScores = {} as Record<HabitatType, number[]>;

    for (const habitatType of Object.values(HabitatType)) {
        const habitatScores = predictionResults.slice(0, nPlayers).map((result) => result.habitats[habitatType]);
        allScores[habitatType] = calcBonusScores(habitatScores);
    }

    return allScores;
}

/** The bonus for the largest corridor of one habitat, per player. A player without the habitat never gets one. */
export function calcBonusScores(scores: number[]): number[] {
    if (scores.length === 1) {
        return scores.map((score) => (score >= 7 ? 2 : 0));
    }

    const [largest, secondLargest] = uniq(scores.filter((score) => score > 0)).sort((a, b) => b - a);
    const countWith = (score: number) => scores.filter((other) => other === score).length;

    if (scores.length === 2) {
        const bonus = countWith(largest) === 1 ? 2 : 1;
        return scores.map((score) => (score === largest ? bonus : 0));
    }

    const isSoleWinner = countWith(largest) === 1;
    const bonusForLargest = isSoleWinner ? 3 : countWith(largest) === 2 ? 2 : 1;
    const bonusForSecond = isSoleWinner && countWith(secondLargest) === 1 ? 1 : 0;
    return scores.map((score) => {
        if (score === largest) {
            return bonusForLargest;
        }
        return score === secondLargest ? bonusForSecond : 0;
    });
}
