import { once } from "node:events";
import { spawn } from "node:child_process";
import { setTimeout as delay } from "node:timers/promises";

const webDirectory = process.cwd();
const baseUrl = "http://127.0.0.1:4173/CleanText-Studio/";
let preview;
let testExitCode = 1;

try {
  preview = spawn(process.execPath, [
    "./node_modules/vite/bin/vite.js",
    "preview",
    "--bypass-lock",
    "--host",
    "127.0.0.1",
    "--port",
    "4173",
    "--strictPort",
  ], { cwd: webDirectory, stdio: "inherit", windowsHide: true });

  const deadline = Date.now() + 20_000;
  let serverReady = false;
  while (Date.now() < deadline) {
    if (preview.exitCode !== null) {
      throw new Error(`Vite preview exited early with code ${preview.exitCode}.`);
    }

    try {
      const response = await fetch(baseUrl, { signal: AbortSignal.timeout(1_000) });
      if (response.ok) {
        serverReady = true;
        break;
      }
    } catch {
      // Wait for the preview server to start listening.
    }

    await delay(250);
  }

  if (!serverReady) {
    throw new Error("Vite preview did not become ready within 20 seconds.");
  }

  const test = spawn(process.execPath, [
    "./node_modules/playwright/cli.js",
    "test",
    "--project=chromium",
    "--output",
    "../.tmp/v3rc1-playwright-r32-output",
  ], {
    cwd: webDirectory,
    env: {
      ...process.env,
      PLAYWRIGHT_EXTERNAL_SERVER: "1",
      PLAYWRIGHT_CHROMIUM_CHANNEL: "chrome",
      PLAYWRIGHT_PORT: "4173",
    },
    stdio: "inherit",
    windowsHide: true,
  });

  const [code, signal] = await once(test, "exit");
  testExitCode = code ?? 1;
  if (signal) {
    console.error(`Playwright was terminated by ${signal}.`);
    testExitCode = 1;
  }
} catch (error) {
  console.error(error instanceof Error ? error.message : String(error));
  testExitCode = 1;
} finally {
  if (preview && preview.exitCode === null) {
    preview.kill();
    await Promise.race([once(preview, "exit"), delay(2_000)]);
  }
}

process.exitCode = testExitCode;
