import { expect, test } from "@playwright/test";
import { mkdir, readFile } from "node:fs/promises";
import path from "node:path";
import { createRequire } from "node:module";

const { version } = createRequire(import.meta.url)("../package.json");

const [major, minor, patch] = version.split("-")[0].split(".").map(Number);
const nextVersion = `${major}.${minor}.${patch + 1}`;
const nextTag = `v${nextVersion}`;
const downloads = `https://github.com/SiriZhao/CleanText-Studio/releases/download/${nextTag}`;

let screenshotDirectory: string;

test.beforeEach(async ({ page }, info) => {
  screenshotDirectory = path.resolve(process.env.CLEANTEXT_SCREENSHOT_DIR ?? "test-results/screenshots", info.project.name);
  await mkdir(screenshotDirectory, { recursive: true });
  await page.addInitScript(() => {
    if (sessionStorage.getItem("cleantext-e2e-storage-ready") === "1") return;
    localStorage.clear();
    sessionStorage.setItem("cleantext-e2e-storage-ready", "1");
  });
});

test("keeps workspace page titles on one line at desktop width", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 820 });
  await page.goto("./", { waitUntil: "domcontentloaded" });

  const title = page.locator(".workspace-heading h1");
  const titleFitsOneLine = async () => title.evaluate((element) => {
    const style = getComputedStyle(element);
    return element.getBoundingClientRect().height <= Number.parseFloat(style.lineHeight) + 1;
  });

  await expect(title).toBeVisible();
  expect(await titleFitsOneLine()).toBe(true);
  await page.getByRole("button", { name: "File conversion" }).click();
  await expect(title).toHaveText("File conversion");
  expect(await titleFitsOneLine()).toBe(true);
});

test("counts Unicode characters, words, and lines in the source editor", async ({ page }) => {
  await page.goto("./", { waitUntil: "domcontentloaded" });
  await page.getByTestId("source-editor").fill("A😀  B\u00a0中\n");

  const counts = page.locator("#source-stats span");
  await expect(counts.nth(0)).toHaveText("8 characters");
  await expect(counts.nth(1)).toHaveText("3 words");
  await expect(counts.nth(2)).toHaveText("2 lines");
});

test("cleans text and renders the result in the shared editor workspace", async ({ page }) => {
  await page.addInitScript(() => {
    Object.defineProperty(navigator, "clipboard", {
      configurable: true,
      value: { writeText: async () => undefined },
    });
  });
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("./", { waitUntil: "domcontentloaded" });

  const source = page.getByTestId("source-editor");
  await expect(source).toBeVisible();
  await page.locator('input[type="file"]').setInputFiles({
    name: "release-notes.md",
    mimeType: "text/markdown",
    buffer: Buffer.from("# Release notes\n\nKeep the meaning intact.\n\n- First item\n- Second item", "utf-8"),
  });
  await expect(source).toContainText("Release notes");
  await page.getByRole("button", { name: "Clean text" }).click();
  const preview = page.getByTestId("result-preview");
  await expect(preview).toContainText("Release notes");
  await expect(preview).toContainText("First item");
  await expect(page.getByTestId("source-editor")).toContainText("Release notes");
  await page.getByRole("button", { name: "Copy", exact: true }).click();
  await expect(page.locator(".statusbar")).toContainText("Copied to clipboard.");
  await page.getByRole("button", { name: "Export TXT" }).click();
  const textDownload = page.waitForEvent("download");
  await page.getByRole("button", { name: "TXT", exact: true }).click();
  const textFile = await (await textDownload).path();
  expect(await readFile(textFile!, "utf-8")).toContain("Release notes");
  await mkdir(screenshotDirectory, { recursive: true });
  await page.getByRole("button", { name: "Light", exact: true }).click();
  await page.screenshot({ path: path.join(screenshotDirectory, "web-cleaner-light.png"), fullPage: true });
  await page.getByRole("button", { name: "Dark", exact: true }).click();
  await page.screenshot({ path: path.join(screenshotDirectory, "web-cleaner-dark.png"), fullPage: true });
  const navigation = page.getByRole("navigation", { name: "Workspace" });
  for (const name of ["AI Writing", "Prompt Studio"]) {
    await navigation.getByRole("button", { name, exact: true }).click();
    await expect(page.getByRole("heading", { name, exact: true })).toBeVisible();
    await expect(page.locator(".topbar .status-version")).toBeVisible();
    await expect(page.locator(".statusbar")).toHaveCount(0);
  }
  await navigation.getByRole("button", { name: "Text cleanup", exact: true }).click();
  await expect(page.locator(".statusbar .status-version")).toBeVisible();
  await expect(source).toContainText("Release notes");
  expect(errors).toEqual([]);
});

