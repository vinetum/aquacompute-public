import { defineConfig } from "@playwright/test";
import { fileURLToPath } from "node:url";
import smoke from "./playwright.config";

const staticDir = fileURLToPath(new URL("./dist", import.meta.url));
const external = process.env.AQUACOMPUTE_TEST_URL;
const server = (module: string, directory: string, port: number) => ({
  command:
    'APP_ENV=production STATIC_DIR="' +
    staticDir +
    '" ../.venv/bin/python -m uvicorn ' +
    module +
    " --app-dir " +
    directory +
    " --host 127.0.0.1 --port " +
    port,
  url: "http://127.0.0.1:" + port + "/api/health",
  reuseExistingServer: false,
  timeout: 20_000,
});
export default defineConfig({
  testDir: "./tests/e2e",
  timeout: 90_000,
  workers: 1,
  fullyParallel: false,
  use: { ...smoke.use, baseURL: external ?? "http://127.0.0.1:10006" },
  webServer: [
    ...(external ? [] : [server("app.main:app", "../backend", 10006)]),
    server("scenario_app:app", "tests/support", 10009),
  ],
});
