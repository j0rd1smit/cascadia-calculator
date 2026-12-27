import {useCallback, useEffect, useRef} from "react";

/** `onFailure` means the worker did not start or crashed. It answers nothing after that, until `restart`. */
const useWorker = (workerFactory: () => Worker, onMessage: (event: MessageEvent) => void, onFailure: () => void) => {
    const workerRef = useRef<Worker>();
    const handlersRef = useRef({onMessage, onFailure});

    // Update the ref each render so it always has the latest handlers
    handlersRef.current = {onMessage, onFailure};

    const createWorker = useCallback(() => {
        const worker = workerFactory();
        worker.onmessage = (event: MessageEvent) => handlersRef.current.onMessage(event);
        worker.onerror = () => handlersRef.current.onFailure();
        return worker;
    }, [workerFactory]);

    // Use a ref to avoid re-creating the worker on each render
    if (!workerRef.current) {
        workerRef.current = createWorker();
    }

    useEffect(() => () => {
        console.log("Terminating worker");
        workerRef.current!.terminate();
    }, []);

    const postMessage = useCallback((message: unknown) => {
        workerRef.current!.postMessage(message);
    }, []);

    /** Drops whatever the worker is doing. No message of the old worker arrives after this. */
    const restart = useCallback(() => {
        workerRef.current!.terminate();
        workerRef.current = createWorker();
    }, [createWorker]);

    return { postMessage, restart };
};

export default useWorker;