test("transfers a selected source passage into AI Writing", async ({ page }) => {
  await page.goto("./", { waitUntil: "domcontentloaded" });
  const source = page.getByTestId("source-editor");
  const selectedText = "A passage for careful revision.";
  await source.fill(selectedText);
  await source.press("Control+A");
  const mobileResultTab = page.getByRole("tab", { name: "Result", exact: true });
  if (await mobileResultTab.isVisible()) await mobileResultTab.click();
  await page.locator(".result-actions").getByRole("button", { name: "AI Writing", exact: true }).click();

  const writing = page.locator(".writing-page");
  const editor = writing.getByRole("textbox", { name: "Source", exact: true });
  await expect(editor).toHaveValue(selectedText);
  await editor.fill("An updated passage.");
  const navigation = page.getByRole("navigation", { name: "Workspace" });
  await navigation.getByRole("button", { name: "Text cleanup" }).click();
  await navigation.getByRole("button", { name: "AI Writing" }).click();
  await expect(editor).toHaveValue("An updated passage.");
});

test("converts text with a chosen preset and exports a DOCX", async ({ page }) => {
  test.setTimeout(60_000);
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("./", { waitUntil: "domcontentloaded" });
  await page.getByRole("button", { name: "File conversion" }).click();
  await page.getByTestId("source-editor").fill("1. Deployment\n\n- Prepare files\n- Publish release");
  await page.getByLabel("Conversion preset").selectOption("agent-ready");
  await page.getByRole("button", { name: "Convert document" }).click();
  await expect(page.getByTestId("result-preview")).toContainText("Deployment");
  await mkdir(screenshotDirectory, { recursive: true });
  await page.screenshot({ path: path.join(screenshotDirectory, "web-conversion.png"), fullPage: true });

  await page.getByLabel("Target format").selectOption("docx");
  await page.getByRole("button", { name: "Convert document" }).click();
  await expect(page.getByTestId("result-preview")).toBeVisible();
  await page.getByRole("button", { name: "Export TXT" }).click();
  const download = page.waitForEvent("download");
  await page.getByRole("button", { name: "DOCX", exact: true }).click();
  expect((await download).suggestedFilename()).toMatch(/\.docx$/);
});

test("switches theme, persists the sidebar, and fits a phone viewport", async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("./", { waitUntil: "domcontentloaded" });
  const frame = page.getByTestId("app-frame");
  await page.getByRole("button", { name: "Collapse sidebar" }).click();
  await expect(frame).toHaveClass(/sidebar-collapsed/);
  await page.reload({ waitUntil: "domcontentloaded" });
  await expect(frame).toHaveClass(/sidebar-collapsed/);
  await page.getByRole("button", { name: "Expand sidebar" }).click();
  await expect(frame).not.toHaveClass(/sidebar-collapsed/);

  await page.getByRole("button", { name: "Settings & About" }).click();
  const theme = page.locator(".product-settings-content").getByLabel("Theme");
  await page.emulateMedia({ colorScheme: "dark" });
  await theme.selectOption("system");
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await page.emulateMedia({ colorScheme: "light" });
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await theme.selectOption("light");
  await page.screenshot({ path: path.join(screenshotDirectory, "web-settings-light.png"), fullPage: true });
  await theme.selectOption("dark");
  await page.screenshot({ path: path.join(screenshotDirectory, "web-settings-dark.png"), fullPage: true });
  const modelNotice = page.locator(".product-settings-content").getByText("Open the desktop app to run a model.", { exact: false });
  await page.getByRole("button", { name: "AI and models" }).click();
  await expect(modelNotice).toBeVisible();
  await page.screenshot({ path: path.join(screenshotDirectory, "web-model-settings-platform.png"), fullPage: true });
  await page.getByRole("button", { name: "Model providers" }).click();
  await expect(modelNotice).toBeVisible();
  await page.getByRole("button", { name: "About and help" }).click();
  await page.screenshot({ path: path.join(screenshotDirectory, "web-about.png"), fullPage: true });
  await page.getByRole("button", { name: "Text cleanup" }).click();
  await page.getByRole("textbox", { name: "Source" }).fill("# Local text");
  await page.getByRole("button", { name: "Clean text" }).click();
  await expect(page.getByTestId("result-preview")).toContainText("Local text");
  await page.screenshot({ path: path.join(screenshotDirectory, "web-cleaner-dark.png"), fullPage: true });
  await page.setViewportSize({ width: 390, height: 844 });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
  await page.screenshot({ path: path.join(screenshotDirectory, "web-cleaner-mobile.png"), fullPage: true });
});

