// Based on yolov8-seg-onnxruntime-web by Wahyu Setianto, MIT license: THIRD-PARTY-NOTICES.md
import {InferenceSession, Tensor} from "onnxruntime-web";
import cv from "./opencv";
import {clamp} from "./mathOps";
import {preprocess} from "./onnxHelpers";
import {Polygon} from "../../types/perception";
import MaskPrediction from "./maskPrediction";



class OnnxMaskPredictionModel {
    private constructor(
        private model: InferenceSession,
        private nms: InferenceSession,
        private maskHead: InferenceSession,
        private labels: string[],
        private maxNPredictions: number = 150,
        public readonly modelInputHeight: number = 480,
        public readonly modelInputWidth: number = 480,
        public readonly stride: number = 32,
        private iouThreshold: number = 0.6,
    ) {
        this.model = model;
        this.nms = nms;
        this.maskHead = maskHead;
        this.labels = labels;
        this.maxNPredictions = maxNPredictions;
        this.modelInputHeight = modelInputHeight;
        this.modelInputWidth = modelInputWidth;
        this.stride = stride;
        this.iouThreshold = iouThreshold;
    }

    private get nClasses(): number {
        return this.labels.length;
    }

    private get inputShape(): [number, number, number, number] {
        return [1, 3, this.modelInputHeight, this.modelInputWidth];
    }



    static async load(
        modelUrl: string,
        nmsUrl: string,
        maskHeadUrl: string,
        labels: string[],
    ): Promise<OnnxMaskPredictionModel> {
        const [model, nms, maskHead] = await Promise.all([
            InferenceSession.create(modelUrl, {executionProviders: ["wasm"]}),
            InferenceSession.create(nmsUrl,{executionProviders: ["wasm"]}),
            InferenceSession.create(maskHeadUrl,{executionProviders: ["wasm"]}),
        ]);

        return new OnnxMaskPredictionModel(model, nms, maskHead, labels);
    }

    async predictFromMath(
        image: cv.Mat,
        scoreThreshold: number
    ): Promise<MaskPrediction[]> {
        const [images, xRatio, yRatio] = preprocess(image, this.inputShape, this.stride);
        return await this.predict(images, xRatio, yRatio, scoreThreshold);
    }


    async predict(
        images: Tensor,
        xRatio: number,
        yRatio: number,
        scoreThreshold: number
    ): Promise<MaskPrediction[]> {
        const [selected, output1] = await this.forwardPass(images, scoreThreshold);


        const maskPredictions: MaskPrediction[] = [];
        for (let idx = 0; idx < selected.dims[1]; idx++) {
            const row = (selected.data as Float32Array).slice(idx * selected.dims[2], (idx + 1) * selected.dims[2]); // get row
            const scores = row.slice(4, 4 + this.nClasses);
            const score = Math.max(...scores);
            const label = this.labels[scores.indexOf(score)];

            let wWithPad = row[2];
            let hWithPad = row[3];
            const x1WithPad = clamp(row[0] - wWithPad / 2, 0, this.modelInputWidth);
            const y1WithPad = clamp(row[1] - hWithPad / 2, 0, this.modelInputHeight);
            const x2WithPad = clamp(x1WithPad + wWithPad, 0, this.modelInputWidth);
            const y2WithPad = clamp(y1WithPad + hWithPad, 0, this.modelInputHeight);
            wWithPad = x2WithPad - x1WithPad;
            hWithPad = y2WithPad - y1WithPad;

            const x1 = clamp(Math.floor(x1WithPad * xRatio), 0, this.modelInputWidth);
            const y1 = clamp(Math.floor(y1WithPad * yRatio), 0, this.modelInputHeight);
            const x2 = clamp(Math.floor(x2WithPad * xRatio), 0, this.modelInputWidth);
            const y2 = clamp(Math.floor(y2WithPad * yRatio), 0, this.modelInputHeight);
            const w = x2 - x1;
            const h = y2 - y1;
            if (w <= 0 || h <= 0) {
                // The mask head cannot resize to nothing, and its error would abort the whole photo.
                continue;
            }

            const mask = new Tensor(
                "float32",
                new Float32Array([
                    x1WithPad,
                    y1WithPad,
                    wWithPad,
                    hWithPad,
                    ...row.slice(4 + this.nClasses), // mask data
                ])
            );
            const maskConfig = new Tensor(
                "float32",
                new Float32Array(
                    [
                        Math.max(this.modelInputHeight, this.modelInputWidth),
                        x1,
                        y1,
                        w,
                        h,
                        255,
                        255,
                        255,
                        255,
                    ]
                )
            )
            const { mask_filter } = await this.maskHead.run({
                detection: mask,
                mask: output1,
                config: maskConfig,
            });

            const maskHeight = mask_filter.dims[0];
            const maskWidth = mask_filter.dims[1];
            const channel = 0;
            const data = new Uint8Array(maskHeight * maskWidth);

            let index = 0;
            for (let i = 0; i < maskWidth; i++) {
                for (let j = 0; j < maskHeight; j++) {
                    data[index++] = mask_filter.data[(i * maskWidth + j) * 4 + channel] as number;
                }
            }

            const polygons = findContours(data, maskWidth, maskHeight);
            if (polygons.length >= 4) {
                maskPredictions.push(new MaskPrediction(label, score, polygons));
            } else {
                console.log("Invalid mask detected");
            }

        }

        return maskPredictions;
    }

