import PredictionService from "./predictionService";
import FailedToLoadModelsError from "../perception/exceptions/failedToLoadModelsError";
import PredictionError from "../perception/exceptions/predictionError";
import ScoreCalculationError from "../perception/exceptions/scoreCalculationError";
import NoTileDetectedError from "../perception/exceptions/noTileDetectedError";
import WorkerMessages from "../perception/workerMessages";
import {PredictionResult} from "../../types/perception";
import CroppedMaskPrediction from "../perception/croppedMaskPrediction";


const sendModelLoadedSuccessfulMessage = (): void => {
    self.postMessage({
        type: WorkerMessages.SUCCESSFUL_LOAD_MODELS_RESULT,
    })
}

const sentWorkerErrorMessage = (message: string): void => {
    self.postMessage({
        type: WorkerMessages.WORKER_ERROR,
        content: message,
    })
}

const sendResultMessage = (predictionResult: PredictionResult): void => {
    self.postMessage({
        type: WorkerMessages.INFERENCE_REQUEST_RESULT,
        content: predictionResult,
    })
}


const sendIntermediateResult = (croppedMaskPrediction: CroppedMaskPrediction, index: number, total: number): void => {
    const maskPredictions = croppedMaskPrediction.maskPredictionsOriginalImage;
    self.postMessage({
        type: WorkerMessages.INFERENCE_REQUEST_INTERMEDIATE_RESULT,
        content: {
            index,
            total,
            maskPredictions,
        }
    })
}
const predictionService = new PredictionService(sendIntermediateResult);

self.onmessage = async (e: MessageEvent) => {
    try {
        const {type, content} = e.data;
        switch (type) {
            case WorkerMessages.LOAD_MODELS_REQUEST:
                await predictionService.loadModels();
                sendModelLoadedSuccessfulMessage();
                break;
            case WorkerMessages.INFERENCE_REQUEST: {
                const {file, scoreThreshold} = content;
                const result = await predictionService.predict(file, scoreThreshold);
                sendResultMessage(result);
                break;
            }
            default:
                console.log(`Received unknown message type: ${type}`);
        }

    } catch (e) {
        if (e instanceof FailedToLoadModelsError) {
            sentWorkerErrorMessage("Sorry, it seems like I cannot load the models. Are you having connection issues? Or is there an issue on our server? If so, maybe try again later.");
        } else if (e instanceof PredictionError) {
            sentWorkerErrorMessage("Sorry, I seem to have a coding mistake in my prediction logic. Please inform the developer. After that, do you want to try another image?");
        } else if (e instanceof ScoreCalculationError) {
            sentWorkerErrorMessage("I'm sorry, but I cannot seem to calculate a valid game score based on the detected objects. Are you sure the image contains valid cascading tiles? If so, please inform my developer. In the meantime, do you want to try another image?");
        } else if (e instanceof NoTileDetectedError) {
            sentWorkerErrorMessage("Did you upload the correct image? I can't seem to find any game tile in this image. Shall we try another image that contains tile from the game Cascadia?");
        } else {
            console.error(e);
            sentWorkerErrorMessage("Something unexpected happened. It seems like my developer made a booboo and did not account for this error. Please be kind when you inform him about his mistake. In the meantime, do you want to try another image?");
        }
    }
}


export {};