test("supports all interface locales and Arabic right-to-left layout", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("./", { waitUntil: "domcontentloaded" });
  await page.getByRole("button", { name: "Settings & About" }).click();
  const language = page.locator(".product-settings-content select").nth(1);
  for (const locale of ["en_US", "zh_CN", "zh_TW", "ja_JP", "ko_KR", "es_ES", "fr_FR", "de_DE", "pt_BR", "ru_RU", "hi_IN", "ar"]) {
    await language.selectOption(locale);
    await expect(page.locator("html")).toHaveAttribute("lang", locale.replace("_", "-"));
    if (locale === "ar") {
      await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
      await page.screenshot({ path: path.join(screenshotDirectory, "web-arabic-rtl.png"), fullPage: true });
    }
  }
});

test("shows voluntary sponsor support and accurate offline update feedback", async ({ page }) => {
  await page.route("https://api.github.com/**", (route) => route.abort());
  await page.goto("./", { waitUntil: "domcontentloaded" });
  await page.getByRole("button", { name: "Support the project" }).click();
  const supportDialog = page.getByRole("dialog");
  await expect(supportDialog).toContainText("Alipay");
  await expect(supportDialog).toContainText("WeChat Pay");
  await expect(supportDialog).toContainText("entirely voluntary");
  await page.screenshot({ path: path.join(screenshotDirectory, "web-sponsor.png"), fullPage: true });
  await page.keyboard.press("Escape");

  await page.getByRole("button", { name: "Notifications and updates" }).click();
  const updateDialog = page.getByRole("dialog");
  await page.getByRole("button", { name: "Check now" }).click();
  await expect(updateDialog.getByRole("status")).toContainText("Can’t reach GitHub");
  await page.screenshot({ path: path.join(screenshotDirectory, "web-update-offline.png"), fullPage: true });
});

