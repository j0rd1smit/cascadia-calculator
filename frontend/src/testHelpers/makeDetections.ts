import {TileDetection} from "../services/scoring/board";
import {Polygon, TwoDPoint} from "../types/perception";

type HexPair = [number, number];

/** The arguments are explained in fixtures/rule_cases.json. */
export interface BoardDescription {
    tokens?: Record<string, HexPair[]>;
    empty?: HexPair[];
    habitats?: Record<string, HexPair[]>;
    sides?: Record<string, string[]>;
}

interface Photo {
    angle?: number;
    stretch?: number;
    /** Camera angle from straight down, 5 tile widths from hex (0, 0). */
    tilt?: number;
}

/** What the models would find on a photo of this board. */
export function makeDetections({tokens = {}, empty = [], habitats = {}, sides = {}}: BoardDescription, photo: Photo = {}): TileDetection[] {
    const tokenAt = new Map(Object.entries(tokens).flatMap(([token, hexes]) => hexes.map((hex): [string, string] => [String(hex), token])));
    const sidesAt = new Map([
        ...Object.entries(habitats).flatMap(([habitat, hexes]) => hexes.map((hex): [string, string[]] => [String(hex), Array(6).fill(habitat)])),
        ...Object.entries(sides),
    ]);
    const hexes = new Set([...Array.from(tokenAt.keys()), ...Array.from(sidesAt.keys()), ...empty.map(String)]);
    return Array.from(hexes).map((hex) => makeTile(hex, tokenAt.get(hex), sidesAt.get(hex) ?? [], photo));
}

function makeTile(hex: string, token: string | undefined, habitatPerSide: string[], {angle = 10, stretch = 1, tilt = 0}: Photo): TileDetection {
    const [q, r] = hex.split(",").map(Number);
    const center: TwoDPoint = [q + r / 2, r * Math.sqrt(3) / 2];
    const toPhoto = ([x, y]: TwoDPoint): TwoDPoint => {
        const cos = Math.cos(angle * Math.PI / 180), sin = Math.sin(angle * Math.PI / 180);
        // Small enough for the widest rule case.
        const width = 0.015;
        const across = x * cos - y * sin, along = x * sin + y * cos;
        const depth = 1 - along * Math.sin(tilt * Math.PI / 180) / 5;
        return [0.5 + width * across / depth / stretch, 0.5 + width * along * Math.cos(tilt * Math.PI / 180) / depth];
    };
    const corner = (i: number, size = 0.99): TwoDPoint => {
        const a = (60 * i - 30) * Math.PI / 180;
        return toPhoto([center[0] + size * Math.cos(a) / Math.sqrt(3), center[1] + size * Math.sin(a) / Math.sqrt(3)]);
    };

    const outline = (size?: number) => [0, 1, 2, 3, 4, 5].map((i) => corner(i, size));
    const masks: [string, Polygon][] = [["tile", outline()]];
    if (token !== undefined) {
        masks.push([token, outline(0.4)]);
    }
    habitatPerSide.forEach((habitat, side) => masks.push([habitat, [toPhoto(center), corner(side), corner(side + 1)]]));
    return {bbox: {xyxyn: [0, 0, 1, 1]}, maskPredictions: masks.map(([label, polygon]) => ({label, score: 0.9, polygon}))};
}
