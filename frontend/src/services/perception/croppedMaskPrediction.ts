import BBox from "./bbox";
import MaskPrediction from "./maskPrediction";


class CroppedMaskPrediction {
    private _maskPredictionsOriginalImage: MaskPrediction[] | null = null;

    constructor(
        public bbox: BBox,
        public maskPredictions: MaskPrediction[],
    ) {
        this.bbox = bbox;
        this.maskPredictions = maskPredictions;
    }

    public get maskPredictionsOriginalImage(): MaskPrediction[] {
        if (this._maskPredictionsOriginalImage === null) {
            this._maskPredictionsOriginalImage = this.maskPredictions.map((maskPrediction) => maskPrediction.mapToOriginalImage(this.bbox));
        }

        return this._maskPredictionsOriginalImage;

    }

    public findCenterMostMaskPredictionWith(labels: string[]): MaskPrediction | null {
        const maskPredictions = this.maskPredictions.filter((maskPrediction) => labels.includes(maskPrediction.label));
        if (maskPredictions.length === 0) {
            return null;
        }

        const distances = maskPredictions.map((maskPrediction) => Math.hypot(maskPrediction.center[0] - 0.5, maskPrediction.center[1] - 0.5));
        const minDistance = Math.min(...distances);
        const index = distances.indexOf(minDistance);
        return maskPredictions[index];
    }

    public withPredictionsWithin(containmentMask: MaskPrediction): CroppedMaskPrediction {
        const maskPredictions = this.maskPredictions.filter((prediction) => {
            return containmentMask === prediction || containmentMask.containsMostOf(prediction);
        });
        return new CroppedMaskPrediction(this.bbox, maskPredictions);
    }

    public filter(predicate: (maskPrediction: MaskPrediction) => boolean): CroppedMaskPrediction {
        const maskPredictions = this.maskPredictions.filter(predicate);
        return new CroppedMaskPrediction(this.bbox, maskPredictions);
    }

    public withMaskPrediction(maskPrediction: MaskPrediction): CroppedMaskPrediction {
        const maskPredictions = [...this.maskPredictions, maskPrediction];
        return new CroppedMaskPrediction(this.bbox, maskPredictions);
    }

    public tojson() {
        return {
            bbox: this.bbox.tojson(),
            maskPredictions: this.maskPredictions.map((maskPrediction) => maskPrediction.tojson()),
        }
    }
}

export default CroppedMaskPrediction;