test("edits AI Writing drafts on the Web and uses Prompt Studio without inference", async ({ page }) => {
  await mkdir(screenshotDirectory, { recursive: true });
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("./", { waitUntil: "domcontentloaded" });
  await page.getByRole("navigation", { name: "Workspace" }).getByRole("button", { name: "AI Writing" }).click();
  const writing = page.locator(".writing-page");
  await expect(writing.getByRole("heading", { name: "AI Writing" })).toBeVisible();
  await expect(writing.locator(".writing-model-state")).toContainText("This browser workspace supports local editing and export");
  await expect(writing.locator(".product-status")).toBeEmpty();
  const sourceEditor = writing.getByRole("textbox", { name: "Source", exact: true });
  await sourceEditor.fill("This draft stays in the browser.");
  await expect(writing.getByRole("button", { name: "Generate", exact: true })).toHaveCount(0);
  await expect(writing.getByRole("button", { name: "Copy instructions", exact: true })).toBeEnabled();
  await expect(writing.getByRole("button", { name: "Revise from source" })).toBeEnabled();
  const separator = writing.getByRole("separator", { name: /Resize source and result panes/ });
  await expect(separator).toHaveAttribute("aria-valuenow", "50");
  await separator.focus();
  await page.keyboard.press("ArrowRight");
  await expect(separator).toHaveAttribute("aria-valuenow", "53");
  await page.keyboard.press("Home");
  await expect(separator).toHaveAttribute("aria-valuenow", "30");
  await page.keyboard.press("ArrowLeft");
  await expect(separator).toHaveAttribute("aria-valuenow", "30");
  await page.keyboard.press("End");
  await expect(separator).toHaveAttribute("aria-valuenow", "70");
  await page.keyboard.press("ArrowRight");
  await expect(separator).toHaveAttribute("aria-valuenow", "70");
  await page.keyboard.press("Escape");
  await expect(separator).toHaveAttribute("aria-valuenow", "50");
  const splitBounds = await writing.locator(".product-split").boundingBox();
  const separatorBounds = await separator.boundingBox();
  expect(splitBounds).not.toBeNull();
  expect(separatorBounds).not.toBeNull();
  await page.mouse.move(separatorBounds!.x + separatorBounds!.width / 2, separatorBounds!.y + separatorBounds!.height / 2);
  await page.mouse.down();
  await page.mouse.move(splitBounds!.x + splitBounds!.width * 0.62, splitBounds!.y + splitBounds!.height / 2, { steps: 6 });
  await page.mouse.up();
  await expect(separator).toHaveAttribute("aria-valuenow", "62");
  await expect(sourceEditor).toHaveValue("This draft stays in the browser.");
  await expect.poll(() => page.evaluate(() => localStorage.getItem("cleantext-writing-split"))).toBe("62");
  await page.setViewportSize({ width: 760, height: 900 });
  await expect(separator).toBeHidden();
  await expect(sourceEditor).toHaveValue("This draft stays in the browser.");
  await page.setViewportSize({ width: 390, height: 844 });
  await expect.poll(() => page.locator(".app-frame").evaluate((element) =>
    Number.parseFloat(getComputedStyle(element).gridTemplateColumns),
  )).toBe(52);
  await expect.poll(() => writing.locator(".product-pane").first().evaluate((element) =>
    element.getBoundingClientRect().y,
  )).toBeLessThan(390);
  const mobileSource = await writing.locator(".product-pane").first().boundingBox();
  expect(mobileSource).not.toBeNull();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  const mobileFocus = writing.getByRole("button", { name: "Focus mode" });
  await expect(mobileFocus).toBeInViewport();
  await mobileFocus.click();
  await expect(writing.locator(".product-split")).toHaveClass(/product-focus/);
  await expect(writing.locator(".writing-result")).toBeHidden();
  await writing.getByRole("button", { name: "Result", exact: true }).click();
  await expect(writing.locator(".writing-result")).toBeVisible();
  await expect(sourceEditor).toBeHidden();
  await mobileFocus.click();
  await writing.getByRole("button", { name: "Advanced" }).click();
  await expect(writing.locator(".product-protections")).toBeVisible();
  await writing.getByRole("button", { name: "Advanced" }).click();
  await expect(sourceEditor).toHaveValue("This draft stays in the browser.");
  await page.setViewportSize({ width: 1440, height: 900 });
  const desktopRailWidth = await page.locator(".app-frame").evaluate(() =>
    Number.parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--rail")),
  );
  await expect.poll(() => page.locator(".app-frame").evaluate((element) =>
    Number.parseFloat(getComputedStyle(element).gridTemplateColumns),
  )).toBe(desktopRailWidth);
  await expect(separator).toHaveAttribute("aria-valuenow", "62");
  await page.getByRole("button", { name: "Light", exact: true }).click();
  await page.screenshot({ path: path.join(screenshotDirectory, "web-ai-writing.png"), fullPage: true });
  await page.getByRole("button", { name: "Dark", exact: true }).click();
  await page.screenshot({ path: path.join(screenshotDirectory, "web-ai-writing-dark.png"), fullPage: true });

  await page.getByRole("button", { name: "Prompt Studio" }).click();
  const studio = page.locator(".studio-page");
  await expect(studio.getByRole("heading", { name: "Prompt Studio" })).toBeVisible();
  await studio.getByRole("textbox", { name: "What should the agent do?" }).fill("Document reusable change controls.");
  await studio.getByRole("button", { name: "Use template" }).click();
  await studio.getByRole("textbox", { name: "Name", exact: true }).fill("Product validation prompt");
  await studio.getByRole("button", { name: "Save version", exact: true }).first().click();
  await expect(studio.getByText("Manual snapshot", { exact: false })).toBeVisible();
  await page.setViewportSize({ width: 1280, height: 720 });
  await expect(studio.locator(".prompt-section-options")).toHaveCount(0);
  await studio.getByRole("button", { name: /Section options/ }).first().click();
  const sectionLabels = await studio.locator(".prompt-section-options label").evaluateAll((items) => items.map((item) => ({
    whiteSpace: getComputedStyle(item).whiteSpace,
    hasOverflow: item.scrollWidth > item.clientWidth,
  })));
  expect(sectionLabels.length).toBeGreaterThan(0);
  expect(sectionLabels.every((item) => item.whiteSpace === "nowrap" && !item.hasOverflow)).toBe(true);
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.screenshot({ path: path.join(screenshotDirectory, "web-prompt-studio.png"), fullPage: true });
  await page.reload({ waitUntil: "domcontentloaded" });
  await page.getByRole("button", { name: "Prompt Studio" }).click();
  await studio.getByRole("button", { name: "Asset library" }).click();
  const library = studio.getByRole("complementary", { name: "Asset library" });
  const savedPrompt = library.getByRole("button", { name: /^Product validation prompt/ });
  await savedPrompt.waitFor({ state: "visible", timeout: 15_000 });
  await expect(savedPrompt).toBeVisible();
  await expect(studio.getByRole("textbox", { name: "Name", exact: true })).toHaveValue("Product validation prompt");
});

