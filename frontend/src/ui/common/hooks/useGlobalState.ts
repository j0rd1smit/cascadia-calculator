import { useGlobalState } from '../state/GlobalStateProvider';
import {
    setPlayerImage,
    setNPlayers,
    openImageUploadModal,
    closeImageUploadModal,
    setImageUploadModalFile,
    openResultInspectionModal,
    closeResultInspectionModal,
    setPlayerGameScore,
    setActiveScoreCard, setPlayerPrediction
} from '../state/actions';
import {GameScore} from "../../../types/scores";
import {OptionalPlayerPrediction} from "../../../types/globalState";
import {AnimalToken, HabitatType, ScoreCard} from "../../../types/cascadiaDomain";
import {OptionalFile} from "../../../types/miscellaneous";

export default function useApplicationState() {
    const { state, dispatch } = useGlobalState();

    // State Selectors
    const nPlayers = state.nPlayers;
    const playerImages = state.playerImages;
    const imageUploadModal = state.imageUploadModal;
    const resultInspectionModal = state.resultInspectionModal;
    const playerGameScores = state.playerGameScores;
    const playerPredictions = state.playerPredictions;

    const setAnimalScore = (playerIndex: number, scoreCard: ScoreCard, animalToken: AnimalToken, value: number) => {
        if (value < 0) {
            value = 0;
        }

        const newPlayerGameScores = [...playerGameScores];
        newPlayerGameScores[playerIndex].animal[scoreCard][animalToken] = value;
        dispatch(setPlayerGameScore(newPlayerGameScores[playerIndex], playerIndex));
    }

    const setHabitatScore = (playerIndex: number, habitat: HabitatType, value: number) => {
        if (value < 0) {
            value = 0;
        }

        const newPlayerGameScores = [...playerGameScores];

        newPlayerGameScores[playerIndex].habitats[habitat] = value;
        dispatch(setPlayerGameScore(newPlayerGameScores[playerIndex], playerIndex));
    }

    const setNatureTokenScore = (playerIndex: number, value: number) => {
        if (value < 0) {
            value = 0;
        }

        const newPlayerGameScores = [...playerGameScores];
        newPlayerGameScores[playerIndex].natureTokenPoints = value;
        dispatch(setPlayerGameScore(newPlayerGameScores[playerIndex], playerIndex));
    }

    const setLandmarkScore = (playerIndex: number, value: number) => {
        if (value < 0) {
            value = 0;
        }

        const newPlayerGameScores = [...playerGameScores];
        newPlayerGameScores[playerIndex].landmarkPoints = value;
        dispatch(setPlayerGameScore(newPlayerGameScores[playerIndex], playerIndex));
    }


    return {
        nPlayers,
        playerImages,
        imageUploadModal,
        resultInspectionModal,
        playerGameScores,
        playerPredictions,
        activeScoreCards: state.activeScoreCards,
        setPlayerImage: (image: OptionalFile, index: number) => dispatch(setPlayerImage(image, index)),
        setNPlayers: (nPlayers: number) => dispatch(setNPlayers(nPlayers)),
        openImageUploadModal: (playerIndex: number) => dispatch(openImageUploadModal(playerIndex)),
        closeImageUploadModal: () => dispatch(closeImageUploadModal()),
        setImageUploadModalFile: (file: OptionalFile) => dispatch(setImageUploadModalFile(file)),
        openResultInspectionModal: (playerIndex: number) => dispatch(openResultInspectionModal(playerIndex)),
        closeResultInspectionModal: () => dispatch(closeResultInspectionModal()),
        setPlayerGameScore: (result: GameScore, index: number) => dispatch(setPlayerGameScore(result, index)),
        setAnimalScore,
        setHabitatScore,
        setNatureTokenScore,
        setLandmarkScore,
        setActiveScoreCard: (animalToken: AnimalToken, scoreCard: ScoreCard) => dispatch(setActiveScoreCard(animalToken, scoreCard)),
        setPlayerPrediction: (prediction: OptionalPlayerPrediction, index: number) => dispatch(setPlayerPrediction(prediction, index)),
    };
};