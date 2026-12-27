import {beforeEach, expect, test, vi} from "vitest";
import NoTileDetectedError from "../../../services/perception/exceptions/noTileDetectedError";
import FailedToLoadModelsError from "../../../services/perception/exceptions/failedToLoadModelsError";
import PredictionService from "../../../services/prediction/predictionService";

const {loadCropper, loadMaskers} = vi.hoisted(() => ({loadCropper: vi.fn(), loadMaskers: vi.fn()}));

// The real ones need OpenCV, which hangs in Vitest.
vi.mock("../../../services/perception/onnxBboxModel", () => ({default: {load: loadCropper}}));
vi.mock("../../../services/perception/onnxMultiSegmentationModel", () => ({default: {load: loadMaskers}}));
vi.mock("../../../services/perception/onnxCroppedImageSegmentationModel", () => ({
    default: class {
        predict = async () => [];
    },
}));

const PHOTO = new File([], "photo.jpg");

beforeEach(() => {
    vi.resetAllMocks();
    vi.spyOn(console, "error").mockImplementation(() => undefined);
    loadCropper.mockResolvedValue({warmup: async () => undefined});
    loadMaskers.mockResolvedValue({});
});

test("a photo that arrives while the models load does not load them again", async () => {
    // arrange
    const service = new PredictionService(() => undefined);

    // act
    const loading = service.loadModels();
    const prediction = service.predict(PHOTO, 0.5);

    // assert
    await expect(prediction).rejects.toThrow(NoTileDetectedError);
    await loading;
    expect(loadCropper).toHaveBeenCalledTimes(1);
    expect(loadMaskers).toHaveBeenCalledTimes(1);
});

test("models that failed to load are tried again for the next photo", async () => {
    // arrange
    const service = new PredictionService(() => undefined);
    loadCropper.mockRejectedValueOnce(new Error("offline"));
    await expect(service.loadModels()).rejects.toThrow(FailedToLoadModelsError);

    // act
    const prediction = service.predict(PHOTO, 0.5);

    // assert
    await expect(prediction).rejects.toThrow(NoTileDetectedError);
    expect(loadCropper).toHaveBeenCalledTimes(2);
});
