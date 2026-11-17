import { defineConfig } from "@playwright/test";
import { fileURLToPath } from "node:url";

const external = process.env.AQUACOMPUTE_TEST_URL;
const staticDir = fileURLToPath(new URL("./dist", import.meta.url));
export default defineConfig({
  testDir: "./tests/browser",
  timeout: 45_000,
  workers: 1,
  fullyParallel: false,
  use: {
    baseURL: external ?? "http://127.0.0.1:10005",
    headless: true,
    launchOptions: {
      executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE,
    },
    trace: "retain-on-failure",
  },
  webServer: external
    ? undefined
    : {
        command:
          'APP_ENV=production STATIC_DIR="' +
          staticDir +
          '" ../.venv/bin/python -m uvicorn app.main:app --app-dir ../backend --host 127.0.0.1 --port 10005',
        url: "http://127.0.0.1:10005/api/health",
        reuseExistingServer: false,
        timeout: 20_000,
      },
});
