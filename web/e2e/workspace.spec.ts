import { expect, test } from "@playwright/test";
import { generateDocx } from "../src/docx-export";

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
  await expect(page.locator("#warningStats")).not.toHaveText("0");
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
  await page.locator("#themePreference").selectOption("dark");
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await page.reload();
  await expect(page.locator("#themePreference")).toHaveValue("dark");
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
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
  await page.locator("#themePreference").selectOption("system");
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await page.emulateMedia({ colorScheme: "dark" });
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await page.getByRole("button", { name: "Load example" }).click();
  await expect(page.locator("#sourceText")).toHaveValue(/A clearer way to work/);
  await page.getByRole("button", { name: "File conversion" }).click();
  await expect(page.getByRole("heading", { name: "File conversion" })).toBeVisible();
  await page.getByRole("button", { name: "Convert document" }).click();
  await expect(page.locator("#preview table")).toBeVisible();
  await page.locator("#language").selectOption("zh");
  await expect(page.getByRole("button", { name: "关于与帮助" })).toBeVisible();
  await expect(page.locator("#preview table")).toBeVisible();
});
