import {ApplicationState} from "../../../types/globalState";
import {cloneDeep} from "lodash";
import {GameScore} from "../../../types/scores";
import {AnimalToken, HabitatType, ScoreCard} from "../../../types/cascadiaDomain";


const EMPTY_GAME_SCORE: GameScore = {
    habitats: {
        [HabitatType.FOREST]: 0,
        [HabitatType.MOUNTAIN]: 0,
        [HabitatType.PRAIRIE]: 0,
        [HabitatType.RIVER]: 0,
        [HabitatType.WETLAND]: 0,
    },
    animal: {
        [ScoreCard.A]: {
            [AnimalToken.BEAR]: 0,
            [AnimalToken.FOX]: 0,
            [AnimalToken.HAWK]: 0,
            [AnimalToken.SALMON]: 0,
            [AnimalToken.WAPITI]: 0,
        },
        [ScoreCard.B]: {
            [AnimalToken.BEAR]: 0,
            [AnimalToken.FOX]: 0,
            [AnimalToken.HAWK]: 0,
            [AnimalToken.SALMON]: 0,
            [AnimalToken.WAPITI]: 0,
        },
        [ScoreCard.C]: {
            [AnimalToken.BEAR]: 0,
            [AnimalToken.FOX]: 0,
            [AnimalToken.HAWK]: 0,
            [AnimalToken.SALMON]: 0,
            [AnimalToken.WAPITI]: 0,
        },
        [ScoreCard.D]: {
            [AnimalToken.BEAR]: 0,
            [AnimalToken.FOX]: 0,
            [AnimalToken.HAWK]: 0,
            [AnimalToken.SALMON]: 0,
            [AnimalToken.WAPITI]: 0,
        }
    },
    natureTokenPoints: 0,
    landmarkPoints: 0,
};
export const INIT_STATE: ApplicationState = {
    nPlayers: 2,
    playerImages: [undefined, undefined, undefined, undefined, undefined, undefined],
    playerPredictions: [undefined, undefined, undefined, undefined, undefined, undefined],

    playerGameScores: [cloneDeep(EMPTY_GAME_SCORE), cloneDeep(EMPTY_GAME_SCORE), cloneDeep(EMPTY_GAME_SCORE), cloneDeep(EMPTY_GAME_SCORE), cloneDeep(EMPTY_GAME_SCORE), cloneDeep(EMPTY_GAME_SCORE)],
    imageUploadModal: {
        isOpen: false,
        playerIndex: 0,
        file: undefined,
    },
    resultInspectionModal: {
        isOpen: false,
        playerIndex: 0,
    },
    activeScoreCards: {
        [AnimalToken.BEAR]: ScoreCard.A,
        [AnimalToken.FOX]: ScoreCard.A,
        [AnimalToken.HAWK]: ScoreCard.A,
        [AnimalToken.SALMON]: ScoreCard.A,
        [AnimalToken.WAPITI]: ScoreCard.A,
    }
};