test("cleans the localized sample and renders lists, tables, code and math", async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("./");
  await page.getByLabel("Example language").selectOption("zh_CN");
  await page.getByRole("button", { name: "Load example" }).click();
  await expect(page.getByTestId("source-editor")).toContainText("水质观测笔记");
  await page.getByRole("button", { name: "Clean text" }).click();
  const result = page.getByTestId("result-preview");
  await expect(result.locator("table")).toBeVisible();
  await expect(result.locator("math")).toHaveCount(3);
  await expect(result.locator("pre code")).toContainText("observations");
  await expect(result.locator("blockquote")).toBeVisible();
  await expect(result.locator("ol li")).toHaveCount(2);
  await expect(result).not.toContainText("📋");
  await page.screenshot({ path: path.join(screenshotDirectory, "web-math-sample.png"), fullPage: true });
  await page.getByRole("button", { name: "Source text" }).click();
  await expect(result.locator("pre")).toContainText("| 样品 |");
});

test("shows a clearly marked simulated release update", async ({ page }) => {
  await page.route("https://api.github.com/repos/SiriZhao/CleanText-Studio/releases/latest", (route) =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      headers: { etag: '"candidate-fixture"' },
      body: JSON.stringify({
        tag_name: nextTag,
        html_url: `https://github.com/SiriZhao/CleanText-Studio/releases/tag/${nextTag}`,
        published_at: "2026-12-01T12:00:00Z",
        body: "Fix document export and improve the responsive editor layout.",
        prerelease: false,
        draft: false,
        assets: [
          {
            name: `CleanText-Studio-${nextTag}-Windows-x64-Setup.exe`,
            browser_download_url: `${downloads}/CleanText-Studio-${nextTag}-Windows-x64-Setup.exe`,
          },
          {
            name: "SHA256SUMS.txt",
            browser_download_url: `${downloads}/SHA256SUMS.txt`,
          },
        ],
      }),
    }),
  );
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("./", { waitUntil: "domcontentloaded" });
  await page.getByRole("button", { name: "Notifications and updates" }).click();
  const dialog = page.getByRole("dialog");
  await page.getByRole("button", { name: "Check now" }).click();
  await expect(dialog).toContainText(nextTag);
  await expect(dialog).toContainText("No matching installer was found.");
  await page.evaluate(() => {
    const marker = document.createElement("div");
    marker.textContent = "TEST SCENARIO · Simulated GitHub release";
    marker.setAttribute("aria-label", "Test scenario using simulated release metadata");
    Object.assign(marker.style, {
      position: "fixed",
      insetBlockStart: "8px",
      insetInlineStart: "50%",
      transform: "translateX(-50%)",
      zIndex: "99999",
      padding: "5px 10px",
      borderRadius: "6px",
      background: "#a13b25",
      color: "white",
      font: "600 12px system-ui",
    });
    document.body.append(marker);
  });
  await page.screenshot({ path: path.join(screenshotDirectory, "web-update-test-scenario-available.png"), fullPage: true });
});

