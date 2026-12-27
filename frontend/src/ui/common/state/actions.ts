import {OptionalFile} from "../../../types/miscellaneous";
import {GameScore} from "../../../types/scores";
import {OptionalPlayerPrediction} from "../../../types/globalState";
import {AnimalToken, ScoreCard} from "../../../types/cascadiaDomain";


export enum ActionTypes {
    SET_PLAYER_IMAGE = 'SET_PLAYER_IMAGE',
    SET_N_PLAYERS = 'SET_N_PLAYERS',
    OPEN_IMAGE_UPLOAD_MODAL = 'OPEN_IMAGE_UPLOAD_MODAL',
    CLOSE_IMAGE_UPLOAD_MODAL = 'CLOSE_IMAGE_UPLOAD_MODAL',
    SET_IMAGE_UPLOAD_MODAL_FILE = 'SET_IMAGE_UPLOAD_MODAL_FILE',
    SET_PLAYER_GAME_SCORE = 'SET_PLAYER_GAME_SCORE',
    OPEN_RESULT_INSPECTION_MODAL = 'OPEN_RESULT_INSPECTION_MODAL',
    CLOSE_RESULT_INSPECTION_MODAL = 'CLOSE_RESULT_INSPECTION_MODAL',
    SET_ACTIVE_SCORE_CARD = 'SET_ACTIVE_SCORE_CARD',
    SET_PLAYER_PREDICTION = 'SET_PLAYER_PREDICTION',
}

interface SetPlayerImageAction {
    type: ActionTypes.SET_PLAYER_IMAGE;
    payload: { image: OptionalFile; index: number };
}

interface SetPlayerGameScoreAction {
    type: ActionTypes.SET_PLAYER_GAME_SCORE;
    payload: { result: GameScore; index: number };

}

interface SetNPlayersAction {
    type: ActionTypes.SET_N_PLAYERS;
    payload: { nPlayers: number };
}

interface OpenImageUploadModalAction {
    type: ActionTypes.OPEN_IMAGE_UPLOAD_MODAL;
    payload: { playerIndex: number };
}

interface CloseImageUploadModalAction {
    type: ActionTypes.CLOSE_IMAGE_UPLOAD_MODAL;
}

interface SetImageUploadModalFileAction {
    type: ActionTypes.SET_IMAGE_UPLOAD_MODAL_FILE;
    payload: { file: OptionalFile };
}

interface OpenResultInspectionModalAction {
    type: ActionTypes.OPEN_RESULT_INSPECTION_MODAL;
    payload: { playerIndex: number };
}

interface CloseResultInspectionModalAction {
    type: ActionTypes.CLOSE_RESULT_INSPECTION_MODAL;
}

interface SetActiveScoreCardAction {
    type: ActionTypes.SET_ACTIVE_SCORE_CARD;
    payload: { animalToken: AnimalToken; scoreCard: ScoreCard };
}

interface SetPlayerPredictionAction {
    type: ActionTypes.SET_PLAYER_PREDICTION;
    payload: { prediction: OptionalPlayerPrediction; index: number }
}

export type ApplicationActions =
    | SetPlayerImageAction
    | SetNPlayersAction
    | OpenImageUploadModalAction
    | CloseImageUploadModalAction
    | SetImageUploadModalFileAction
    | OpenResultInspectionModalAction
    | CloseResultInspectionModalAction
    | SetPlayerGameScoreAction
    | SetActiveScoreCardAction
    | SetPlayerPredictionAction;

export const setPlayerImage = (image: OptionalFile, index: number): SetPlayerImageAction => ({
    type: ActionTypes.SET_PLAYER_IMAGE,
    payload: { image, index },
});

export const setPlayerGameScore = (result: GameScore, index: number): SetPlayerGameScoreAction => ({
    type: ActionTypes.SET_PLAYER_GAME_SCORE,
    payload: { result, index },
});

export const setNPlayers = (nPlayers: number): SetNPlayersAction => ({
    type: ActionTypes.SET_N_PLAYERS,
    payload: { nPlayers },
});

export const openImageUploadModal = (playerIndex: number): OpenImageUploadModalAction => ({
    type: ActionTypes.OPEN_IMAGE_UPLOAD_MODAL,
    payload: { playerIndex },
});

export const closeImageUploadModal = (): CloseImageUploadModalAction => ({
    type: ActionTypes.CLOSE_IMAGE_UPLOAD_MODAL,
});

export const setImageUploadModalFile = (file: OptionalFile): SetImageUploadModalFileAction => ({
    type: ActionTypes.SET_IMAGE_UPLOAD_MODAL_FILE,
    payload: { file },
});

export const openResultInspectionModal = (playerIndex: number): OpenResultInspectionModalAction => ({
    type: ActionTypes.OPEN_RESULT_INSPECTION_MODAL,
    payload: { playerIndex },
});

export const closeResultInspectionModal = (): CloseResultInspectionModalAction => ({
    type: ActionTypes.CLOSE_RESULT_INSPECTION_MODAL,
});

export const setActiveScoreCard = (animalToken: AnimalToken, scoreCard: ScoreCard): SetActiveScoreCardAction => ({
    type: ActionTypes.SET_ACTIVE_SCORE_CARD,
    payload: { animalToken, scoreCard }
});

export const setPlayerPrediction = (prediction: OptionalPlayerPrediction, index: number): SetPlayerPredictionAction => ({
    type: ActionTypes.SET_PLAYER_PREDICTION,
    payload: { prediction, index }
});

