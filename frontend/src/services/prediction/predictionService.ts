import {PredictionResult} from "../../types/perception";
import {scoreDetections} from "../scoring/scoreBoard";
import OnnxCroppedImageSegmentationModel, {
    onIntermediateResultCroppedImageSegmentationModel
} from "../perception/onnxCroppedImageSegmentationModel";
import NoTileDetectedError from "../perception/exceptions/noTileDetectedError";
import OnnxBboxModel from "../perception/onnxBboxModel";
import OnnxMultiSegmentationModel from "../perception/onnxMultiSegmentationModel";
import FailedToLoadModelsError from "../perception/exceptions/failedToLoadModelsError";
import * as constants from "../../constants";
import CroppedMaskPrediction from "../perception/croppedMaskPrediction";
import ScoreCalculationError from "../perception/exceptions/scoreCalculationError";
import {GameScore} from "../../types/scores";
import {AnimalToken, HabitatType, OtherGameObjects} from "../../types/cascadiaDomain";


class PredictionService {
    private model: Promise<OnnxCroppedImageSegmentationModel> | null = null;
    private readonly onIntermittentPrediction: onIntermediateResultCroppedImageSegmentationModel;

    constructor(
        onIntermittentPrediction: onIntermediateResultCroppedImageSegmentationModel
    ) {
        this.onIntermittentPrediction = onIntermittentPrediction
    }

    /** A photo can arrive while the models are still loading, so every caller shares the same load. */
    public async loadModels(): Promise<void> {
        await this.getModel();
    }

    private getModel(): Promise<OnnxCroppedImageSegmentationModel> {
        this.model ??= this.downloadModels().catch((e) => {
            console.error(e);
            this.model = null;
            throw new FailedToLoadModelsError("Failed to load models");
        });
        return this.model;
    }

    private async downloadModels(): Promise<OnnxCroppedImageSegmentationModel> {
        const bboxModel = await OnnxBboxModel.load(
            modelUrl(constants.TILE_CROPPER_FILE),
            modelUrl(constants.NMS_FILE),
            [constants.TILE_CROPPER_LABEL],
        );
        await bboxModel.warmup();
        const multiSegmentationModel = await OnnxMultiSegmentationModel.load(
            [
                modelUrl(constants.OBJECT_MASKER_FILE),
                modelUrl(constants.HABITAT_MASKER_FILE),
            ],
            modelUrl(constants.NMS_FILE),
            modelUrl(constants.MASK_HEAD_FILE),
            [
                constants.OBJECT_MASKER_LABELS,
                constants.HABITAT_MASKER_LABELS,
            ]
        );
        return new OnnxCroppedImageSegmentationModel(bboxModel, multiSegmentationModel, constants.TILE_CROPPER_LABEL, this.onIntermittentPrediction);
    }

    public async predict(file: File, scoreThreshold: number): Promise<PredictionResult> {
        const model = await this.getModel();
        const predictions = await model.predict(file, scoreThreshold);

        if (predictions.length === 0) {
            throw new NoTileDetectedError("No tile detected");
        }

        const gameScore = score(predictions);


        const maskPredictions = predictions.flatMap((prediction) => prediction.maskPredictionsOriginalImage);
        // TODO: replace this with enum.
        const habitatLabels = [HabitatType.FOREST, HabitatType.MOUNTAIN, HabitatType.RIVER, HabitatType.WETLAND, HabitatType.PRAIRIE] as string[];
        const habitatMasks = maskPredictions.filter((maskPrediction) => maskPrediction.label !== OtherGameObjects.TILE && habitatLabels.includes(maskPrediction.label));

        const animalLabels = [AnimalToken.BEAR, AnimalToken.WAPITI, AnimalToken.FOX, AnimalToken.HAWK, AnimalToken.SALMON] as string[];
        const animalMasks = maskPredictions.filter((maskPrediction) => maskPrediction.label !== OtherGameObjects.TILE && animalLabels.includes(maskPrediction.label));

        return {
            gameScore,
            playerPrediction: {
                habitatMasks,
                animalMasks
            }
        }
    }
}

function modelUrl(file: string): string {
    return `${import.meta.env.BASE_URL}onnx/${file}`;
}

function score(predictions: CroppedMaskPrediction[]): GameScore {
    try {
        return scoreDetections(predictions);
    } catch (e) {
        console.error(e);
        throw new ScoreCalculationError("Failed to score the detections");
    }
}

export default PredictionService;
