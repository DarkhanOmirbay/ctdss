import { defineConfig } from "@playwright/test";

// End-to-end tests run against the full Docker stack (docker compose up).
// They use the locally installed Google Chrome, so no browser download is needed.
export default defineConfig({
  testDir: "./e2e",
  timeout: 240_000,
  expect: { timeout: 30_000 },
  fullyParallel: false,
  workers: 1,
  reporter: [["list"]],
  use: {
    baseURL: process.env.WARD_BASE_URL ?? "http://localhost:3100",
    channel: process.env.PW_CHANNEL ?? "chrome",
    headless: true,
    viewport: { width: 1440, height: 1000 },
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
});
