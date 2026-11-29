const assert = require("node:assert/strict");
const fs = require("node:fs/promises");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const { chromium } = require("@playwright/test");

const [url, output, prototype] = process.argv.slice(2);
if (!url || !output) throw new Error("Usage: node capture-workspace.cjs <built-app-url> <output-dir> [prototype-index]");

(async () => {
  await fs.mkdir(output, { recursive: true });
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
    const screenshot = (name) => page.screenshot({ path: path.join(output, `${name}.png`) });
    if (prototype) {
      await page.goto(pathToFileURL(path.resolve(prototype)).href);
      await page.locator("#appearance").selectOption("dark");
      await screenshot("reference-dark");
      await page.locator("#appearance").selectOption("light");
      await screenshot("reference-light");
      await page.locator("#sidebar-toggle").click();
      await screenshot("reference-collapsed");
      await page.locator("#inspector-toggle").click();
      await screenshot("reference-rules-closed");
      await page.locator("#about-open").click();
      await screenshot("reference-about");
      await page.keyboard.press("Escape");
      await page.setViewportSize({ width: 720, height: 680 });
      await page.reload();
      await screenshot("reference-narrow");
      await page.setViewportSize({ width: 1440, height: 900 });
    }
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto(url);
    await page.locator("#themePreference").selectOption("light");
    await page.getByRole("button", { name: "Load example" }).click();
    await page.getByRole("button", { name: "File conversion" }).click();
    await page.locator("#runButton").click();
    await page.locator("#preview table").waitFor();
    await screenshot("web-light");
    await page.locator("#themePreference").selectOption("dark");
    await screenshot("web-dark");
    await page.locator("#sidebarToggle").click();
    await screenshot("web-collapsed");
    await page.locator("#aboutOpen").click();
    await screenshot("web-about");
    await page.keyboard.press("Escape");
    await page.getByRole("button", { name: "File conversion" }).click();
    await page.locator("#targetFormat").selectOption("docx");
    await page.locator("#runButton").click();
    await page.getByText("DOCX ready.", { exact: false }).waitFor();
    await screenshot("web-conversion");
    for (const [width, height] of [[1280, 720], [768, 1024], [390, 844]]) {
      await page.setViewportSize({ width, height });
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
    }
    await page.getByRole("button", { name: "Text cleanup" }).click();
    await page.locator('.pane-tab[data-pane="source"]').click();
    await screenshot("web-mobile");
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
})().catch((error) => { console.error(error); process.exitCode = 1; });
