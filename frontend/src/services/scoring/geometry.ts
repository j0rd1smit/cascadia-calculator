import {Polygon, TwoDPoint} from "../../types/perception";

export function subtract(a: TwoDPoint, b: TwoDPoint): TwoDPoint {
    return [a[0] - b[0], a[1] - b[1]];
}

export function cross(a: TwoDPoint, b: TwoDPoint): number {
    return a[0] * b[1] - a[1] * b[0];
}

export function median(values: number[]): number {
    const sorted = [...values].sort((a, b) => a - b);
    const middle = sorted.length >> 1;
    return sorted.length % 2 === 1 ? sorted[middle] : (sorted[middle - 1] + sorted[middle]) / 2;
}

/** Counterclockwise, without repeating the first point. Fewer than 3 points when the polygon has no area. */
export function convexHull(polygon: Polygon): Polygon {
    const points = [...polygon].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const lower = halfHull(points);
    const upper = halfHull(points.reverse());
    return [...lower.slice(0, -1), ...upper.slice(0, -1)];
}

function halfHull(sortedPoints: Polygon): Polygon {
    const hull: Polygon = [];
    for (const point of sortedPoints) {
        while (hull.length >= 2 && cross(subtract(hull[hull.length - 1], hull[hull.length - 2]), subtract(point, hull[hull.length - 1])) <= 0) {
            hull.pop();
        }
        hull.push(point);
    }
    return hull;
}

export interface Moments {
    centroid: TwoDPoint;
    xx: number;
    xy: number;
    yy: number;
}

/** The centroid, and the second moments around it divided by the area. */
export function polygonMoments(polygon: Polygon): Moments {
    // Relative to a corner, because the products lose precision far from the origin.
    const origin = polygon[0];
    let area = 0, x = 0, y = 0;
    forEachEdge(polygon, origin, (a, b, weight) => {
        area += weight / 2;
        x += weight * (a[0] + b[0]) / 6;
        y += weight * (a[1] + b[1]) / 6;
    });
    const centroid: TwoDPoint = [origin[0] + x / area, origin[1] + y / area];

    let xx = 0, xy = 0, yy = 0;
    forEachEdge(polygon, centroid, (a, b, weight) => {
        xx += weight * (a[0] * a[0] + a[0] * b[0] + b[0] * b[0]) / 12;
        yy += weight * (a[1] * a[1] + a[1] * b[1] + b[1] * b[1]) / 12;
        xy += weight * (a[0] * b[1] + 2 * a[0] * a[1] + 2 * b[0] * b[1] + b[0] * a[1]) / 24;
    });
    return {centroid, xx: xx / area, xy: xy / area, yy: yy / area};
}

function forEachEdge(polygon: Polygon, origin: TwoDPoint, visit: (a: TwoDPoint, b: TwoDPoint, weight: number) => void): void {
    polygon.forEach((point, i) => {
        const a = subtract(point, origin);
        const b = subtract(polygon[(i + 1) % polygon.length], origin);
        visit(a, b, cross(a, b));
    });
}

/** Which part of the polygon's area lies inside a convex polygon. 0 for a polygon without area. */
export function shareInsideConvex(polygon: Polygon, convex: Polygon): number {
    const clip = convexHull(convex);
    let inside = polygon;
    clip.forEach((start, i) => {
        inside = clipToLeftOf(inside, start, clip[(i + 1) % clip.length]);
    });
    const total = area(polygon);
    return total === 0 ? 0 : area(inside) / total;
}

/** Parts that fall apart stay joined by lines along the clip edge, which add no area. */
function clipToLeftOf(polygon: Polygon, start: TwoDPoint, end: TwoDPoint): Polygon {
    const side = subtract(end, start);
    const height = (point: TwoDPoint) => cross(side, subtract(point, start));
    return polygon.flatMap((a, i) => {
        const b = polygon[(i + 1) % polygon.length];
        const [heightA, heightB] = [height(a), height(b)];
        const kept: Polygon = heightA >= 0 ? [a] : [];
        if ((heightA > 0 && heightB < 0) || (heightA < 0 && heightB > 0)) {
            const t = heightA / (heightA - heightB);
            kept.push([a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])]);
        }
        return kept;
    });
}

function area(polygon: Polygon): number {
    let doubled = 0;
    if (polygon.length > 0) {
        forEachEdge(polygon, polygon[0], (a, b, weight) => { doubled += weight; });
    }
    return Math.abs(doubled) / 2;
}

/** 0 when the point is inside. */
export function distanceToPolygon(point: TwoDPoint, polygon: Polygon): number {
    let isInside = false;
    let distance = Infinity;
    polygon.forEach((a, i) => {
        const b = polygon[(i + 1) % polygon.length];
        distance = Math.min(distance, distanceToSegment(point, a, b));
        if ((a[1] > point[1]) !== (b[1] > point[1]) && point[0] < a[0] + (b[0] - a[0]) * (point[1] - a[1]) / (b[1] - a[1])) {
            isInside = !isInside;
        }
    });
    return isInside ? 0 : distance;
}

/** 0 when the polygons overlap. */
export function distanceBetweenConvexPolygons(a: Polygon, b: Polygon): number {
    if (doOverlap(a, b) && doOverlap(b, a)) {
        return 0;
    }
    return Math.min(...a.map((point) => distanceToPolygon(point, b)), ...b.map((point) => distanceToPolygon(point, a)));
}

/** Convex polygons are apart when a side of one of them has the whole other polygon on its outside. */
function doOverlap(a: Polygon, b: Polygon): boolean {
    return a.every((start, i) => {
        const side = subtract(a[(i + 1) % a.length], start);
        return b.some((point) => cross(side, subtract(point, start)) >= 0);
    });
}

function distanceToSegment(point: TwoDPoint, start: TwoDPoint, end: TwoDPoint): number {
    const [dx, dy] = subtract(end, start);
    const [px, py] = subtract(point, start);
    const squaredLength = dx * dx + dy * dy;
    const along = squaredLength === 0 ? 0 : Math.min(1, Math.max(0, (px * dx + py * dy) / squaredLength));
    return Math.hypot(px - along * dx, py - along * dy);
}
