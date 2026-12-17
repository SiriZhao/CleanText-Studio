import { execFile, spawn } from "node:child_process";
import { promisify } from "node:util";
import { createServer } from "node:net";
import { lstat, readdir, realpath } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { setTimeout as delay } from "node:timers/promises";
import { chromium, expect } from "@playwright/test";

const runFile = promisify(execFile);
const [phase, executableArgument, caseRootArgument, installRootArgument, profileArgument] = process.argv.slice(2);
if (!["seed", "verify"].includes(phase) || !executableArgument || !caseRootArgument || !installRootArgument || !profileArgument) {
  throw new Error("Expected phase, installed executable, fixture case root, install directory, and profile directory.");
}

const scriptDirectory = path.dirname(fileURLToPath(import.meta.url));
const workspaceRoot = path.resolve(scriptDirectory, "..", "..");
const allowedFixtureRoot = path.join(workspaceRoot, ".tmp", "installer-fixtures");

function isWithin(candidate, root) {
  const relative = path.relative(root, candidate);
  return relative === "" || (relative !== ".." && !relative.startsWith(".." + path.sep) && !path.isAbsolute(relative));
}

async function assertNoReparsePoints(candidate) {
  const fullPath = path.resolve(candidate);
  const root = path.parse(fullPath).root;
  let current = root;
  for (const segment of fullPath.slice(root.length).split(/[\\/]+/).filter(Boolean)) {
    current = path.join(current, segment);
    try {
      const details = await lstat(current);
      if (details.isSymbolicLink()) {
        throw new Error("Refusing a path containing a symbolic link or junction: " + current);
      }
    } catch (error) {
      if (error && typeof error === "object" && "code" in error && error.code === "ENOENT") return;
      throw error;
    }
  }
}

async function resolveContained(candidate, root, description, allowRoot = false) {
  const fullPath = path.resolve(candidate);
  const fullRoot = path.resolve(root);
  if ((!allowRoot && fullPath === fullRoot) || !isWithin(fullPath, fullRoot)) {
    throw new Error(description + " escapes its allowed root: " + fullPath);
  }
  await assertNoReparsePoints(fullPath);
  const [resolvedPath, resolvedRoot] = await Promise.all([realpath(fullPath), realpath(fullRoot)]);
  if ((!allowRoot && resolvedPath === resolvedRoot) || !isWithin(resolvedPath, resolvedRoot)) {
    throw new Error("Resolved " + description + " escapes its allowed root: " + resolvedPath);
  }
  return resolvedPath;
}

const caseRoot = await resolveContained(caseRootArgument, allowedFixtureRoot, "fixture case");
const installRoot = await resolveContained(installRootArgument, caseRoot, "install directory");
const profileRoot = await resolveContained(profileArgument, caseRoot, "WebView2 profile");
const executable = await resolveContained(executableArgument, installRoot, "installed application executable");
if (path.dirname(executable) !== installRoot || path.basename(executable).toLowerCase() !== "cleantext-studio.exe") {
  throw new Error("The application executable must be cleantext-studio.exe directly inside the fixture install directory.");
}
if (isWithin(installRoot, profileRoot) || isWithin(profileRoot, installRoot)) {
  throw new Error("The install directory and WebView2 profile must be separate fixture paths.");
}

const caseName = path.basename(caseRoot);
const expectedTitle = "CleanText Studio persistence fixture - " + caseName;
const expectedBody = "Created through the installed Prompt Studio UI for installer persistence verification. Case: " + caseName + ".";
const appData = await resolveContained(path.join(profileRoot, "RoamingAppData"), caseRoot, "fixture roaming profile");
const localAppData = await resolveContained(path.join(profileRoot, "LocalAppData"), caseRoot, "fixture local profile");
const configHome = await resolveContained(path.join(appData, "CleanText Studio"), caseRoot, "fixture product configuration");
const dataHome = await resolveContained(path.join(localAppData, "CleanText Studio"), caseRoot, "fixture product data");
const temporaryDirectory = await resolveContained(path.join(profileRoot, "Temp"), caseRoot, "fixture temporary directory");
const webViewProfile = await resolveContained(path.join(profileRoot, "WebView2"), caseRoot, "WebView2 user data directory");

