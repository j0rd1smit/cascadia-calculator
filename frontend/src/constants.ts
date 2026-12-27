import {AnimalToken, HabitatType, OtherGameObjects} from "./types/cascadiaDomain";


type AnimalTokenUrls = {
    [key in AnimalToken]: string;
};

export const ANIMAL_TOKEN_URLS: AnimalTokenUrls = {
    [AnimalToken.BEAR]: "icons/bear_icon.png",
    [AnimalToken.WAPITI]: "icons/wapiti_icon.png",
    [AnimalToken.HAWK]: "icons/hawk_icon.png",
    [AnimalToken.FOX]: "icons/fox_icon.png",
    [AnimalToken.SALMON]: "icons/salmon_icon.png"
};


export const MAX_N_PLAYERS = 6;
export const MIN_N_PLAYERS = 1;

// In public/onnx.
export const NMS_FILE = "nms.onnx";
export const MASK_HEAD_FILE = "mask.onnx";
export const TILE_CROPPER_FILE = "tile_cropper.onnx";
export const OBJECT_MASKER_FILE = "object_masker.onnx";
export const HABITAT_MASKER_FILE = "habitat_masker.onnx";

export const TILE_CROPPER_LABEL = OtherGameObjects.TILE;
export const OBJECT_MASKER_LABELS = [OtherGameObjects.ARROW, AnimalToken.BEAR, AnimalToken.FOX, AnimalToken.HAWK, AnimalToken.SALMON, OtherGameObjects.TILE, AnimalToken.WAPITI];
export const HABITAT_MASKER_LABELS = [HabitatType.FOREST, HabitatType.MOUNTAIN, HabitatType.PRAIRIE, HabitatType.RIVER, HabitatType.WETLAND];