    private async forwardPass(images: Tensor, scoreThreshold: number): Promise<[Tensor, Tensor]> {
        const {output0, output1} = await this.model.run({images});
        const nmsConfig = new Tensor(
            "float32",
            new Float32Array([
                this.nClasses,
                this.maxNPredictions,
                this.iouThreshold,
                scoreThreshold,
            ]),
        )
        const {selected} = await this.nms.run({detection: output0, config: nmsConfig});
        return [selected, output1];
    }

    async warmup() {
        const tensor = new Tensor(
            "float32",
            new Float32Array(this.inputShape.reduce((a, b) => a * b)),
            this.inputShape,
        );
        await this.forwardPass(tensor, 0.5);
    }

}

function findContours(data: Uint8Array, imgWidth: number, imgHeight: number): Polygon {
    const src = cv.matFromArray(imgWidth, imgHeight, cv.CV_8UC1, data);

    // Optional: Perform dilation to ensure the mask is well-connected
    const kernel = cv.getStructuringElement(cv.MORPH_RECT, new cv.Size(3, 3));
    cv.dilate(src, src, kernel);

    const contours = new cv.MatVector();
    const hierarchy = new cv.Mat();

    // Find all contours
    cv.findContours(src, contours, hierarchy, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE);

    let largestContour = null;
    let maxArea = 0;

    // Iterate through contours to find the largest one
    for (let i = 0; i < contours.size(); i++) {
        const contour = contours.get(i);
        const area = cv.contourArea(contour);

        if (area > maxArea) {
            if (largestContour) {
                largestContour.delete();
            }
            maxArea = area;
            largestContour = contour;
        } else {
            contour.delete();
        }
    }

    const polygon: Polygon = [];
    if (largestContour !== null) {
        for (let j = 0; j < largestContour.rows; j++) {
            const x = largestContour.intAt(j, 0) / imgWidth;
            const y = largestContour.intAt(j, 1) / imgHeight;
            polygon.push([x, y]);
        }

        // Ensure the polygon is closed (first and last point are the same)
        const [firstX, firstY] = polygon[0];
        const [lastX, lastY] = polygon[polygon.length - 1];
        if (firstX !== lastX || firstY !== lastY) {
            polygon.push([firstX, firstY]);
        }
    }

    src.delete();
    contours.delete();
    hierarchy.delete();
    if (largestContour) {
        largestContour.delete();
    }

    return polygon;
}



export default OnnxMaskPredictionModel;