const port = await new Promise((resolve, reject) => {
  const server = createServer();
  server.once("error", reject);
  server.listen(0, "127.0.0.1", () => {
    const address = server.address();
    if (!address || typeof address === "string") {
      server.close();
      reject(new Error("Could not reserve a local WebView2 debugging port."));
      return;
    }
    server.close((error) => error ? reject(error) : resolve(address.port));
  });
});
const cdpBase = "http://127.0.0.1:" + port;
const app = spawn(executable, [], {
  cwd: installRoot,
  env: {
    ...process.env,
    APPDATA: appData,
    LOCALAPPDATA: localAppData,
    TEMP: temporaryDirectory,
    TMP: temporaryDirectory,
    CLEANTEXT_CONFIG_HOME: configHome,
    CLEANTEXT_DATA_HOME: dataHome,
    WEBVIEW2_USER_DATA_FOLDER: webViewProfile,
    WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS:
      "--remote-debugging-address=127.0.0.1 --remote-debugging-port=" + port + " --lang=en-US",
  },
  windowsHide: true,
  stdio: ["ignore", "pipe", "pipe"],
});

let spawnError;
app.once("error", (error) => { spawnError = error; });

const appOutputLimit = 16_384;
let appOutput = "";

function recordAppOutput(chunk) {
  appOutput = (appOutput + chunk.toString("utf8")).slice(-appOutputLimit);
}

app.stdout.on("data", recordAppOutput);
app.stderr.on("data", recordAppOutput);

function appOutputTail() {
  const trimmed = appOutput.trim();
  if (trimmed === "") return "The installed application produced no console output.";
  return "Application output:\n" + trimmed;
}

async function collectLaunchDiagnostics() {
  const sections = [];
  try {
    const listing = await runFile("tasklist", ["/FO", "CSV", "/NH"]);
    const relevant = listing.stdout
      .split(/\r?\n/)
      .filter((line) => /cleantext|msedgewebview|msedge/i.test(line))
      .join("\n");
    sections.push("Relevant processes:\n" + (relevant || "none"));
  } catch (error) {
    sections.push("Process listing failed: " + error.message);
  }
  try {
    const entries = await readdir(installRoot);
    sections.push("Install directory entries:\n" + entries.join("\n"));
  } catch (error) {
    sections.push("Install directory listing failed: " + error.message);
  }
  try {
    const sockets = await runFile("netstat", ["-ano"]);
    const listening = sockets.stdout
      .split(/\r?\n/)
      .filter((line) => line.includes("LISTENING") && line.includes(":" + port));
    sections.push("Listeners on port " + port + ":\n" + (listening.join("\n") || "none"));
  } catch (error) {
    sections.push("Socket listing failed: " + error.message);
  }
  try {
    const titles = await runFile("powershell", [
      "-NoProfile",
      "-Command",
      "Get-Process cleantext-studio -ErrorAction SilentlyContinue | Select-Object -ExpandProperty MainWindowTitle",
    ]);
    sections.push("Main window titles:\n" + (titles.stdout.trim() || "(none)"));
  } catch (error) {
    sections.push("Window title lookup failed: " + error.message);
  }
  try {
    const policy = await runFile("powershell", [
      "-NoProfile",
      "-Command",
      "foreach ($path in @('HKLM:\\SOFTWARE\\Policies\\Microsoft\\Edge', 'HKLM:\\SOFTWARE\\Policies\\Microsoft\\EdgeWebView', 'HKCU:\\SOFTWARE\\Policies\\Microsoft\\Edge')) { $value = (Get-ItemProperty -Path $path -ErrorAction SilentlyContinue).RemoteDebuggingAllowed; Write-Output ($path + ' RemoteDebuggingAllowed=' + $value) }",
    ]);
    sections.push("Remote debugging policy:\n" + policy.stdout.trim());
  } catch (error) {
    sections.push("Policy lookup failed: " + error.message);
  }
  return sections.join("\n\n");
}

let browser;

async function readPromptAsset(page, title) {
  return page.evaluate((expectedTitle) => new Promise((resolve, reject) => {
    const opening = indexedDB.open("cleantext-workspace", 1);
    opening.onerror = () => reject(opening.error ?? new Error("Could not open the Prompt Studio database."));
    opening.onblocked = () => reject(new Error("Prompt Studio database access was blocked."));
    opening.onsuccess = () => {
      const database = opening.result;
      if (!database.objectStoreNames.contains("documents")) {
        database.close();
        resolve(null);
        return;
      }
      const transaction = database.transaction("documents", "readonly");
      const request = transaction.objectStore("documents").get("cleantext-prompt-studio-v1");
      let value;
      request.onsuccess = () => { value = request.result ?? null; };
      request.onerror = () => {
        database.close();
        reject(request.error ?? new Error("Could not read Prompt Studio data."));
      };
      transaction.oncomplete = () => {
        database.close();
        resolve(value?.assets?.find((asset) => asset.title === expectedTitle) ?? null);
      };
      transaction.onabort = () => {
        database.close();
        reject(transaction.error ?? new Error("Prompt Studio database read was aborted."));
      };
    };
  }), title);
}

