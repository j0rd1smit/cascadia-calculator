// Runs the site's detection and scoring on the labelled board photos and compares the scores with the labels.
// npx tsx scripts/evaluate.ts <photo folder> [board number ...]
// The sorted photos belong to fixtures/boards/board-1.json, board-2.json, ...
import {readdirSync, readFileSync} from "fs";
import {join} from "path";
import {env} from "onnxruntime-web";
import OnnxBboxModel from "../src/services/perception/onnxBboxModel";
import OnnxCroppedImageSegmentationModel from "../src/services/perception/onnxCroppedImageSegmentationModel";
import OnnxMultiSegmentationModel from "../src/services/perception/onnxMultiSegmentationModel";
import {scoreDetections} from "../src/services/scoring/scoreBoard";
import * as constants from "../src/constants";
import {AnimalToken, HabitatType, ScoreCard} from "../src/types/cascadiaDomain";
import {GameScore} from "../src/types/scores";

const REPOSITORY = join(__dirname, "../..");

async function main(folder: string, boardNumbers: number[]) {
    env.wasm.numThreads = 1;
    const model = await loadModel();
    const photos = readdirSync(folder).filter((name) => /\.(jpe?g|png)$/i.test(name) && !name.startsWith(".")).sort();

    let right = 0;
    let total = 0;
    for (const number of boardNumbers.length > 0 ? boardNumbers : photos.map((_, index) => index + 1)) {
        const labels: Record<string, number> = JSON.parse(readFileSync(join(REPOSITORY, `fixtures/boards/board-${number}.json`), "utf8")).scores;
        const photo = photos[number - 1];
        const scores = flatten(scoreDetections(await model.predict(new File([readFileSync(join(folder, photo))], photo), 0.5)));

        const wrong = Object.keys(labels).filter((key) => scores[key] !== labels[key]);
        right += Object.keys(labels).length - wrong.length;
        total += Object.keys(labels).length;
        console.log(`board ${number}: ${wrong.length} wrong`, ...wrong.map((key) => `${key} ${scores[key]} instead of ${labels[key]}`));
    }
    console.log(`${right} of ${total} scores right`);
    process.exitCode = right === total && total > 0 ? 0 : 1;
}

async function loadModel() {
    const file = (name: string) => join(REPOSITORY, "frontend/public/onnx", name);
    const cropper = await OnnxBboxModel.load(file(constants.TILE_CROPPER_FILE), file(constants.NMS_FILE), [constants.TILE_CROPPER_LABEL]);
    const maskers = await OnnxMultiSegmentationModel.load(
        [file(constants.OBJECT_MASKER_FILE), file(constants.HABITAT_MASKER_FILE)],
        file(constants.NMS_FILE),
        file(constants.MASK_HEAD_FILE),
        [constants.OBJECT_MASKER_LABELS, constants.HABITAT_MASKER_LABELS],
    );
    return new OnnxCroppedImageSegmentationModel(cropper, maskers, constants.TILE_CROPPER_LABEL);
}

function flatten(score: GameScore): Record<string, number> {
    const flat: Record<string, number> = {};
    for (const animal of Object.values(AnimalToken)) {
        for (const card of Object.values(ScoreCard)) {
            flat[`${animal}_${card.toLowerCase()}`] = score.animal[card][animal];
        }
    }
    for (const habitat of Object.values(HabitatType)) {
        flat[`habitat_${habitat}`] = score.habitats[habitat];
    }
    return flat;
}

main(process.argv[2], process.argv.slice(3).map(Number));
