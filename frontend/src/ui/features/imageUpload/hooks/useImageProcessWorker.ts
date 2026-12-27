import React from "react";
import useWorker from "../../../common/hooks/useWorker";
import {clamp, round} from "lodash";
import {PlayerPrediction} from "../../../../types/resultInspection";
import {GameScore} from "../../../../types/scores";
import MaskPrediction from "../../../../services/perception/maskPrediction";
import WorkerMessages from "../../../../services/perception/workerMessages";



const workerFactor = () => new Worker(new URL("../../../../services/prediction/worker.ts", import.meta.url), {type: "module"});

type OnComplete = (gameScore: GameScore, playerPrediction: PlayerPrediction) => void;

export default function useImageProcessWorker(
    onComplete: OnComplete,
) {
    const [intermediateMaskPredictions, setIntermediateMaskPredictions] = React.useState<MaskPrediction[]>([]);
    const [progress, setProgress] = React.useState<number | undefined>(undefined);
    const [errorMessage, setErrorMessage] = React.useState<string | undefined>(undefined);

    const onMessage = (event: MessageEvent) => {
        const {type, content} = event.data;

        switch (type) {
            case WorkerMessages.INFERENCE_REQUEST_INTERMEDIATE_RESULT: {
                const {index, total, maskPredictions} = content;
                if (maskPredictions !== undefined) {
                    setIntermediateMaskPredictions((prevState => [...prevState, ...maskPredictions]));
                }
                const newProgress = index / total;
                setProgress(clamp(round(newProgress * 100, 1), 0, 100));
                break;
            }
            case WorkerMessages.INFERENCE_REQUEST_RESULT: {
                const {gameScore, playerPrediction} = content;

                setIntermediateMaskPredictions([]);
                setProgress(undefined);
                onComplete(gameScore, playerPrediction);

                break;
            }
            case WorkerMessages.WORKER_ERROR:
                setErrorMessage(content);
                break

            case WorkerMessages.SUCCESSFUL_LOAD_MODELS_RESULT:
                break;
            default:
                console.log(`Received unknown message type: ${type}`);
        }
    }
    const hasWorkerFailed = React.useRef(false);
    const onWorkerFailure = () => {
        hasWorkerFailed.current = true;
        setErrorMessage("Sorry, a part of this site did not load or stopped working. Are you having connection issues? Please try again, or reload the page if that does not help.");
    }
    const {postMessage, restart} = useWorker(workerFactor, onMessage, onWorkerFailure);
    const loadModels = React.useCallback(() => postMessage({
        type: WorkerMessages.LOAD_MODELS_REQUEST,
        content: {},
    }), [postMessage]);
    React.useEffect(loadModels, [loadModels]);


    const restartWorker = () => {
        hasWorkerFailed.current = false;
        restart();
        loadModels();
    }

    const uploadImage = async (file: File): Promise<void> => {
        if (hasWorkerFailed.current) {
            restartWorker();
        }
        setProgress(0);
        setErrorMessage(undefined);
        setIntermediateMaskPredictions([]);
        postMessage({
            type: WorkerMessages.INFERENCE_REQUEST,
            content: {
                file,
                scoreThreshold: 0.5,
            }
        });
    };

    const cancelUpload = () => {
        if (progress === undefined) {
            return;
        }

        // The worker cannot be interrupted halfway a photo, and its late result would go to whichever player is open then.
        // After an error it is idle, and a new one would need the network again.
        if (errorMessage === undefined) {
            restartWorker();
        }
        setProgress(undefined);
        setErrorMessage(undefined);
        setIntermediateMaskPredictions([]);
    }

    return {
        uploadImage,
        intermediateMaskPredictions,
        errorMessage,
        cancelUpload: cancelUpload,
        isInProgress: progress !== undefined,
        progress,
    }
}
