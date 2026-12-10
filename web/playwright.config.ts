import { defineConfig, devices } from "@playwright/test";

const port = Number(process.env.PLAYWRIGHT_PORT ?? 4173);

export default defineConfig({
  testDir: "./e2e",
  fullyParallel: true,
  workers: 1,
  timeout: 90_000,
  reporter: "list",
  use: {
    baseURL: `http://127.0.0.1:${port}/CleanText-Studio/`,
    locale: "en-US",
    navigationTimeout: 60_000,
    trace: "retain-on-failure",
  },
  projects: [{
    name: "chromium",
    use: {
      ...devices["Desktop Chrome"],
      channel: process.env.PLAYWRIGHT_CHROMIUM_CHANNEL as "chrome" | undefined,
      launchOptions: { args: ["--no-proxy-server"] },
    },
  },
  { name: "firefox", use: { ...devices["Desktop Firefox"] } },
  { name: "webkit", use: { ...devices["Desktop Safari"] } },
  { name: "mobile-webkit", use: { ...devices["iPhone 13"] } }],
  webServer: process.env.PLAYWRIGHT_EXTERNAL_SERVER ? undefined : {
    command: `node ./node_modules/vite/bin/vite.js preview --bypass-lock --host 127.0.0.1 --port ${port} --strictPort`,
    url: `http://127.0.0.1:${port}/CleanText-Studio/`,
    reuseExistingServer: !process.env.CI,
    timeout: 30_000,
  },
});
