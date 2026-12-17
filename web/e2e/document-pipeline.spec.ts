import { expect, test, type Page } from "@playwright/test";
import { strFromU8, unzipSync } from "fflate";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";

const input = path.resolve("../evaluation/showcase/field-notes.md");

async function downloadResult(page: Page, label: "Markdown" | "DOCX"): Promise<Buffer> {
  await page.getByRole("button", { name: "Export TXT" }).click();
  const download = page.waitForEvent("download");
  await page.getByRole("button", { name: label, exact: true }).click();
  return readFile(await (await download).path());
}

test("recovers a multilingual table, exports editable Word math and reopens the downloaded document", async ({ page }, info) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.setViewportSize({ width: 1536, height: 960 });
  await page.goto("./");
  await page.locator('input[type="file"]').setInputFiles(input);
  await expect(page.getByTestId("source-editor")).toContainText("Field notes");
  await page.getByRole("button", { name: "Rules" }).click();
  await page.locator(".rule-toggle").filter({ hasText: "Remove Markdown markers" }).click();
  await page.getByRole("button", { name: "Clean text" }).click();
  const preview = page.getByTestId("result-preview");
  await expect(preview.locator("tr")).toHaveCount(3);
  await expect(preview.locator("td math")).toHaveCount(2);
  await expect(preview.locator("math")).toHaveCount(3);
  await expect(preview.locator("td code")).toHaveText("a|b");
  await expect(preview.locator("pre")).toContainText("$not_math$");
  await expect(preview).not.toContainText("🚀");
  const capture = process.env.CLEANTEXT_SHOWCASE_DIR;
  if (capture && info.project.name === "chromium") {
    await mkdir(capture, { recursive: true });
    await page.screenshot({ path: path.join(capture, "web-field-notes.png"), animations: "disabled", fullPage: true });
  }

  const markdown = await downloadResult(page, "Markdown");
  expect(markdown.toString("utf8")).toContain("| --- | --- | --- |");
  const word = await downloadResult(page, "DOCX");
  const parts = unzipSync(new Uint8Array(word));
  const xml = strFromU8(parts["word/document.xml"]);
  expect(xml.match(/<w:tbl>/g)).toHaveLength(1);
  expect(xml.match(/<w:tc>/g)).toHaveLength(9);
  expect(xml.match(/<m:oMath>/g)).toHaveLength(3);
  expect(xml).toMatch(/<m:f>.*?<m:rad>.*?<m:sSub>/);
  expect(xml).toContain("<m:nary>");
  expect(xml).toContain("a|b");
  expect(strFromU8(parts["word/_rels/document.xml.rels"])).toContain("https://example.org/run?trial=7");
  await page.locator('input[type="file"]').setInputFiles({
    name: "web-field-notes.docx",
    mimeType: "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    buffer: word,
  });
  await expect(page.getByTestId("source-editor")).toContainText("\\sqrt{x_{i}}");
  await page.getByRole("button", { name: "Clean text" }).click();
  await expect(preview.locator("td math")).toHaveCount(2);
  await expect(preview.locator("math")).toHaveCount(3);
  await expect(preview.locator("td code")).toHaveText("a|b");
  expect(errors).toEqual([]);
  if (capture && info.project.name === "chromium") {
    await writeFile(path.join(capture, "web-field-notes.md"), markdown);
    await writeFile(path.join(capture, "web-field-notes.docx"), word);
  }
});

test("shows an actionable location for a fallback and invalidates stale output on format changes", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 840 });
  await page.goto("./");
  await page.getByRole("button", { name: "File conversion" }).click();
  await page.getByTestId("source-editor").fill("| A | B |\n|---|---|\n| one | $\\unrecognized{x}$ |");
  await page.getByLabel("Target format").selectOption("docx");
  await page.getByRole("button", { name: "Convert document" }).click();
  const warnings = page.locator("details.warning-count");
  await warnings.locator("summary").click();
  await expect(warnings.locator("li")).toContainText("R2C2");
  await expect(page.getByTestId("result-preview")).toContainText("$\\unrecognized{x}$");
  await page.getByLabel("Target format").selectOption("txt");
  await expect(page.getByTestId("result-preview")).toHaveCount(0);
  await expect(warnings).toHaveCount(0);
});

test("replaces the loaded sample via the shared editor and processes the showcase text", async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("./");
  await page.getByRole("button", { name: "Load example" }).click();
  const source = page.getByTestId("source-editor");
  await expect(source).toContainText("Water quality field notes");
  await source.fill(await readFile(input, "utf8"));
  await page.getByRole("button", { name: "Clean text" }).click();
  const preview = page.getByTestId("result-preview");
  await expect(preview.locator("tr")).toHaveCount(3);
  await expect(preview.locator("td math")).toHaveCount(2);
  await expect(preview.locator("math")).toHaveCount(3);
  await expect(preview.locator("td code")).toHaveText("a|b");
  await expect(preview).toContainText("0.025 mg");
  await expect(preview).not.toContainText("🚀");
});
