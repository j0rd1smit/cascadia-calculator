import { centerOfMass } from "@turf/center-of-mass";
import {polygon as turfPolygon} from "@turf/helpers";
import {Polygon, TwoDPoint} from "../../types/perception";

export function normalize(x: number, min: number, max: number): number {
    return (x - min) / (max - min);
}

export function clamp(x: number, min: number, max: number): number {
    return Math.min(Math.max(x, min), max);
}

export function polygonCentroid(polygon: Polygon): TwoDPoint {
    const result = centerOfMass(turfPolygon([polygon]));
    const x = result.geometry.coordinates[0];
    const y = result.geometry.coordinates[1];
    return [x, y];
}
