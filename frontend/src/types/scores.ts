import {AnimalToken, HabitatType, ScoreCard} from "./cascadiaDomain";



export interface HabitatsScores {
    [HabitatType.FOREST]: number;
    [HabitatType.MOUNTAIN]: number;
    [HabitatType.PRAIRIE]: number;
    [HabitatType.RIVER]: number;
    [HabitatType.WETLAND]: number;
}

export interface AnimalScores {
    [AnimalToken.BEAR]: number;
    [AnimalToken.WAPITI]: number;
    [AnimalToken.HAWK]: number;
    [AnimalToken.FOX]: number;
    [AnimalToken.SALMON]: number;
}

export interface Animals {
    [ScoreCard.A]: AnimalScores;
    [ScoreCard.B]: AnimalScores;
    [ScoreCard.C]: AnimalScores;
    [ScoreCard.D]: AnimalScores;
}

export interface GameScore {
    habitats: HabitatsScores;
    animal: Animals;
    natureTokenPoints: number;
    landmarkPoints: number;
}










