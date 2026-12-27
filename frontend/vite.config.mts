import react from "@vitejs/plugin-react";
import {defineConfig} from "vitest/config";
import {basePath} from "./basePath.mjs";

export default defineConfig({
    base: basePath(process.env.BASE_PATH),
    plugins: [react()],
    build: {outDir: "build"},
    worker: {format: "es"},
    test: {include: ["src/**/*.test.ts"]},
});
