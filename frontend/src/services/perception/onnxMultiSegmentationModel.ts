import OnnxSegmentationModel from "./onnxSegmentationModel";
import MaskPrediction from "./maskPrediction";
import cv from "./opencv";
import {preprocess} from "./onnxHelpers";

class OnnxMultiSegmentationModel {
    public readonly modelInputHeight: number;
    public readonly modelInputWidth: number;
    public readonly stride: number;

    constructor(
        private segmentationModels: OnnxSegmentationModel[],
    ) {
        this.segmentationModels = segmentationModels;

        const modelInputHeights = this.segmentationModels.map(model => model.modelInputHeight);
        const modelInputWidths = this.segmentationModels.map(model => model.modelInputWidth);
        const strides = this.segmentationModels.map(model => model.stride);
        if (
            (new Set(modelInputHeights)).size > 1
            || (new Set(modelInputWidths)).size > 1
            || (new Set(strides)).size > 1
        ) {
            throw new Error("All models must have the same input shape");
        }
        this.modelInputHeight = modelInputHeights[0];
        this.modelInputWidth = modelInputHeights[0];
        this.stride = strides[0];
    }

    private get inputShape(): [number, number, number, number] {
        return [1, 3, this.modelInputHeight, this.modelInputWidth];
    }

    static async load(
        url: string[],
        nmsUrl: string,
        maskHeadUrl: string,
        labels: string[][]
    ): Promise<OnnxMultiSegmentationModel> {
        const models = await Promise.all(
            url.map(async (url, index) => {
                const model = await OnnxSegmentationModel.load(url, nmsUrl, maskHeadUrl, labels[index])
                await model.warmup();
                return model;
            })
        );

        return new OnnxMultiSegmentationModel(models);
    }

    async predictFromMath(image: cv.Mat, scoreThreshold: number): Promise<MaskPrediction[]> {
        const [images, xRatio, yRatio] = preprocess(image, this.inputShape, this.stride);
        const results: MaskPrediction[] = [];
        for (let i = 0; i < this.segmentationModels.length; i++) {
            const segmentationModel = this.segmentationModels[i];
            const predictions = await segmentationModel.predict(images, xRatio, yRatio, scoreThreshold);
            for (let j = 0; j < predictions.length; j++) {
                results.push(predictions[j]);
            }

        }

        return results;
    }
}

export default OnnxMultiSegmentationModel;