async function waitForDebugEndpoint() {
  const deadline = Date.now() + 45_000;
  while (Date.now() < deadline) {
    if (spawnError) throw spawnError;
    if (app.exitCode !== null || app.signalCode !== null) {
      throw new Error("Installed application exited before WebView2 started. " + appOutputTail());
    }
    try {
      const response = await fetch(cdpBase + "/json/version", { signal: AbortSignal.timeout(500) });
      if (response.ok) return;
    } catch {
      // The installed app can need several seconds to initialize WebView2.
    }
    await delay(250);
  }
  throw new Error(
    "Timed out waiting for the installed application's WebView2 debugging endpoint. " +
      appOutputTail() +
      "\n" +
      (await collectLaunchDiagnostics()),
  );
}

async function stopApplicationTree() {
  const isRunning = () => app.exitCode === null && app.signalCode === null;
  if (app.pid && process.platform === "win32" && isRunning()) {
    try {
      await runFile("taskkill.exe", ["/PID", String(app.pid), "/T", "/F"], { windowsHide: true, timeout: 10_000 });
    } catch {
      if (isRunning()) app.kill();
    }
  } else if (isRunning()) {
    app.kill();
  }
  if (isRunning()) {
    await Promise.race([
      new Promise((resolve) => app.once("close", resolve)),
      delay(10_000),
    ]);
  }
  if (isRunning()) {
    app.kill();
    throw new Error("Could not stop the installed application after the persistence check.");
  }
}

let actionError;
try {
  await waitForDebugEndpoint();
  browser = await chromium.connectOverCDP(cdpBase, { timeout: 15_000 });
  const context = browser.contexts()[0];
  const page = context.pages()[0] ?? await context.waitForEvent("page", { timeout: 10_000 });
  await page.waitForSelector("#source-editor", { timeout: 30_000 });
  await page.evaluate(() => {
    localStorage.setItem("cleantext-language", "en_US");
    localStorage.setItem("cleantext-auto-updates", "false");
  });
  await page.reload();
  await page.waitForSelector("#source-editor", { timeout: 30_000 });

  const promptStudioButton = page.getByRole("button", { name: "Prompt Studio", exact: true });
  await expect(promptStudioButton).toBeVisible({ timeout: 30_000 });
  await promptStudioButton.click();
  const studio = page.locator(".studio-page");
  await expect(studio).toBeVisible({ timeout: 30_000 });

  if (phase === "seed") {
    await studio.getByRole("button", { name: "Start with a blank prompt", exact: true }).click();
    const titleInput = studio.locator(".prompt-asset-title");
    const bodyInput = studio.getByRole("textbox", { name: "Source", exact: true });
    await expect(titleInput).toBeVisible({ timeout: 15_000 });
    await titleInput.fill(expectedTitle);
    await bodyInput.fill(expectedBody);
  }

  const storedAsset = () => readPromptAsset(page, expectedTitle);
  await expect.poll(storedAsset, { timeout: 30_000, message: "Prompt Studio asset was not persisted in the WebView2 IndexedDB profile." })
    .toMatchObject({ title: expectedTitle, body: expectedBody });

  await studio.getByRole("button", { name: "Asset library", exact: true }).click();
  const library = studio.getByRole("complementary", { name: "Asset library" });
  const assetButton = library.locator(".product-asset")
    .filter({ hasText: expectedTitle })
    .getByRole("button")
    .first();
  await expect(assetButton).toBeVisible({ timeout: 15_000 });
  await assetButton.click();
  await expect(library).toBeHidden();
  await expect(studio.locator(".prompt-asset-title")).toHaveValue(expectedTitle);
  await expect(studio.getByRole("textbox", { name: "Source", exact: true })).toHaveValue(expectedBody);

  console.log(JSON.stringify({
    phase,
    case: caseName,
    indexedDb: "cleantext-workspace/documents/cleantext-prompt-studio-v1",
    title: expectedTitle,
    bodyVerified: true,
  }));
} catch (error) {
  actionError = error;
  throw error;
} finally {
  let cleanupError;
  try {
    await stopApplicationTree();
  } catch (error) {
    cleanupError = error;
  }
  try {
    if (browser) await browser.close();
  } catch (error) {
    cleanupError ??= error;
  }
  if (!actionError && cleanupError) throw cleanupError;
}
