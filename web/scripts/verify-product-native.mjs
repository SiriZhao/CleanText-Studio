import { execFile, spawn } from "node:child_process";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { createServer } from "node:net";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";
import { setTimeout as delay } from "node:timers/promises";
import { chromium, expect } from "@playwright/test";

const [binary, modelData, output] = process.argv.slice(2).map((item) => path.resolve(item));
if (!binary || !modelData || !output) throw new Error("Expected executable, isolated model/runtime data, and evidence directory.");
const profile = path.join(output, "profile");
const config = path.join(output, "config");
const freshModel = process.env.CLEANTEXT_TEST_FRESH_MODEL === "1";
await Promise.all([mkdir(profile, { recursive: true }), mkdir(config, { recursive: true })]);
await writeFile(path.join(config, "intelligence-ui.json"), JSON.stringify({ network: freshModel }));

const port = await new Promise((resolve, reject) => {
  const server = createServer();
  server.on("error", reject);
  server.listen(0, "127.0.0.1", () => {
    const { port } = server.address();
    server.close(() => resolve(port));
  });
});
const base = "http://127.0.0.1:" + port;
const started = performance.now();
const app = spawn(binary, [], {
  cwd: path.dirname(binary),
  env: {
    ...process.env,
    CLEANTEXT_DATA_HOME: modelData,
    CLEANTEXT_CONFIG_HOME: config,
    WEBVIEW2_USER_DATA_FOLDER: profile,
    WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS: "--remote-debugging-address=127.0.0.1 --remote-debugging-port=" + port + " --lang=en-US",
  },
  windowsHide: true,
  stdio: "ignore",
});
let browser;
const records = [];
let currentPage;
async function activate(button) {
  await expect(button).toBeEnabled({ timeout: 30_000 });
  await button.evaluate((element) => element.click());
}
async function stage(name, run) {
  const started = performance.now();
  await run();
  records.push({ name, elapsedMs: Math.round(performance.now() - started) });
  await writeFile(path.join(output, "native-e2e.json"), JSON.stringify(records, null, 2));
}
try {
  const deadline = Date.now() + 30_000;
  while (Date.now() < deadline) {
    if (app.exitCode !== null) throw new Error("The app exited before WebView2 started.");
    try {
      const status = await fetch(base + "/json/version", { signal: AbortSignal.timeout(500) });
      if (status.ok) break;
    } catch { /* Wait for the process to initialize. */ }
    await delay(250);
  }
  browser = await chromium.connectOverCDP(base, { timeout: 15_000 });
  const ctx = browser.contexts()[0];
  const page = ctx.pages()[0] ?? await ctx.waitForEvent("page", { timeout: 10_000 });
  currentPage = page;
  const ui = (name) => page.getByRole("button", { name, exact: true });
  await page.waitForSelector("#source-editor", { timeout: 30_000 });
  const startupMs = performance.now() - started;
  await page.evaluate(() => {
    localStorage.setItem("cleantext-language", "en_US");
    localStorage.setItem("cleantext-auto-updates", "false");
  });
  await page.reload();
  await expect(ui("Settings & About")).toBeVisible({ timeout: 20_000 });
  const source = page.getByTestId("source-editor");
  const result = page.getByTestId("result-preview");

  if (process.env.CLEANTEXT_GUI_BENCHMARK) {
    const { measureProductGui } = await import("./measure-product-gui.mjs");
    await measureProductGui(page, path.resolve(process.env.CLEANTEXT_GUI_BENCHMARK), output, startupMs);
  } else {
  await stage("native-sample-cleaning-before-loading-a-model", async () => {
    await activate(ui("Load example"));
    await expect(source).toContainText("Water quality field notes");
    await activate(ui("Clean text"));
    await expect(result.locator("table")).toBeVisible({ timeout: 25_000 });
    await expect(result.locator("math")).toHaveCount(3);
    await page.screenshot({ path: path.join(output, "native-sample-math.png") });
  });

  await stage(freshModel ? "download-verify-and-load-qwen-2b" : "load-verified-qwen-2b-offline", async () => {
    await activate(ui("Settings & About"));
    await activate(ui("AI and models"));
    const row = page.locator(".model-row").filter({ hasText: "Qwen3.5-2B" });
    if (freshModel) {
      await expect(row.getByRole("button", { name: "Download", exact: true })).toBeEnabled({ timeout: 30_000 });
      await activate(row.getByRole("button", { name: "Download", exact: true }));
      const loadButton = row.getByRole("button", { name: "Load", exact: true });
      const notice = page.locator(".product-stack > p[role='status']").last();
      const outcome = await Promise.race([
        loadButton.waitFor({ state: "visible", timeout: 420_000 }).then(() => "installed"),
        notice.waitFor({ state: "visible", timeout: 420_000 }).then(() => "notice"),
      ]);
      if (outcome === "notice" && !(await loadButton.isVisible().catch(() => false))) {
        throw new Error("Model download did not complete: " + (await notice.textContent())?.trim());
      }
    }
    await expect(row.getByRole("button", { name: "Load", exact: true })).toBeVisible({ timeout: 30_000 });
    await activate(row.getByRole("button", { name: "Load", exact: true }));
    await expect(row.getByRole("button", { name: "Unload", exact: true })).toBeVisible({ timeout: 90_000 });
    await page.screenshot({ path: path.join(output, "native-model-loaded.png") });
  });

  const writing = page.locator(".writing-page");
  let writtenText = "";
  await stage("native-writing-academic-generation-diff-and-apply", async () => {
    await activate(page.getByRole("navigation", { name: "Workspace" }).getByRole("button", { name: "AI Writing", exact: true }));
    await writing.getByRole("textbox", { name: "Source", exact: true }).fill("This survey was kind of important. The team was pretty careful when they reviewed the samples.");
    await activate(writing.getByRole("button", { name: "Rewrite in a style", exact: true }));
    await writing.getByLabel("Style", { exact: true }).selectOption("academic");
    await activate(writing.getByRole("button", { name: "Generate", exact: true }));
    await expect(writing.getByRole("textbox", { name: "Result", exact: true })).toHaveValue(/\S/, { timeout: 90_000 });
    await expect(writing.locator("p[role=status]")).toContainText("Result ready", { timeout: 90_000 });
    await activate(writing.getByRole("button", { name: "Diff", exact: true }));
    const changes = writing.getByRole("checkbox", { name: "Use this change" });
    expect(await changes.count()).toBeGreaterThan(0);
    await changes.first().uncheck();
    await page.screenshot({ path: path.join(output, "native-writing-diff.png") });
    await activate(writing.getByRole("button", { name: "Apply to source", exact: true }));
    await expect(writing.locator("p[role=status]")).toContainText("Result applied");
    const resultMenu = writing.locator(".writing-result-menu");
    await resultMenu.locator("summary").click();
    await activate(resultMenu.getByRole("button", { name: "Open in Format Converter", exact: true }));
    await expect(source).toContainText(/\S/);
    writtenText = await source.innerText();
  });

  await stage("native-prompt-tests-compare-versions", async () => {
    await activate(ui("Prompt Studio"));
    const studio = page.locator(".studio-page");
    await studio.getByRole("textbox", { name: "What should the agent do?" }).fill("Return only the word Blue.");
    await activate(studio.getByRole("button", { name: "Start with a blank prompt", exact: true }));
    await activate(studio.getByRole("button", { name: "Save version", exact: true }));
    await expect(studio.getByText("Manual snapshot", { exact: false })).toBeVisible();
    const reviewMenu = studio.locator(".prompt-panel-menu").first();
    await reviewMenu.locator("summary").click();
    await activate(reviewMenu.getByRole("button", { name: "Playground", exact: true }));
    await studio.getByRole("textbox", { name: "Test input", exact: true }).fill("Which color should you report?");
    await studio.getByRole("textbox", { name: /Assertions, one per line/ }).fill("contains:Blue");
    const inspector = studio.getByRole("complementary", { name: "Inspector" });
    await inspector.getByRole("spinbutton", { name: "Temperature" }).fill("0");
    await inspector.getByRole("spinbutton", { name: "Maximum output tokens" }).fill("128");
    await studio.getByLabel(/Comparison version/).selectOption({ label: "Manual snapshot" });
    const run = studio.getByRole("button", { name: "Run tests", exact: true });
    await activate(run);
    await expect(studio.locator("summary").filter({ hasText: /qwen3\.5-2b/ })).toHaveCount(2, { timeout: 90_000 });
    await expect(studio.getByText("✓ contains:Blue", { exact: true })).toHaveCount(2);
    await page.screenshot({ path: path.join(output, "native-prompt-playground.png") });
    const rerun = studio.getByRole("button", { name: "Rerun", exact: true }).last();
    await expect(rerun).toBeEnabled({ timeout: 90_000 });
    await activate(rerun);
    await expect(studio.getByText("✓ contains:Blue", { exact: true })).toHaveCount(1, { timeout: 90_000 });
    await expect(studio.getByRole("button", { name: "Rerun", exact: true })).toHaveCount(1);
  });

  if (process.env.CLEANTEXT_TEST_SECOND_MODEL === "1") {
    await stage("native-prompt-tests-two-local-models", async () => {
      const studio = page.locator(".studio-page");
      await studio.getByLabel("Compare with another model").selectOption("qwen3.5-4b-q4km");
      const repeat = studio.getByRole("button", { name: "Run tests", exact: true });
      await activate(repeat);
      await expect(studio.locator("summary").filter({ hasText: /qwen3\.5-4b/ })).toHaveCount(2, { timeout: 180_000 });
      await expect(studio.getByText("✓ contains:Blue", { exact: true })).toHaveCount(4, { timeout: 90_000 });
      await expect(repeat).toBeEnabled({ timeout: 90_000 });
      await studio.getByText("✓ contains:Blue", { exact: true }).last().scrollIntoViewIfNeeded();
      await page.screenshot({ path: path.join(output, "native-prompt-two-models.png") });
    });
  }

  if (process.env.CLEANTEXT_TEST_LONG_PROMPT === "1") {
    await stage("native-long-prompt-token-compression-and-version", async () => {
      const studio = page.locator(".studio-page");
      const action = (name) => studio.getByRole("button", { name, exact: true });
      const inspector = studio.getByRole("complementary", { name: "Inspector" });
      await activate(action("Quick start"));
      await studio.getByRole("textbox", { name: "What should the agent do?" }).fill("Prepare a document review.");
      await activate(action("Start with a blank prompt"));
      await activate(action("Structured"));
      const requirement = "Never replace the original files.";
      const acceptance = "Must include the checksum in the final report.";
      const sections = Array.from({ length: 90 }, (_, index) => {
        const prose = "Review item " + (index + 1) + " and document its exact title and location.";
        return [prose, prose];
      });
      const body = [requirement, acceptance, ...sections.flat()].join("\n\n\n\n\n");
      await studio.getByRole("textbox", { name: "Source", exact: true }).fill(body);
      await activate(action("Analysis"));
      await studio.getByRole("combobox", { name: "Action", exact: true }).selectOption("compress");
      await activate(action("Compress"));
      const measure = inspector.getByRole("button", { name: "Measure with the local tokenizer", exact: true });
      await activate(measure);
      const diff = studio.locator(".product-diff");
      await expect(diff).toContainText(requirement, { timeout: 30_000 });
      await expect(diff).toContainText(acceptance);
      const real = studio.getByText(/\d+ → \d+ raw text tokens/);
      await expect(real).toBeVisible({ timeout: 30_000 });
      const counts = (await real.textContent()).match(/\d+/g).map(Number);
      expect(counts[1]).toBeLessThan(counts[0]);
      await activate(action("Apply to source"));
      const applied = await studio.getByRole("textbox", { name: "Source", exact: true }).inputValue();
      const kept = [requirement, acceptance, ...sections.map(([prose]) => prose)];
      expect(applied.split("\n\n")).toEqual(kept);
      await activate(action("Save version"));
      await expect(studio.getByText("Manual snapshot", { exact: false })).toBeVisible();
      await writeFile(path.join(output, "native-long-prompt-tokens.json"), JSON.stringify({
        characters: body.length, original_tokens: counts[0], compacted_tokens: counts[1], checks: [requirement, acceptance],
        retained_unique_paragraphs: kept.length, removed_repeated_paragraphs: sections.length,
        mode: "deterministic compression with Qwen 3.5 2B local tokenizer",
      }, null, 2));
      await activate(action("Quick start"));
    });
  }

  await stage("native-codex-project-attachment-optimization-and-version-recovery", async () => {
    const studio = page.locator(".studio-page");
    const action = (name) => studio.getByRole("button", { name, exact: true });
    const inspector = studio.getByRole("complementary", { name: "Inspector" });
    await studio.getByRole("combobox", { name: "New asset" }).selectOption("project");
    await studio.locator('input[aria-label="Name"]').fill("Release documentation");
    await studio.locator("main, .studio-layout > div").getByRole("textbox", { name: "Source", exact: true })
      .fill("The release uses examples from the public guide. Keep existing terminology.");
    await action("Quick start").click();
    await studio.getByRole("textbox", { name: "What should the agent do?" }).fill("Write a concise documentation review instruction.");
    await action("Use template").click();
    await studio.locator('input[aria-label="Name"]').fill("Codex documentation review");
    await action("Configuration").click();
    await inspector.locator("select").first().selectOption("codex");
    await action("Context").click();
    await inspector.locator("select").first().selectOption({ label: "Release documentation" });
    await inspector.locator("select").nth(1).selectOption("brief");
    await inspector.locator('input[type="file"]').setInputFiles({
      name: "README.md", mimeType: "text/markdown", buffer: Buffer.from("# Release documentation\nPreserve the headings."),
    });
    await inspector.getByText("README.md", { exact: false }).first().click();
    await inspector.getByLabel("Include in context").check();
    if (process.env.CLEANTEXT_TEST_SCOPED_AI === "1") {
      await activate(inspector.getByRole("button", { name: "Summarize selection with AI", exact: true }));
      const heading = inspector.locator("summary").filter({ hasText: /Attachment summary/ });
      await expect(heading).toBeVisible({ timeout: 90_000 });
      await heading.evaluate((element) => element.click());
      await expect(inspector.getByLabel("Use summary in context")).toBeVisible();
      await inspector.getByLabel("Use summary in context").check();
      await expect(inspector.getByLabel("Use summary in context")).toBeChecked();
    }
    await action("Variables").click();
    await inspector.getByText("requirements", { exact: false }).first().click();
    await inspector.getByRole("textbox", { name: "requirements", exact: true }).fill("Preserve the headings.");
    await studio.getByRole("combobox", { name: "Action", exact: true }).selectOption("Generate");
    await action("Generate").click();
    await expect(action("Reject candidate")).toBeVisible({ timeout: 90_000 });
    await action("Apply to source").click();
    await action("Optimize Objective").click();
    await expect(action("Reject candidate")).toBeVisible({ timeout: 90_000 });
    await action("Reject candidate").click();
    const reviewMenu = studio.locator(".prompt-panel-menu").first();
    await reviewMenu.locator("summary").click();
    await activate(reviewMenu.getByRole("button", { name: "Problems", exact: true }));
    await expect(action("Review with AI")).toBeEnabled();
    await action("Review with AI").click();
    await expect(studio.locator("pre.product-preview")).toContainText(/\w/, { timeout: 90_000 });
    await expect(action("Review with AI")).toBeEnabled({ timeout: 90_000 });
    const advancedMenu = studio.locator(".prompt-panel-menu").nth(1);
    await advancedMenu.locator("summary").click();
    await activate(advancedMenu.getByRole("button", { name: "Versions", exact: true }));
    await expect(studio.getByRole("button", { name: "Restore original", exact: true }).first()).toBeVisible();
    await studio.getByRole("button", { name: "Restore original", exact: true }).last().click();
    await action("Preview").click();
    await action("Target platform").click();
    await expect(studio.locator(".product-compare pre").first()).toContainText("Codex");
    await page.screenshot({ path: path.join(output, "native-codex-review.png") });
  });

  await stage("native-cleaning-keeps-working-with-model-loaded", async () => {
    await ui("Text cleanup").click();
    await source.fill("# Test document\n\nThe preview should keep this sentence.");
    await ui("Clean text").click();
    await expect(result).toContainText("The preview should keep this sentence.");
  });
  await writeFile(path.join(output, "native-writing.txt"), writtenText, "utf8");
  if (process.env.CLEANTEXT_TEST_NATIVE_SAVE === "1") {
    await stage("native-converter-exports-applied-writing-to-word", async () => {
      await activate(ui("File conversion"));
      await source.fill(writtenText);
      await page.getByLabel("Target format").selectOption("docx");
      await activate(ui("Convert document"));
      await expect(result).toBeVisible({ timeout: 25_000 });
      await activate(ui("Export TXT"));
      const destination = path.join(output, "native-writing.docx");
      const picker = promisify(execFile)("powershell.exe", [
        "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
        fileURLToPath(new URL("./save-native-fixture.ps1", import.meta.url)),
        "-AppProcessId", String(app.pid), "-Destination", destination,
      ], { timeout: 30_000, windowsHide: true });
      await Promise.all([picker, activate(ui("DOCX"))]);
      await expect.poll(async () => (await readFile(destination).catch(() => Buffer.alloc(0))).subarray(0, 2).toString(),
        { timeout: 15_000 }).toBe("PK");
    });

  }
  console.log("Native scenarios complete: " + records.length);
  }
} catch (error) {
  if (currentPage) {
    await currentPage.screenshot({ path: path.join(output, "failure.png"), timeout: 4000 }).catch(() => undefined);
    const scope = currentPage.locator(".studio-page, .writing-page, main").first();
    const snapshot = await scope.ariaSnapshot({ timeout: 4000 }).catch(() => "");
    await writeFile(path.join(output, "failure-ui.txt"), snapshot);
  }
  throw error;
} finally {
  if (app.exitCode === null) app.kill();
  await browser?.close();
}
