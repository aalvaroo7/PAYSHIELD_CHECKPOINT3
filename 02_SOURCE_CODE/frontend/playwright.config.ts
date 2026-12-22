import { defineConfig } from "@playwright/test";

/** Needs the application running with the demo data: see the README. */
export default defineConfig({
  testDir: "e2e",
  workers: 1,
  forbidOnly: Boolean(process.env.CI),
  reporter: "list",
  use: { baseURL: process.env.E2E_URL ?? "http://localhost:5173", locale: "en-GB", screenshot: "only-on-failure" },
});
