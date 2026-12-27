import {clamp} from "./mathOps";
import {Polygon} from "../../types/perception";


class BBox {
    constructor(
        public readonly label: string,
        public readonly score: number,
        private readonly x1n: number,
        private readonly y1n: number,
        private readonly x2n: number,
        private readonly y2n: number,
    ) {
        if (x1n < 0 || x1n > 1 || y1n < 0 || y1n > 1 || x2n < 0 || x2n > 1 || y2n < 0 || y2n > 1) {
            throw new Error(`Bbox values must be between 0 and 1, got x1n: ${x1n}, y1n: ${y1n}, x2n: ${x2n}, y2n: ${y2n}`);
        }

        this.x1n = x1n;
        this.y1n = y1n;
        this.x2n = x2n;
        this.y2n = y2n;
        this.label = label;
        this.score = score;
    }

    get xyxyn(): [number, number, number, number] {
        return [this.x1n, this.y1n, this.x2n, this.y2n];
    }

    get xywhn(): [number, number, number, number] {
        const x = this.x1n;
        const y = this.y1n;
        const width = this.x2n - this.x1n;
        const height = this.y2n - this.y1n;
        return [x, y, width, height];
    }

    get center(): [number, number] {
        const x = (this.x1n + this.x2n) / 2;
        const y = (this.y1n + this.y2n) / 2;
        return [x, y];
    }

    public get polygon(): Polygon {
        return [
            [this.x1n, this.y1n],
            [this.x2n, this.y1n],
            [this.x2n, this.y2n],
            [this.x1n, this.y2n],
            [this.x1n, this.y1n],
        ];
    }


    public withMargin(margin: number): BBox {
        if (margin < 0 || margin > 1) {
            throw new Error(`Margin must be between 0 and 1, got ${margin}`);
        }

        const width = this.x2n - this.x1n;
        const height = this.y2n - this.y1n;

        const x1 = clamp(this.x1n - margin * width, 0, 1);
        const y1 = clamp(this.y1n - margin * height, 0, 1);
        const x2 = clamp(this.x2n + margin * width, 0, 1);
        const y2 = clamp(this.y2n + margin * height, 0, 1);

        return new BBox(this.label, this.score, x1, y1, x2, y2);
    }

    public iou(other: BBox): number {
        const x1 = Math.max(this.x1n, other.x1n);
        const y1 = Math.max(this.y1n, other.y1n);
        const x2 = Math.min(this.x2n, other.x2n);
        const y2 = Math.min(this.y2n, other.y2n);

        const intersection = Math.max(0, x2 - x1) * Math.max(0, y2 - y1);
        const area1 = (this.x2n - this.x1n) * (this.y2n - this.y1n);
        const area2 = (other.x2n - other.x1n) * (other.y2n - other.y1n);
        const union = area1 + area2 - intersection;
        if (union === 0) {
            return 0;
        }

        return intersection / union;
    }

    public getXYXY(height: number, width: number, as_int: boolean = true): [number, number, number, number] {
        const x1 = this.x1n * width;
        const y1 = this.y1n * height;
        const x2 = this.x2n * width;
        const y2 = this.y2n * height;

        if (as_int) {
            return [clamp(Math.round(x1), 0, width), clamp(Math.round(y1), 0, height), clamp(Math.round(x2), 0, width), clamp(Math.round(y2), 0, height)];
        }
        return [clamp(x1, 0, width), clamp(y1, 0, height), clamp(x2, 0, width), clamp(y2, 0, height)];
    }

    public tojson() {
        return {
            label: this.label,
            confidence: this.score,
            xyxyn: this.xyxyn,
        }
    }

}

export default BBox;