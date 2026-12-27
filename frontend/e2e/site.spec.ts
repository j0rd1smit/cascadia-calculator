// Needs a build and the models in public/onnx.
import {readFileSync} from "fs";
import {join} from "path";
import {expect, Page, test} from "@playwright/test";

const REPOSITORY = join(__dirname, "../..");
const ANIMALS = ["bear", "wapiti", "hawk", "fox", "salmon"];
const HABITATS = ["forest", "mountain", "prairie", "river", "wetland"];

function photoOf(board: number): string {
    return join(REPOSITORY, `fixtures/photos/board-${board}.jpg`);
}

function expectedScores(board: number): number[] {
    const {scores} = JSON.parse(readFileSync(join(REPOSITORY, `fixtures/boards/board-${board}.json`), "utf8"));
    return [...ANIMALS.map((animal) => scores[`${animal}_a`]), ...HABITATS.map((habitat) => scores[`habitat_${habitat}`])];
}

/** The animal scores on the A cards, then the habitats without their bonus. */
async function shownScores(page: Page, player: number): Promise<number[]> {
    const column = page.locator(`tbody tr td:nth-child(${player + 2}) input`);
    const values = await column.evaluateAll((inputs) => inputs.map((input) => Number((input as HTMLInputElement).value)));
    // The row between the animals and the habitats is the subtotal of the animals.
    const habitatsStart = ANIMALS.length + 1;
    return [...values.slice(0, ANIMALS.length), ...values.slice(habitatsStart, habitatsStart + HABITATS.length)];
}

async function startUpload(page: Page, player: number, photo: string): Promise<void> {
    await page.getByLabel(`upload-image-${player - 1}`).click();
    await page.locator("input[type=file]").setInputFiles(photo);
    await page.getByRole("button", {name: "Accept", exact: true}).click();
}

async function waitForScores(page: Page): Promise<void> {
    await expect(page.getByLabel("go-back")).toHaveCount(0, {timeout: 150_000});
}

async function openResult(page: Page): Promise<void> {
    // Under the mouse the photo is covered by an edit button. Both open the result, so it does not matter which one gets the click.
    await page.getByAltText("User Avatar").click({force: true});
}

let serverCalls: string[];

test.beforeEach(async ({page}) => {
    serverCalls = [];
    // A test run must not count as a visitor.
    await page.route(/googletagmanager|google-analytics/, (route) => route.abort());
    page.on("request", (request) => {
        if (request.method() !== "GET" || request.url().includes("/api/")) {
            serverCalls.push(request.url());
        }
    });
    await page.goto("./");
});

for (const board of [1, 2]) {
    test(`scores labelled board ${board} without a server`, async ({page}) => {
        // act
        await startUpload(page, 1, photoOf(board));
        await waitForScores(page);

        // assert
        expect(await shownScores(page, 1)).toEqual(expectedScores(board));
        expect(serverCalls).toEqual([]);
    });
}

test("a cancelled photo gives no scores, and an upload keeps the typed-in points", async ({page}) => {
    // arrange
    await page.getByRole("button", {name: "6", exact: true}).click();
    const natureTokens = page.locator("tbody tr", {hasText: "Nature Tokens"}).locator("input").nth(4);
    await natureTokens.fill("3");
    await startUpload(page, 1, photoOf(2));
    await expect(page.getByText(/^[1-9]\d?%$/)).toBeVisible({timeout: 60_000});

    // act
    await page.getByLabel("go-back").click();
    await startUpload(page, 5, photoOf(1));
    await waitForScores(page);

    // assert
    expect(await shownScores(page, 1)).toEqual(Array(10).fill(0));
    expect(await shownScores(page, 5)).toEqual(expectedScores(1));
    await expect(natureTokens).toHaveValue("3");
});

test("the options menu is closed when a result is opened again", async ({page}) => {
    // arrange
    await startUpload(page, 1, photoOf(1));
    await waitForScores(page);
    await openResult(page);
    await page.getByLabel("options").click();
    await page.getByRole("menuitem", {name: "Replace image"}).click();
    await page.getByRole("dialog").filter({hasText: "Image Upload"}).getByLabel("go-back").click();
    await waitForScores(page);

    // act
    await openResult(page);

    // assert
    await expect(page.getByLabel("options")).toBeVisible();
    await expect(page.getByRole("menuitem", {name: "Replace image"})).toHaveCount(0);
});

test("a worker that cannot be downloaded gives an error, and the next try works", async ({page}) => {
    // arrange
    const workerScript = /assets\/worker-.*\.js/;
    await page.route(workerScript, (route) => route.abort());
    await page.reload();
    await startUpload(page, 1, photoOf(1));
    await expect(page.getByText("Oops! Something went wrong")).toBeVisible();
    await page.unroute(workerScript);

    // act
    await page.getByRole("button", {name: "Clear image"}).click();
    await page.locator("input[type=file]").setInputFiles(photoOf(1));
    await page.getByRole("button", {name: "Accept", exact: true}).click();
    await waitForScores(page);

    // assert
    expect(await shownScores(page, 1)).toEqual(expectedScores(1));
});

test("a photo without tiles gives an error, and the next photo uses the same worker", async ({page}) => {
    // arrange
    let startedWorkers = 0;
    page.on("worker", () => startedWorkers++);
    await page.reload();
    await startUpload(page, 1, join(REPOSITORY, "frontend/public/android-chrome-512x512.png"));
    await expect(page.getByText("Oops! Something went wrong")).toBeVisible({timeout: 60_000});

    // act
    await page.getByRole("button", {name: "Clear image"}).click();
    await page.locator("input[type=file]").setInputFiles(photoOf(1));
    await page.getByRole("button", {name: "Accept", exact: true}).click();
    await waitForScores(page);

    // assert
    expect(await shownScores(page, 1)).toEqual(expectedScores(1));
    expect(startedWorkers).toBe(1);
});
