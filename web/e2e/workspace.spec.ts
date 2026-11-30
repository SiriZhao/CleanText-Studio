import { readFile } from "node:fs/promises";
import { expect, test } from "@playwright/test";
import { marked } from "marked";
import { generateDocx } from "../src/docx-export";
import { handleConversion } from "../src/conversion";

test("converts local instructions to Markdown and downloads DOCX", async ({ page }) => {
  const requests: string[] = [];
  page.on("request", (request) => requests.push(request.url()));
  await page.goto("./");
  await page.getByRole("button", { name: "File conversion" }).click();
  await page.locator("#sourceText").fill(
    "1. Deployment steps\nUse C:\\Users\\Siri\\project\n中文内容与公式 $x^2 + y^2 = z^2$\n```powershell\nGet-ChildItem C:\\Users\\Siri\\project\n```",
  );
  await page.locator("#preset").selectOption("agent-ready");
  await page.getByRole("button", { name: "Convert document" }).click();
  await expect(page.locator("#resultText")).toHaveValue(/# Deployment steps/);
  await expect(page.locator("#resultText")).toHaveValue(/C:\\Users\\Siri\\project/);
  await expect(page.locator("#resultText")).toHaveValue(/中文内容与公式 \$x\^2 \+ y\^2 = z\^2\$/);

  await page.locator("#targetFormat").selectOption("docx");
  await page.getByRole("button", { name: "Convert document" }).click();
  await expect(page.locator("#diagnosticText")).toContainText("DOCX ready");
  const download = page.waitForEvent("download");
  await page.getByRole("button", { name: "Download" }).click();
  expect((await download).suggestedFilename()).toMatch(/\.docx$/);
  expect(requests.every((url) => new URL(url).hostname === "127.0.0.1")).toBe(true);
});

test("imports generated DOCX and renders untrusted Markdown without executing it", async ({ page }) => {
  const externalRequests: string[] = [];
  page.on("request", (request) => {
    if (new URL(request.url()).hostname !== "127.0.0.1") externalRequests.push(request.url());
  });
  const sample = await generateDocx("# Imported title\n\nA local paragraph.");
  const buffer = Buffer.from(await sample.blob.arrayBuffer());
  await page.goto("./");
  await page.getByRole("button", { name: "File conversion" }).click();
  await page.locator("#fileInput").setInputFiles({
    name: "sample.docx",
    mimeType: "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    buffer,
  });
  await expect(page.locator("#diagnosticText")).toContainText("Browser DOCX import");
  await expect(page.locator("#sourceText")).toHaveValue("# Imported title\n\nA local paragraph.\n");
  await expect(page.locator("#warningStats")).toHaveText(/^Warnings: [1-9]/);
  await page.locator("#sourceText").fill("![tracking pixel](https://example.invalid/pixel.png)");
  await page.getByRole("button", { name: "Convert document" }).click();
  await expect(page.locator("#preview img")).toHaveCount(1);
  await expect(page.locator("#preview img")).toHaveAttribute("alt", "tracking pixel");
  await expect(page.locator("#preview img")).not.toHaveAttribute("src", /.+/);

  const sourcePaneTab = page.locator('.pane-tab[data-pane="source"]');
  if (await sourcePaneTab.isVisible()) await sourcePaneTab.click();
  await page.locator("#sourceText").fill('<img src="https://example.invalid/pixel.png" onerror="document.body.dataset.injected=true">');
  await page.getByRole("button", { name: "Convert document" }).click();
  await expect(page.locator("#preview img")).toHaveCount(1);
  await expect(page.locator("#preview img")).not.toHaveAttribute("src", /.+/);
  await expect(page.locator("#preview img")).not.toHaveAttribute("onerror", /.+/);
  await expect(page.locator("body")).not.toHaveAttribute("data-injected", "true");
  expect(externalRequests).toEqual([]);
});

test("switches theme and keeps the workspace usable on a narrow viewport", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("./");
  await page.locator('[data-mode="settings"]').click();
  await page.locator("#themeTab").click();
  await page.locator("#themePreference").selectOption("dark");
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await page.locator('[data-mode="settings"]').click();
  await page.locator("#themeTab").click();
  await expect(page.locator("#themePreference")).toHaveValue("dark");
  await page.locator('[data-mode="clean"]').click();
  await page.locator("#sourceText").fill("# Local preview");
  await page.getByRole("button", { name: "Clean text" }).click();
  await expect(page.locator("#resultText")).toHaveValue("Local preview");
  const horizontalOverflow = await page.evaluate(
    () => document.documentElement.scrollWidth > document.documentElement.clientWidth,
  );
  expect(horizontalOverflow).toBe(false);
});

test("persists the desktop sidebar and restores focus after About", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 720 });
  await page.goto("./");
  const sidebar = page.locator("#sidebarToggle");
  await sidebar.click();
  await expect(sidebar).toHaveAttribute("aria-expanded", "false");
  await page.reload();
  await expect(sidebar).toHaveAttribute("aria-expanded", "false");
  const about = page.getByRole("button", { name: "About & help" });
  await about.click();
  await expect(page.getByRole("dialog")).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(about).toBeFocused();
});


