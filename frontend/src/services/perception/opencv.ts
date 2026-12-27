import cv from "@techstark/opencv-js";

// OpenCV fills in its functions once its WebAssembly is compiled. Until then even `cv.Mat` is missing.
export const openCvReady: Promise<void> = cv.Mat === undefined
    ? new Promise((resolve) => { cv.onRuntimeInitialized = () => resolve(); })
    : Promise.resolve();

export default cv;
