import {GameScore} from "./scores";
import {PlayerPrediction} from "./resultInspection";

export type TwoDPoint = [number, number];
export type Polygon = TwoDPoint[];


export interface PredictionResult {
    gameScore: GameScore;
    playerPrediction: PlayerPrediction;
}