test("loads a real sample and follows system appearance changes", async ({ page }) => {
  await page.emulateMedia({ colorScheme: "light" });
  await page.goto("./");
  await page.locator('[data-mode="settings"]').click();
  await page.locator("#themeTab").click();
  await expect(page.locator("#themePreference")).toHaveValue("system");
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await page.emulateMedia({ colorScheme: "dark" });
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await page.locator('[data-mode="clean"]').click();
  await page.getByRole("button", { name: "Load example" }).click();
  await expect(page.locator("#sourceText")).toHaveValue(/A clearer way to work/);
  await page.getByRole("button", { name: "File conversion" }).click();
  await expect(page.getByRole("heading", { name: "File conversion" })).toBeVisible();
  await page.getByRole("button", { name: "Convert document" }).click();
  await expect(page.locator("#preview table")).toBeVisible();
  await page.locator('[data-mode="settings"]').click();
  await page.locator("#languageTab").click();
  await page.locator("#language").selectOption("zh_CN");
  await expect(page.getByRole("button", { name: "关于与帮助" })).toBeVisible();
  await page.locator('[data-mode="convert"]').click();
  await expect(page.locator("#preview table")).toBeVisible();
});

test("starts with system locale and theme, switches every language, and mirrors Arabic", async ({ browser, baseURL }) => {
  const context = await browser.newContext({ locale: "zh-Hant-HK", colorScheme: "dark", viewport: { width: 390, height: 844 } });
  try {
    const page = await context.newPage();
    const errors: string[] = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto(baseURL!);
    await expect(page.locator("html")).toHaveAttribute("lang", "zh-TW");
    await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
    await expect(page.locator(".topbar")).toHaveCount(0);
    await page.locator("#sourceText").fill("# Keep this text");
    await page.locator('[data-mode="settings"]').click();
    await expect(page.locator("#language")).toHaveValue("system");
    const locales = ["zh_CN", "zh_TW", "en_US", "ja_JP", "ko_KR", "es_ES", "fr_FR", "de_DE", "pt_BR", "ru_RU", "ar", "hi_IN"];
    expect(await page.locator("#language option").evaluateAll((items) => items.map((item) => (item as HTMLOptionElement).value)))
      .toEqual(["system", ...locales]);
    for (const locale of locales) {
      await page.locator("#language").selectOption(locale);
      await expect(page.locator("html")).toHaveAttribute("lang", locale.replace("_", "-"));
      await page.locator('[data-mode="convert"]').click();
      expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390);
      await page.locator('[data-mode="settings"]').click();
    }
    await page.locator("#language").selectOption("ar");
    await page.reload();
    await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
    await expect(page.locator("#sourceText")).toBeVisible();
    await page.locator("#aboutOpen").click();
    await expect(page.locator("#aboutDialog")).toContainText(".doc");
    await expect(page.locator('[data-i18n="downloadDesktop"]')).toHaveAttribute("href", /\/releases\/latest$/);
    expect(errors).toEqual([]);
  } finally {
    await context.close();
  }
});

test("downloads three real cleanup file formats and invalidates stale results", async ({ page }) => {
  await page.goto("./");
  await expect(page.locator("#downloadButton")).toBeDisabled();
  await page.locator("#fileInput").setInputFiles({
    name: "项目-日本語.md", mimeType: "text/markdown",
    buffer: Buffer.from("# 发布计划\n\n- Español\n- العربية\n\n| 项目 | 状态 |\n| --- | --- |\n| 计划 | 已完成 |\n\n$x^2 + y^2$\n\n---\n\n```text\nliteral ---\n```\n"),
  });
  await expect(page.locator("#sourceText")).toHaveValue(/发布计划/);
  await page.locator("#runButton").click();
  await expect(page.locator("#preview table")).toBeVisible();
  for (const format of ["txt", "md", "docx"]) {
    await page.locator("#downloadButton").click();
    const [download] = await Promise.all([
      page.waitForEvent("download"),
      page.locator(`[data-export="${format}"]`).click(),
    ]);
    expect(download.suggestedFilename()).toBe(`项目-日本語-cleaned.${format}`);
    const file = await readFile((await download.path())!);
    if (format === "txt") {
      const text = new TextDecoder("utf-8", { fatal: true }).decode(file);
      expect(text).toContain("发布计划");
      expect(text).toContain("计划\t已完成");
      expect(text).not.toContain("# 发布计划");
    } else if (format === "md") {
      const text = new TextDecoder("utf-8", { fatal: true }).decode(file);
      expect(marked.lexer(text).map((part) => part.type)).toEqual(expect.arrayContaining(["heading", "list", "table", "code"]));
      expect(marked.lexer(text).map((part) => part.type)).not.toContain("hr");
      expect(text).toContain("$x^2 + y^2$");
    } else {
      const imported = await handleConversion({
        id: 1, action: "import", sourceFormat: "docx", targetFormat: "md", mode: "faithful",
        bytes: Uint8Array.from(file).buffer,
      });
      expect(imported.ok).toBe(true);
      expect(imported.html).toMatch(/<h1[^>]*>发布计划<\/h1>/);
      expect(imported.html).toContain("<ul>");
      expect(imported.html).toContain("<table>");
      expect(imported.html).toContain("$x^2 + y^2$");
    }
  }
  await page.locator('[data-mode="settings"]').click();
  await page.locator('[data-mode="clean"]').click();
  await expect(page.locator("#preview table")).toBeVisible();
  const tab = page.locator('.pane-tab[data-pane="source"]');
  if (await tab.isVisible()) await tab.click();
  await page.locator("#sourceText").fill("New source");
  await expect(page.locator("#downloadButton")).toBeDisabled();
});
