
import {normalize, polygonCentroid} from "./mathOps";
import {polygon as turfPolygon} from "@turf/helpers";
import { convex } from "@turf/convex";
import BBox from "./bbox";
import {Polygon, TwoDPoint} from "../../types/perception";
import {v4 as uuidv4} from "uuid";
import {shareInsideConvex} from "../scoring/geometry";


class MaskPrediction {
    public readonly id;
    public center: TwoDPoint;

    constructor(
        public readonly label: string,
        public readonly score: number,
        public readonly polygon: Polygon,

    ) {
        this.id = uuidv4();
        this.label = label;
        this.score = score;
        this.polygon = polygon;
        this.center = polygonCentroid(polygon);
    }

    /**
     * Assumes this mask is convex.
     * A neighbour's mask lies mostly outside, but an own mask can stick out a bit: outlines are not exact.
     */
    public containsMostOf(other: MaskPrediction): boolean {
        return shareInsideConvex(other.polygon, this.polygon) > 0.5;
    }

    public toConvexHull(): MaskPrediction {
        const convexHull = convex(turfPolygon([this.polygon]));
        if (convexHull === null) {
            throw new Error("Convex hull is null");
        }

        const result = convexHull?.geometry?.coordinates[0];
        if (result === undefined || result === null) {
            throw new Error("Convex could not be computed");
        }

        const convexHullPolygon = result as Polygon;

        return new MaskPrediction(this.label, this.score, convexHullPolygon);
    }

    public mapToOriginalImage(bbox: BBox): MaskPrediction {
        const [xOffset, yOffset, width, height] = bbox.xywhn;
        const polygon: Polygon = this.polygon.map(
            ([x, y]) => [normalize(x * width, 0, 1) + xOffset, normalize(y * height, 0, 1) + yOffset]
        );
        return new MaskPrediction(this.label, this.score, polygon);

    }

    public tojson() {
        return {
            label: this.label,
            score: this.score,
            polygon: this.polygon,
        }
    }

}

export default MaskPrediction;