import { createHash } from "node:crypto";
import { execFile, spawn } from "node:child_process";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { createServer } from "node:net";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";
import { setTimeout as delay } from "node:timers/promises";
import { chromium, expect } from "@playwright/test";


const [binaryArgument, dataArgument, outputArgument] = process.argv.slice(2);
if (!binaryArgument || !dataArgument || !outputArgument) {
  throw new Error("Expected the executable, isolated data directory, and evidence directory.");
}

const binary = path.resolve(binaryArgument);
const dataHome = path.resolve(dataArgument);
const output = path.resolve(outputArgument);
const profile = path.join(output, "profile");
const config = path.join(output, "config");
const execFileAsync = promisify(execFile);
const binaryHash = createHash("sha256").update(await readFile(binary)).digest("hex");
const records = [];
const diagnostics = { pageErrors: [], consoleErrors: [], clipboardWarnings: [], failedRequests: [] };
const skipNativeClipboard = process.env.CLEANTEXT_SKIP_NATIVE_CLIPBOARD === "1";

await Promise.all([
  mkdir(dataHome, { recursive: true }),
  mkdir(profile, { recursive: true }),
  mkdir(config, { recursive: true }),
  mkdir(output, { recursive: true }),
]);
await writeFile(path.join(config, "intelligence-ui.json"), JSON.stringify({ network: false }));

const port = await new Promise((resolve, reject) => {
  const server = createServer();
  server.on("error", reject);
  server.listen(0, "127.0.0.1", () => {
    const address = server.address();
    if (!address || typeof address === "string") {
      reject(new Error("Could not reserve a WebView2 debugging port."));
      return;
    }
    server.close(() => resolve(address.port));
  });
});

const base = `http://127.0.0.1:${port}`;
const started = performance.now();
const app = spawn(binary, [], {
  cwd: path.dirname(binary),
  env: {
    ...process.env,
    CLEANTEXT_DATA_HOME: dataHome,
    CLEANTEXT_CONFIG_HOME: config,
    WEBVIEW2_USER_DATA_FOLDER: profile,
    WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS:
      `--remote-debugging-address=127.0.0.1 --remote-debugging-port=${port} --lang=en-US`,
  },
  windowsHide: true,
  stdio: "ignore",
});

let browser;
let page;

async function activate(button) {
  await expect(button).toBeEnabled({ timeout: 30_000 });
  await button.evaluate((element) => element.click());
}

async function stage(name, run) {
  const began = performance.now();
  const result = await run();
  records.push({ name, elapsedMs: Math.round(performance.now() - began), result });
  await writeFile(path.join(output, "native-non-ai-acceptance.json"), JSON.stringify({
    binary,
    executableSha256: binaryHash,
    runtime: "Windows WebView2 with isolated data, config, and profile",
    aiInferenceOrModelLoadOperations: 0,
    stages: records,
  }, null, 2) + "\n");
  return { elapsedMs: Math.round(performance.now() - began), result };
}

