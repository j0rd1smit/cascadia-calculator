import {ApplicationState} from '../../../types/globalState';
import { ApplicationActions, ActionTypes } from './actions';

export const globalStateReducer = (state: ApplicationState, action: ApplicationActions): ApplicationState => {
    switch (action.type) {
        case ActionTypes.SET_PLAYER_IMAGE:
            return { ...state, playerImages: replaceAt(state.playerImages, action.payload.index, action.payload.image) };
        case ActionTypes.SET_PLAYER_GAME_SCORE:
            return { ...state, playerGameScores: replaceAt(state.playerGameScores, action.payload.index, action.payload.result) };
        case ActionTypes.SET_N_PLAYERS:
            return { ...state, nPlayers: action.payload.nPlayers };
        case ActionTypes.OPEN_IMAGE_UPLOAD_MODAL:
            return { ...state, imageUploadModal: { ...state.imageUploadModal, isOpen: true, playerIndex: action.payload.playerIndex }};
        case ActionTypes.CLOSE_IMAGE_UPLOAD_MODAL:
            return { ...state, imageUploadModal: { ...state.imageUploadModal, isOpen: false, file: undefined}};
        case ActionTypes.SET_IMAGE_UPLOAD_MODAL_FILE:
            return { ...state, imageUploadModal: { ...state.imageUploadModal, file: action.payload.file }};
        case ActionTypes.OPEN_RESULT_INSPECTION_MODAL:
            return { ...state, resultInspectionModal: { ...state.resultInspectionModal, isOpen: true, playerIndex: action.payload.playerIndex }};
        case ActionTypes.CLOSE_RESULT_INSPECTION_MODAL:
            return { ...state, resultInspectionModal: { ...state.resultInspectionModal, isOpen: false }};
        case ActionTypes.SET_ACTIVE_SCORE_CARD:
            return { ...state, activeScoreCards: { ...state.activeScoreCards, [action.payload.animalToken]: action.payload.scoreCard }};
        case ActionTypes.SET_PLAYER_PREDICTION:
            return { ...state, playerPredictions: replaceAt(state.playerPredictions, action.payload.index, action.payload.prediction) };
        default:
            return state;
    }
};

const replaceAt = <T extends unknown[]>(items: T, index: number, value: T[number]): T => {
    if (index < 0 || index >= items.length) {
        throw new Error(`Invalid player index: ${index}`);
    }
    const copy = [...items] as T;
    copy[index] = value;
    return copy;
}
