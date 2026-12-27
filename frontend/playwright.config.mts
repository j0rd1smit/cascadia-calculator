import {defineConfig} from "@playwright/test";
import {basePath} from "./basePath.mjs";

const url = `http://localhost:4173${basePath(process.env.BASE_PATH)}`;

export default defineConfig({
    testDir: "e2e",
    // One photo takes 10 to 25 seconds, more on a slow machine.
    timeout: 180_000,
    workers: 2,
    fullyParallel: true,
    forbidOnly: Boolean(process.env.CI),
    reporter: "list",
    use: {baseURL: url, viewport: {width: 1500, height: 1100}},
    webServer: {command: "node node_modules/vite/bin/vite.js preview --port 4173 --strictPort", url, reuseExistingServer: false},
});
