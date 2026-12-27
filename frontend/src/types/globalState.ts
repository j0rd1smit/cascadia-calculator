import {GameScore} from "./scores";
import {AnimalToken, ScoreCard} from "./cascadiaDomain";
import {OptionalFile} from "./miscellaneous";
import {PlayerPrediction} from "./resultInspection";


export interface ImageUploadModalState {
    isOpen: boolean;
    playerIndex: number;
    file: OptionalFile;
}

export interface ResultInspectionModalState {
    isOpen: boolean;
    playerIndex: number;
}

export interface ActiveScoreCards {
    [AnimalToken.BEAR]: ScoreCard.A | ScoreCard.B | ScoreCard.C | ScoreCard.D;
    [AnimalToken.FOX]: ScoreCard.A | ScoreCard.B | ScoreCard.C | ScoreCard.D;
    [AnimalToken.HAWK]: ScoreCard.A | ScoreCard.B | ScoreCard.C | ScoreCard.D;
    [AnimalToken.SALMON]: ScoreCard.A | ScoreCard.B | ScoreCard.C | ScoreCard.D;
    [AnimalToken.WAPITI]: ScoreCard.A | ScoreCard.B | ScoreCard.C | ScoreCard.D;
}



export type PlayerImages = [OptionalFile, OptionalFile, OptionalFile, OptionalFile, OptionalFile, OptionalFile];
export type PlayerGameScores =  [GameScore, GameScore, GameScore, GameScore, GameScore, GameScore];
export type OptionalPlayerPrediction = PlayerPrediction | undefined;
type PlayerPredictions = [OptionalPlayerPrediction, OptionalPlayerPrediction, OptionalPlayerPrediction, OptionalPlayerPrediction, OptionalPlayerPrediction, OptionalPlayerPrediction];

export interface ApplicationState {
    nPlayers: number;
    playerImages: PlayerImages;
    playerPredictions: PlayerPredictions;
    playerGameScores: PlayerGameScores;
    imageUploadModal: ImageUploadModalState;
    resultInspectionModal: ResultInspectionModalState;
    activeScoreCards: ActiveScoreCards;
}

