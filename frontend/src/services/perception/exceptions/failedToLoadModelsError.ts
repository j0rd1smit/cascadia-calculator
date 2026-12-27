class FailedToLoadModelsError extends Error {

    constructor(message: string) {
        super(message);
    }
}

export default FailedToLoadModelsError;