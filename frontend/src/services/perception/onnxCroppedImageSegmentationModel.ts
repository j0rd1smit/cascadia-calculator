import CroppedMaskPrediction from "./croppedMaskPrediction";
import OnnxBBoxModel from "./onnxBboxModel";
import {imageToMat, JimpImageFromFile} from "./onnxHelpers";
import OnnxSegmentationModel from "./onnxSegmentationModel";
import cv, {openCvReady} from "./opencv";
import OnnxMultiSegmentationModel from "./onnxMultiSegmentationModel";
import PredictionError from "./exceptions/predictionError";

export type onIntermediateResultCroppedImageSegmentationModel = (croppedMaskPrediction: CroppedMaskPrediction, index: number, total: number) => void;

class OnnxCroppedImageSegmentationModel {

    constructor(
        private bboxModel: OnnxBBoxModel,
        private segmentationModel: OnnxSegmentationModel | OnnxMultiSegmentationModel,
        private crop_label: string = "Tile",
        private callback: onIntermediateResultCroppedImageSegmentationModel = () => undefined,
    ) {
        this.bboxModel = bboxModel;
        this.segmentationModel = segmentationModel;
        this.crop_label = crop_label;
        this.callback = callback;
    }

    async predict(file: File, scoreThreshold: number): Promise<CroppedMaskPrediction[]> {
        try {
            await openCvReady;
            const image = await JimpImageFromFile(file);
            const imageMat = imageToMat(image);
            const imgHeight = image.bitmap.height;
            const imgWidth = image.bitmap.width;

            const bboxes = await this.bboxModel.predictFromMat(imageMat, scoreThreshold);


            const results: CroppedMaskPrediction[] = [];
            for (let i = 0; i < bboxes.length; i++) {
                const bbox = bboxes[i].withMargin(0.1);
                const [x1, y1, x2, y2] = bbox.getXYXY(imgHeight, imgWidth);
                const croppedImg = imageMat.roi(new cv.Rect(x1, y1, x2 - x1, y2 - y1));
                const maskPredictions = await this.segmentationModel.predictFromMath(croppedImg, scoreThreshold);
                croppedImg.delete();
                let croppedMaskPrediction = new CroppedMaskPrediction(bbox, maskPredictions);

                let containmentMask = croppedMaskPrediction.findCenterMostMaskPredictionWith([this.crop_label]);
                if (containmentMask === null) {
                    console.log("No containment mask found");
                    this.callback(new CroppedMaskPrediction(bbox, []), i, bboxes.length);
                    continue;
                }
                containmentMask = containmentMask.toConvexHull();
                croppedMaskPrediction = croppedMaskPrediction
                    .withPredictionsWithin(containmentMask)
                    .filter((maskPrediction) => maskPrediction.label !== this.crop_label)
                    .withMaskPrediction(containmentMask);


                results.push(croppedMaskPrediction);
                this.callback(croppedMaskPrediction, i + 1, bboxes.length);
            }
            imageMat.delete();

            return results;
        } catch (e) {
            console.error(e);
            throw new PredictionError("Failed to predict");
        }
    }
}

export default OnnxCroppedImageSegmentationModel;
