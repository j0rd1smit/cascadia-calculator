// Based on yolov8-seg-onnxruntime-web by Wahyu Setianto, MIT license: THIRD-PARTY-NOTICES.md
import BBox from "./bbox";
import {InferenceSession, Tensor} from "onnxruntime-web";
import Bbox from "./bbox";
import {clamp, normalize} from "./mathOps";
import cv from "./opencv";
import {preprocess} from "./onnxHelpers";



class OnnxBBoxModel {
    private constructor(
        private model: InferenceSession,
        private nms: InferenceSession,
        private labels: string[],
        private maxNPredictions: number = 150,
        private modelInputHeight: number = 960,
        private modelInputWidth: number = 960,
        private stride: number = 32,
        private iouThreshold: number = 0.45,
    ) {
        this.model = model;
        this.nms = nms;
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
        labels: string[],
    ): Promise<OnnxBBoxModel> {
        const [model, nms] = await Promise.all([
            InferenceSession.create(modelUrl, {executionProviders: ["wasm"]}),
            InferenceSession.create(nmsUrl,{executionProviders: ["wasm"]}),
        ]);

        return new OnnxBBoxModel(model, nms, labels);
    }

    async predictFromMat(
        image: cv.Mat,
        scoreThreshold: number
    ): Promise<BBox[]> {
        const [images, xRatio, yRatio] = preprocess(image, this.inputShape, this.stride);
        return await this.predict(images, xRatio, yRatio, scoreThreshold);
    }


    async predict(
        images: Tensor,
        xRatio: number,
        yRatio: number,
        scoreThreshold: number
    ): Promise<BBox[]> {
        const selected = await this.forwardPass(images, scoreThreshold);

        const bboxes: Bbox[] = [];

        for (let idx = 0; idx < selected.dims[1]; idx++) {
            const rows = (selected.data as Float32Array).slice(idx * selected.dims[2], (idx + 1) * selected.dims[2]); // get rows
            const scores = rows.slice(4, 4 + this.nClasses);
            const score = Math.max(...scores);
            const label = this.labels[scores.indexOf(score)];

            const w = rows[2];
            const h = rows[3];
            let x1 = clamp(rows[0] - w / 2, 0, this.modelInputWidth);
            let y1 = clamp(rows[1] - h / 2, 0, this.modelInputHeight);
            let x2 = clamp(x1 + w, 0, this.modelInputWidth);
            let y2 = clamp(y1 + h, 0, this.modelInputHeight);

            x1 = clamp(Math.floor(x1 * xRatio), 0, this.modelInputWidth);
            y1 = clamp(Math.floor(y1 * yRatio), 0, this.modelInputHeight);
            x2 = clamp(Math.floor(x2 * xRatio), 0, this.modelInputWidth);
            y2 = clamp(Math.floor(y2 * yRatio), 0, this.modelInputHeight);

            const y1n = clamp(normalize(y1, 0, this.modelInputHeight), 0, 1);
            const x1n = clamp(normalize(x1, 0, this.modelInputWidth), 0, 1);
            const y2n = clamp(normalize(y2, 0, this.modelInputHeight), 0, 1);
            const x2n = clamp(normalize(x2, 0, this.modelInputWidth), 0, 1);

            const bbox = new BBox(
                label,
                score,
                x1n,
                y1n,
                x2n,
                y2n
            );
            bboxes.push(bbox);
        }

        return bboxes;
    }

    private async forwardPass(images: Tensor, scoreThreshold: number): Promise<Tensor> {
        const {output0} = await this.model.run({images});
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
        return selected;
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


export default OnnxBBoxModel;
