class NoTileDetectedError extends Error {

    constructor(message: string) {
        super(message);
    }
}

export default NoTileDetectedError;