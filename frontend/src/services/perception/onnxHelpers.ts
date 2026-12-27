// Based on yolov8-seg-onnxruntime-web by Wahyu Setianto, MIT license: THIRD-PARTY-NOTICES.md
import {Tensor} from "onnxruntime-web";
import cv from "./opencv";
import {Jimp} from "jimp";



interface DecodedImage {
    bitmap: { width: number; height: number; data: Uint8Array };
}

export async function JimpImageFromFile(file: File): Promise<DecodedImage> {
    return await Jimp.fromBuffer(await file.arrayBuffer());
}

export function imageToMat(image: DecodedImage): cv.Mat {
    return cv.matFromArray(image.bitmap.height, image.bitmap.width, cv.CV_8UC4, image.bitmap.data);
}

export function preprocess(
    image: cv.Mat,
    inputShape: [number, number, number, number],
    stride: number,
): [Tensor, number, number] {

    const matC3 = new cv.Mat(image.rows, image.cols, cv.CV_8UC3);
    cv.cvtColor(image, matC3, cv.COLOR_RGBA2BGR); // RGBA to BGR

    const [w, h] = divStride(stride, matC3.cols, matC3.rows);
    cv.resize(matC3, matC3, new cv.Size(w, h));

    const maxSize = Math.max(matC3.rows, matC3.cols);
    const xPad = maxSize - matC3.cols; // set xPadding
    const xRatio = maxSize / matC3.cols; // set xRatio
    const yPad = maxSize - matC3.rows; // set yPadding
    const yRatio = maxSize / matC3.rows; // set yRatio

    const matPad = new cv.Mat();
    cv.copyMakeBorder(matC3, matPad, 0, yPad, 0, xPad, cv.BORDER_CONSTANT); // padding black

    const input = cv.blobFromImage(
        matPad,
        1 / 255.0, // normalize
        new cv.Size(inputShape[2], inputShape[3]), // resize to model input size
        new cv.Scalar(0, 0, 0),
        true, // swapRB
        false // crop
    ); // preprocessing image matrix
    const inputTensor = new Tensor(
        "float32",
        new Float32Array(input.data32F),
        inputShape,
    );

    // release mat opencv
    matC3.delete();
    matPad.delete();
    input.delete();

    return [inputTensor, xRatio, yRatio];
}

const divStride = (stride: number, width: number, height: number): [number, number] => {
    if (width % stride !== 0) {
        if (width % stride >= stride / 2) width = (Math.floor(width / stride) + 1) * stride;
        else width = Math.floor(width / stride) * stride;
    }
    if (height % stride !== 0) {
        if (height % stride >= stride / 2) height = (Math.floor(height / stride) + 1) * stride;
        else height = Math.floor(height / stride) * stride;
    }
    return [width, height];
};