test("queues files, preserves edits when switching documents, and exposes keyboard resizing", async ({ page }) => {
  await page.setViewportSize({ width: 1100, height: 820 });
  await page.goto("./", { waitUntil: "domcontentloaded" });
  await page.getByRole("button", { name: "File conversion" }).click();
  const queued = page.getByRole("region", { name: "File queue" });
  await page.locator('input[type="file"]').setInputFiles([
    { name: "one.md", mimeType: "text/markdown", buffer: Buffer.from("# First file") },
    { name: "two.txt", mimeType: "text/plain", buffer: Buffer.from("Second file") },
  ]);
  const source = page.getByTestId("source-editor");
  await expect(source).toContainText("# First file");
  await source.fill("# Revised first file");
  await queued.getByRole("button", { name: /two\.txt/, exact: false }).first().click();
  await expect(source).toContainText("Second file");
  await queued.getByRole("button", { name: /one\.md/, exact: false }).first().click();
  await expect(source).toContainText("# Revised first file");
  await page.getByRole("button", { name: "Convert document" }).click();
  await expect(page.getByTestId("result-preview")).toContainText("Revised first file");
  await expect(queued).toContainText("Converted locally.");
  const separator = page.getByRole("separator", { name: "Resize source and result panes" });
  await separator.focus();
  await page.keyboard.press("ArrowRight");
  await expect(separator).toHaveAttribute("aria-valuenow", "53");
  await page.reload({ waitUntil: "domcontentloaded" });
  await expect(page.getByRole("separator", { name: "Resize source and result panes" })).toHaveAttribute("aria-valuenow", "53");
  await page.setViewportSize({ width: 900, height: 1000 });
  await page.getByRole("button", { name: "File conversion" }).click();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(900);
  await page.screenshot({ path: path.join(screenshotDirectory, "web-conversion-tablet.png"), fullPage: true });
});

test("keeps AI Writing resizable and its draft intact at 125% and 150% browser scale", async ({ browser }) => {
  for (const scale of [1.25, 1.5]) {
    const context = await browser.newContext({
      viewport: { width: 1280, height: 800 },
      deviceScaleFactor: scale,
      locale: "en-US",
    });
    try {
      const page = await context.newPage();
      await page.goto("./", { waitUntil: "domcontentloaded" });
      const navigation = page.getByRole("navigation", { name: "Workspace" });
      await navigation.getByRole("button", { name: "AI Writing" }).click();

      const writing = page.locator(".writing-page");
      const source = writing.getByRole("textbox", { name: "Source", exact: true });
      const separator = writing.getByRole("separator", { name: /Resize source and result panes/ });
      await source.fill(`Display-scale draft ${scale}`);
      const split = await writing.locator(".product-split").boundingBox();
      const handle = await separator.boundingBox();
      expect(split).not.toBeNull();
      expect(handle).not.toBeNull();

      await page.mouse.move(handle!.x + handle!.width / 2, handle!.y + handle!.height / 2);
      await page.mouse.down();
      await page.mouse.move(split!.x + split!.width * 0.64, split!.y + split!.height / 2, { steps: 6 });
      await page.mouse.up();
      await expect(separator).toHaveAttribute("aria-valuenow", "64");
      await expect(source).toHaveValue(`Display-scale draft ${scale}`);
      await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);

      await navigation.getByRole("button", { name: "Text cleanup" }).click();
      await navigation.getByRole("button", { name: "AI Writing" }).click();
      await expect(writing.getByRole("textbox", { name: "Source", exact: true })).toHaveValue(`Display-scale draft ${scale}`);
      await expect(writing.getByRole("separator", { name: /Resize source and result panes/ })).toHaveAttribute("aria-valuenow", "64");
    } finally {
      await context.close();
    }
  }
});

test("offers a Web build refresh without discarding unsaved text", async ({ page }) => {
  await page.route("**/version.json", (route) => route.fulfill({
    status: 200,
    contentType: "application/json",
    body: JSON.stringify({ version: nextVersion, buildId: "new-test-build" }),
  }));
  await page.setViewportSize({ width: 1280, height: 800 });
  await page.goto("./", { waitUntil: "domcontentloaded" });
  const notice = page.locator(".web-build-notification");
  await expect(notice).toContainText("A newer web build is ready.");
  await page.getByTestId("source-editor").fill("Unsaved text stays in the editor until I export it.");
  await expect(notice).toContainText("Export or copy your current text before refreshing.");
  await expect(notice.getByRole("button", { name: "Refresh", exact: true })).toHaveCount(0);
  await page.screenshot({ path: path.join(screenshotDirectory, "web-version-update-unsaved-text.png"), fullPage: true });

  await page.getByTestId("source-editor").fill("");
  const refresh = notice.getByRole("button", { name: "Refresh", exact: true });
  await expect(refresh).toBeEnabled({ timeout: 20_000 });
  const navigation = page.waitForNavigation({ waitUntil: "domcontentloaded" });
  await refresh.click();
  await navigation;
  await expect(page.getByTestId("source-editor")).toBeVisible({ timeout: 20_000 });
});
