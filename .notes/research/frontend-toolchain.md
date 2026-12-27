# Frontend toolchain traps

- `@techstark/opencv-js` exports an object with a `then`. Awaiting it, or a dynamic import of it, never ends: a Vitest file that imports it hangs at 100% CPU. Keep it out of modules that unit tests import.
- OpenCV has no `cv.Mat` until its WebAssembly is compiled. `frontend/src/services/perception/opencv.ts` exports `openCvReady` for that.
- Jimp 1.0.4 shipped without its browser build and needed Node polyfills. 2.4.0 has it.
  Its JPEG decoder gives exactly Pillow's pixels, which the models were trained on. 1.0.4 was off by 0.6 to 0.9 of 255 on average.
  That changed the scores of 2 of 11 photos, both of one crowded table with many tokens near the detection threshold.
- All versions in `frontend/package.json` are exact. `@playwright/test` matches the browser that cloud sessions have installed, another version cannot find it.
- TypeScript stays below 6.1 because of `typescript-eslint`.