try {
  const deadline = Date.now() + 30_000;
  while (Date.now() < deadline) {
    if (app.exitCode !== null) throw new Error("The application exited before WebView2 started.");
    try {
      const response = await fetch(`${base}/json/version`, { signal: AbortSignal.timeout(500) });
      if (response.ok) break;
    } catch { /* Wait for WebView2 to initialize. */ }
    await delay(250);
  }

  browser = await chromium.connectOverCDP(base, { timeout: 15_000 });
  const context = browser.contexts()[0];
  page = context.pages()[0] ?? await context.waitForEvent("page", { timeout: 10_000 });
  page.on("pageerror", (error) => diagnostics.pageErrors.push(error.message));
  page.on("console", (message) => {
    if (message.type() === "error") diagnostics.consoleErrors.push(message.text());
    if (message.type() === "warning" && message.text().includes("Tauri clipboard")) diagnostics.clipboardWarnings.push(message.text());
  });
  page.on("requestfailed", (request) => diagnostics.failedRequests.push({
    url: request.url(),
    error: request.failure()?.errorText ?? "unknown",
  }));

  const button = (name) => page.getByRole("button", { name, exact: true });
  await page.waitForSelector("#source-editor", { timeout: 30_000 });
  const startupMs = Math.round(performance.now() - started);
  await page.evaluate(() => {
    localStorage.setItem("cleantext-language", "en_US");
    localStorage.setItem("cleantext-auto-updates", "false");
  });
  await page.reload();
  await expect(button("Settings & About")).toBeVisible({ timeout: 20_000 });

  await stage("clean the structured-text sample in the packaged desktop app", async () => {
    await activate(button("Load example"));
    const source = page.getByTestId("source-editor");
    const preview = page.getByTestId("result-preview");
    await expect(source).toContainText("Water quality field notes");
    await activate(button("Clean text"));
    await expect(preview.locator("table")).toBeVisible({ timeout: 25_000 });
    await expect(preview.locator("math")).toHaveCount(3);
    await page.screenshot({ path: path.join(output, "native-cleaning-sample.png") });
    return { structuredTable: true, renderedMathBlocks: 3 };
  });

  await stage("recover a damaged mixed-language table and nested equations", async () => {
    const example = fileURLToPath(new URL("../../evaluation/showcase/field-notes.md", import.meta.url));
    const content = await readFile(example, "utf8");
    const source = page.getByTestId("source-editor");
    await source.fill(content);
    await activate(button("Clean text"));
    const preview = page.getByTestId("result-preview");
    await expect(preview.locator("tr")).toHaveCount(3, { timeout: 25_000 });
    await expect(preview.locator("td math")).toHaveCount(2);
    await expect(preview.locator("math")).toHaveCount(3);
    await expect(preview.locator("td code")).toHaveText("a|b");
    await expect(preview.locator("ol > li")).toHaveText(["Keep the raw series.", "Check protocol."]);
    await expect(preview).toContainText("0.025 mg");
    await expect(preview).not.toContainText("🚀");
    await page.screenshot({ path: path.join(output, "desktop-field-notes.png") });
    return { inputSha256: createHash("sha256").update(content).digest("hex"), tableRows: 3, tableEquations: 2, totalEquations: 3 };
  });

  await stage("resize AI Writing panes with pointer and keyboard", async () => {
    await page.getByRole("navigation", { name: "Workspace" })
      .getByRole("button", { name: "AI Writing", exact: true }).click();
    const writing = page.locator(".writing-page");
    const source = writing.getByRole("textbox", { name: "Source", exact: true });
    const original = "Keep this RC1 draft intact while resizing the writing workspace.";
    await source.fill(original);
    const separator = writing.getByRole("separator", { name: "Resize source and result panes" });
    await expect(separator).toHaveAttribute("aria-valuenow", "50");
    const bounds = await separator.boundingBox();
    expect(bounds).not.toBeNull();
    if (!bounds) throw new Error("The AI Writing pane separator is not visible.");
    const split = await writing.locator(".product-split").boundingBox();
    if (!split) throw new Error("The writing panes are not visible.");
    await page.mouse.move(bounds.x + bounds.width / 2, bounds.y + bounds.height / 2);
    await page.mouse.down();
    await page.mouse.move(split.x + split.width * 0.60, bounds.y + bounds.height / 2, { steps: 5 });
    await page.mouse.up();
    await expect(separator).toHaveAttribute("aria-valuenow", "60");
    await expect(source).toHaveValue(original);
    await separator.focus();
    await page.keyboard.press("ArrowLeft");
    await expect(separator).toHaveAttribute("aria-valuenow", "57");
    await page.keyboard.press("Escape");
    await expect(separator).toHaveAttribute("aria-valuenow", "50");
    await expect(source).toHaveValue(original);
    await page.screenshot({ path: path.join(output, "native-ai-writing-resize.png") });
    return { pointerResize: true, keyboardResize: true, draftPreserved: true };
  });

  const promptResult = await stage("create, save, and reopen a Prompt Studio task", async () => {
    await activate(button("Prompt Studio"));
    const studio = page.locator(".studio-page");
    const quickStart = studio.locator(".prompt-quick-start");
    const objective = quickStart.locator("textarea");
    const taskText = "Find and explain the cause of a failing unit test.";
    await objective.fill(taskText);
    await quickStart.getByRole("combobox", { name: "Scenario templates" }).selectOption({ label: "Fix a bug" });
    const templatePreview = quickStart.locator(".prompt-template-preview");
    await expect(templatePreview).toBeVisible();
    await expect(templatePreview.locator("strong")).toHaveText("Fix a bug");
    await expect(templatePreview.locator("span")).toContainText(/\S/, { timeout: 20_000 });
    await quickStart.getByRole("button", { name: "Use template", exact: true }).click();
    const assetTitle = studio.locator(".prompt-asset-title");
    await expect(assetTitle).toBeVisible({ timeout: 20_000 });
    await assetTitle.fill("RC1 clipboard regression");
    await studio.getByRole("button", { name: "Preview", exact: true }).click();
    await studio.getByRole("button", { name: "Plain text", exact: true }).click();
    const rendered = studio.locator("pre.product-preview").first();
    await expect(rendered).toContainText(taskText, { timeout: 20_000 });
    const renderedText = (await rendered.textContent()) ?? "";
    let copyNotice = null;
    let windowsClipboardText = "";
    let windowsClipboardError = "";
    let pasteRoundTripMatches = null;
    if (!skipNativeClipboard) {
      await studio.locator(".prompt-task-actions").getByRole("button", { name: "Copy", exact: true }).click();
      const status = studio.getByRole("status");
      await expect(status).toContainText("Copied to clipboard.");
      copyNotice = await status.textContent();
      try {
        const { stdout } = await execFileAsync("powershell.exe", [
          "-NoProfile", "-STA", "-Command", "Get-Clipboard -Raw",
        ], { timeout: 10_000, windowsHide: true });
        windowsClipboardText = stdout;
      } catch (error) {
        windowsClipboardError = error instanceof Error ? error.message : String(error);
      }

      await activate(button("AI Writing"));
      const writing = page.locator(".writing-page");
      const writingSource = writing.getByRole("textbox", { name: "Source", exact: true });
      await writingSource.fill("");
      await writing.getByRole("button", { name: "Paste", exact: true }).click();
      await expect(writingSource).toHaveValue(renderedText.replace(/\r\n/g, "\n"));
      const pastedText = await writingSource.inputValue();
      pasteRoundTripMatches = pastedText.replace(/\r\n/g, "\n") === renderedText.replace(/\r\n/g, "\n");
    }

    await activate(button("Prompt Studio"));
    const activeStudio = page.locator(".studio-page");
    await activeStudio.locator(".prompt-task-actions").getByRole("button", { name: "Save version", exact: true }).click();
    // saveVersion awaits the IndexedDB commit and only then switches to the versions
    // panel; waiting for that panel guarantees the write flushed before reload.
    await expect(activeStudio.getByRole("region", { name: "Versions" })).toContainText("Manual snapshot", { timeout: 20_000 });
    await page.reload();
    await activate(button("Prompt Studio"));
    const reopened = page.locator(".studio-page");
    await expect(reopened.locator(".prompt-asset-title")).toHaveValue("RC1 clipboard regression", { timeout: 20_000 });
    await reopened.getByRole("button", { name: "Preview", exact: true }).click();
    await reopened.getByRole("button", { name: "Plain text", exact: true }).click();
    await expect(reopened.locator("pre.product-preview").first()).toContainText(taskText, { timeout: 20_000 });
    await page.screenshot({ path: path.join(output, "native-prompt-studio-reopened.png") });

    return {
      templatePreview: true,
      renderedObjective: true,
      copyNoticeText: copyNotice?.trim() ?? "",
      copyNotice: copyNotice?.includes("Copied to clipboard.") ?? false,
      windowsClipboardMatches: windowsClipboardText.replace(/\r\n/g, "\n").trimEnd() === renderedText.trimEnd(),
      windowsClipboardCharacters: windowsClipboardText.length,
      windowsClipboardError,
      aiWritingPasteRoundTripMatches: pasteRoundTripMatches,
      nativeClipboardValidation: skipNativeClipboard ? "NOT_RUN" : "RUN",
      savedPromptReopened: true,
    };
  });

  const clipboardPassed = skipNativeClipboard
    ? null
    : promptResult.result.copyNotice
      && promptResult.result.windowsClipboardMatches
      && promptResult.result.aiWritingPasteRoundTripMatches;
  const noPageErrors = diagnostics.pageErrors.length === 0 && diagnostics.consoleErrors.length === 0;
  const installedVersion = (await page.locator(".status-version").textContent())?.trim() ?? "";
  const metadata = JSON.parse(await readFile(new URL("../package.json", import.meta.url), "utf8"));
  if (installedVersion !== "v" + metadata.version) {
    throw new Error(`The installed application's status bar showed '${installedVersion}' instead of 'v${metadata.version}'.`);
  }
  const report = {
    date: new Date().toISOString(),
    executableSha256: binaryHash,
    runtime: "Windows WebView2 with isolated data, config, and profile",
    startupMs,
    installedVersion,
    aiInferenceOrModelLoadOperations: 0,
    nativeClipboardValidation: skipNativeClipboard ? "NOT_RUN" : clipboardPassed ? "PASS" : "FAIL",
    stages: records,
    diagnostics,
    status: (skipNativeClipboard || clipboardPassed) && noPageErrors ? "PASS" : "PARTIAL",
  };
  await writeFile(path.join(output, "native-non-ai-acceptance.json"), JSON.stringify(report, null, 2) + "\n");
  console.log(JSON.stringify({ status: report.status, startupMs, clipboardPassed, noPageErrors }));
  if (report.status !== "PASS") process.exitCode = 2;
} catch (error) {
  if (page) {
    await page.screenshot({ path: path.join(output, "failure.png"), timeout: 4_000 }).catch(() => undefined);
  }
  await writeFile(path.join(output, "native-non-ai-failure.txt"), String(error) + "\n");
  throw error;
} finally {
  try {
    if (app.exitCode === null && app.pid) {
      // Let Tauri shut down its managed children before testing uninstallation.
      await execFileAsync("powershell.exe", [
        "-NoProfile", "-NonInteractive", "-Command",
        `$p=Get-Process -Id ${app.pid} -ErrorAction Stop; if (!$p.CloseMainWindow() -or !$p.WaitForExit(15000)) {exit 1}`,
      ], { windowsHide: true, timeout: 20_000 });
    }
  } catch (error) {
    if (app.exitCode === null) app.kill();
    throw error;
  } finally {
    await browser?.close();
  }
}
