import MaskPrediction from "../services/perception/maskPrediction";

export interface PlayerPrediction {
    habitatMasks: MaskPrediction[];
    animalMasks: MaskPrediction[];
}

