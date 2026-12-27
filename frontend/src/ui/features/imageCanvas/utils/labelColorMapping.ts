import {AnimalToken, HabitatType, OtherGameObjects} from "../../../../types/cascadiaDomain";


export function labelColorMapping(label: string): string {
    const alpha = 0.6;
    const mapping = {
        [AnimalToken.BEAR]: `rgba(139, 69, 19, ${alpha})`, // SaddleBrown
        [AnimalToken.FOX]: `rgba(255, 165, 0, ${alpha})`,  // Orange
        [AnimalToken.HAWK]: `rgba(105, 105, 105, ${alpha})`, // DimGray
        [AnimalToken.SALMON]: `rgba(255, 105, 180, ${alpha})`, // HotPink
        [AnimalToken.WAPITI]: `rgba(210, 180, 140, ${alpha})`, // Tan
        [HabitatType.FOREST]: `rgba(34, 139, 34, ${alpha})`, // ForestGreen
        [HabitatType.MOUNTAIN]: `rgba(169, 169, 169, ${alpha})`, // DarkGray
        [HabitatType.PRAIRIE]: `rgba(255, 255, 102, ${alpha})`, // LightYellow
        [HabitatType.RIVER]: `rgba(0, 191, 255, ${alpha})`, // DeepSkyBlue
        [HabitatType.WETLAND]: `rgba(32, 178, 170, ${alpha})` // LightSeaGreen
    }

    if (label in mapping) {
        return mapping[label as AnimalToken | HabitatType];
    }

    if (label === OtherGameObjects.TILE) {
        return `rgba(255, 255, 255, ${alpha / 2})`;
    }
    if (label === OtherGameObjects.ARROW) {
        // gray
        return `rgba(128, 128, 128, ${alpha})`;
    }
    console.log(`Unknown label: ${label}`);

    return `rgba(0, 0, 0, ${alpha})`;
}