import { expect, test } from "@playwright/test";
import { mkdir, readFile } from "node:fs/promises";
import path from "node:path";
import { unzipSync, strFromU8 } from "fflate";
import { emptyStore, newAsset, newWorkflowNode, recordRevision, storeText } from "../src/product/studio-domain";

test("keeps the Prompt Studio quick-start fields readable from desktop to phone widths", async ({ page }) => {
  await page.goto("./", { waitUntil: "domcontentloaded" });
  await page.getByRole("button", { name: "Prompt Studio", exact: true }).click();
  const studio = page.locator(".studio-page");
  const quickStart = studio.locator(".prompt-quick-start");
  const objective = quickStart.getByRole("textbox", { name: "What should the agent do?" });
  const templates = quickStart.getByRole("combobox", { name: "Scenario templates" });
  const frame = page.locator(".app-frame");

  for (const viewport of [
    { width: 1280, height: 720 },
    { width: 1453, height: 865 },
    { width: 1920, height: 1080 },
    { width: 390, height: 844 },
  ]) {
    await page.setViewportSize(viewport);
    await expect(objective).toBeVisible();
    if (viewport.width <= 760) {
      await expect.poll(() => frame.evaluate((element) =>
        Number.parseFloat(getComputedStyle(element).gridTemplateColumns.split(" ")[0]),
      )).toBeLessThan(60);
    }
    const objectiveBounds = await objective.boundingBox();
    const templateBounds = await templates.boundingBox();
    expect(objectiveBounds?.width, `objective field width at ${viewport.width}×${viewport.height}`).toBeGreaterThanOrEqual(
      viewport.width <= 700 ? 180 : 240,
    );
    expect(templateBounds?.width).toBeGreaterThanOrEqual(160);
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
    if (viewport.width === 1453) {
      const screenshots = path.resolve(process.env.CLEANTEXT_SCREENSHOT_DIR ?? "test-results/screenshots", test.info().project.name);
      await mkdir(screenshots, { recursive: true });
      await page.screenshot({ path: path.join(screenshots, "prompt-studio-1453x865-quick-start.png"), fullPage: true });
    }
  }

  await objective.fill("Review the release checklist and preserve every verification step.");
  await quickStart.getByRole("button", { name: "Use template", exact: true }).click();
  await expect(studio.locator(".prompt-asset-title")).toBeVisible();
});

test("copies the rendered Prompt Studio prompt to the clipboard", async ({ context, page, browserName }) => {
  test.skip(browserName !== "chromium", "Clipboard permissions are exercised in Chromium.");
  await page.goto("./", { waitUntil: "domcontentloaded" });
  await context.grantPermissions(["clipboard-read", "clipboard-write"]);
  await page.getByRole("button", { name: "Prompt Studio", exact: true }).click();

  const studio = page.locator(".studio-page");
  const quickStart = studio.locator(".prompt-quick-start");
  const objective = "Preserve the test evidence and explain the smallest safe fix.";
  await quickStart.locator("textarea").fill(objective);
  await quickStart.getByRole("button", { name: "Use template", exact: true }).click();
  await studio.getByRole("button", { name: "Preview", exact: true }).click();
  await studio.getByRole("button", { name: "Plain text", exact: true }).click();

  const preview = studio.locator("pre.product-preview").first();
  await expect(preview).toContainText(objective);
  const expectedText = (await preview.textContent()) ?? "";
  await studio.locator(".prompt-task-actions")
    .getByRole("button", { name: "Copy", exact: true }).click();
  await expect(page.getByRole("status").last()).toContainText("Copied to clipboard.");
  const copiedText = await page.evaluate(() => navigator.clipboard.readText());
  const normalizeLineEndings = (text: string) => text.replace(/\r\n/g, "\n");
  expect(normalizeLineEndings(copiedText)).toBe(normalizeLineEndings(expectedText));
});

test("works offline with prompt assets, delegate roles and engineering exports", async ({ browser, page }) => {
  await page.goto("./");
  await page.getByRole("button", { name: "Prompt Studio", exact: true }).click();
  const studio = page.locator(".studio-page");
  await expect(studio).toBeVisible();
  await page.context().setOffline(true);
  const useButton = (name: string) => studio.getByRole("button", { name, exact: true });
  await studio.getByRole("textbox", { name: "What should the agent do?" }).fill("Review coordinate-system documentation and preserve the verification steps.");
  await useButton("Use template").click();
  await studio.getByRole("textbox", { name: "Name", exact: true }).fill("Coordinate convention review");
  await studio.getByRole("combobox", { name: "Action", exact: true }).selectOption("review");
  await useButton("Review").click();
  const reviewTools = studio.locator(".prompt-panel-groups details").first();
  await reviewTools.locator("summary").click();
  const problems = reviewTools.getByRole("button", { name: "Problems", exact: true });
  if (await problems.getAttribute("aria-pressed") !== "true") await problems.click();
  await expect(useButton("Review with AI")).toBeDisabled();
  await useButton("Save version").first().click();
  await expect(studio.getByText("Manual snapshot", { exact: false })).toBeVisible();
  await studio.getByRole("combobox", { name: "Action", exact: true }).selectOption("compress");
  await useButton("Compress").click();
  await expect(studio.getByText(/Original \d+ · Candidate \d+ estimated tokens/)).toBeVisible();
  await useButton("Reject candidate").click();

  const management = studio.locator(".prompt-panel-menu").last();
  await management.locator("summary").click();
  await management.getByRole("button", { name: "Export center", exact: true }).click();
  await expect(management).not.toHaveAttribute("open");
  const inspector = studio.getByRole("complementary", { name: "Inspector" });
  await inspector.locator("select").first().selectOption("codex");
  await expect(studio.getByText("AGENTS.md", { exact: true })).toBeVisible();
  const promptDownload = page.waitForEvent("download");
  await useButton("Export").click();
  const instructions = await promptDownload;
  expect(instructions.suggestedFilename()).toBe("AGENTS.md");
  expect(await readFile((await instructions.path())!, "utf8")).toContain("verification steps");
  await studio.getByLabel("Additional target platforms").selectOption(["claude-code", "generic-coding"]);
  const targetsDownload = page.waitForEvent("download");
  await useButton("Export").click();
  const targets = unzipSync(await readFile((await (await targetsDownload).path())!));
  for (const file of ["codex/AGENTS.md", "claude-code/CLAUDE.md", "generic-coding/instructions.md"]) {
    expect(strFromU8(targets[file])).toContain("verification steps");
  }

  await useButton("Context").click();
  const attachment = inspector.locator('input[type=file]');
  await attachment.setInputFiles({ name: "checks.txt", buffer: Buffer.from("Inspect the rendered table."), mimeType: "text/plain" });
  await inspector.locator("summary").filter({ hasText: "checks.txt" }).click();
  await inspector.getByLabel("Include in context").check();
  await attachment.setInputFiles({ name: "verify.py", buffer: Buffer.from("print('review fixture')"), mimeType: "text/x-python" });
  const scriptAttachment = inspector.locator("summary").filter({ hasText: "verify.py" });
  await scriptAttachment.click();
  await scriptAttachment.locator("..").getByLabel("Include in context").check();
  await useButton("Agent skill").click();
  await studio.getByRole("textbox", { name: "Description", exact: true }).fill("Verify the documentation and examples.");
  const screenshots = path.resolve(process.env.CLEANTEXT_SCREENSHOT_DIR ?? "test-results/screenshots", test.info().project.name);
  await mkdir(screenshots, { recursive: true });
  await page.screenshot({ path: path.join(screenshots, "prompt-studio-agent-skill.png") });
  await studio.getByRole("combobox", { name: "verify.py", exact: true }).selectOption("scripts");
  const binaryFixture = Buffer.from([65, 0, 255, 66]);
  await studio.locator('.product-panel input[type=file][multiple]').setInputFiles({
    name: "sample.bin", buffer: binaryFixture, mimeType: "application/octet-stream",
  });
  await expect(studio.getByText("project-workflow/assets/sample.bin", { exact: true })).toBeVisible();
  const skillDownload = page.waitForEvent("download");
  await useButton("Export").click();
  const skill = unzipSync(await readFile((await (await skillDownload).path())!));
  expect(strFromU8(skill["project-workflow/SKILL.md"])).toContain("Verify the documentation and examples.");
  expect(strFromU8(skill["project-workflow/references/checks.txt"])).toBe("Inspect the rendered table.");
  expect(strFromU8(skill["project-workflow/scripts/verify.py"])).toBe("print('review fixture')");
  expect(Buffer.from(skill["project-workflow/assets/sample.bin"])).toEqual(binaryFixture);

  await studio.getByRole("combobox", { name: "New asset" }).selectOption("workflow");
  await studio.locator('input[aria-label="Name"]').fill("Documentation handoff");
  await studio.getByRole("combobox", { name: "Scenario templates" }).selectOption("0");
  await expect(studio.locator(".workflow-map .workflow-node")).toHaveCount(4);
  const flowDownload = page.waitForEvent("download");
  await useButton("Export collaboration package").click();
  const bundle = unzipSync(await readFile((await (await flowDownload).path())!));
  expect(strFromU8(bundle["WORKFLOW.md"])).toContain("Documentation handoff");
  expect(strFromU8(bundle["nodes/2-1.md"])).toContain("Frontend, Backend");
  expect(strFromU8(bundle["HANDOFF.md"])).toContain("Frontend");
  expect(JSON.parse(strFromU8(bundle["workflow.json"])).nodes).toHaveLength(4);
  const packDownload = page.waitForEvent("download");
  await studio.getByRole("complementary", { name: "Asset library" }).getByRole("button", { name: "Export asset pack" }).click();
  const pack = await readFile((await (await packDownload).path())!);

  const fresh = await browser.newContext({ locale: "en-US" });
  try {
    const recovered = await fresh.newPage();
    await recovered.goto(page.url());
    await recovered.getByRole("button", { name: "Prompt Studio", exact: true }).click();
    const freshStudio = recovered.locator(".studio-page");
    await freshStudio.locator('input[type=file][accept=".json,.yml,.yaml"]').setInputFiles({
      name: "prompt-assets.json", buffer: pack, mimeType: "application/json",
    });
    await expect(freshStudio.getByText("Ready to import 2 assets")).toBeVisible();
    await freshStudio.getByRole("button", { name: "Import assets", exact: true }).last().click();
    await expect(freshStudio.getByRole("button", { name: /Documentation handoff/ })).toBeVisible();
    await expect(freshStudio.getByRole("button", { name: /Coordinate convention review/ })).toBeVisible();
  } finally { await fresh.close(); }
});

test("selects two attachment passages, checks the budget and preserves them after reopening", async ({ page }) => {
  await page.goto("./");
  await page.getByRole("button", { name: "Prompt Studio", exact: true }).click();
  const studio = page.locator(".studio-page");
  const button = (name: string) => studio.getByRole("button", { name, exact: true });
  await studio.getByRole("textbox", { name: "What should the agent do?" }).fill("Review the release guide.");
  await button("Start with a blank prompt").click();
  await button("Context").click();
  const inspector = studio.getByRole("complementary", { name: "Inspector" });
  const fixture = "Keep the title.\r\nUnrelated private note.\r\nKeep the checksum.";
  await inspector.locator('input[type="file"]').setInputFiles({
    name: "context.md", buffer: Buffer.from(fixture), mimeType: "text/markdown",
  });
  const name = inspector.locator("summary").filter({ hasText: "context.md" });
  await name.click();
  const attachment = name.locator("..");
  const source = attachment.getByRole("textbox", { name: "Source", exact: true });
  await source.evaluate((element: HTMLTextAreaElement) => {
    element.focus();
    const start = element.value.indexOf("Unrelated");
    element.setSelectionRange(start, start + "Unrelated private note.".length);
    element.dispatchEvent(new Event("select", { bubbles: true }));
  });
  await source.evaluate((element: HTMLTextAreaElement) => {
    const start = element.value.indexOf("Unrelated");
    element.setSelectionRange(start, start);
  });
  await attachment.getByRole("button", { name: "Include selected passage" }).click();
  for (const passage of ["Keep the title.", "Keep the checksum."]) {
    await source.evaluate((element: HTMLTextAreaElement, text) => {
      const start = element.value.indexOf(text);
      element.focus();
      element.setSelectionRange(start, start + text.length);
      element.dispatchEvent(new Event("select", { bubbles: true }));
    }, passage);
    await attachment.getByRole("button", { name: "Include selected passage" }).click();
  }
  await attachment.getByLabel("Include in context").check();
  await inspector.getByLabel("Attachment token limit").fill("1");
  await studio.getByRole("combobox", { name: "Action", exact: true }).selectOption("review");
  await button("Review").click();
  await expect(studio.getByText(/context\.md \(\d+ \/ 1\)/)).toBeVisible();
  await inspector.getByLabel("Attachment token limit").fill("200");
  await button("Save version").first().click();
  await expect(studio.getByText("Manual snapshot", { exact: false })).toBeVisible();
  await page.reload();
  await page.getByRole("button", { name: "Prompt Studio", exact: true }).click();
  await button("Context").click();
  const injection = inspector.locator("details").filter({
    has: page.locator("summary").filter({ hasText: "Included attachments" }),
  });
  await injection.locator("summary").click();
  await expect(injection.locator("pre")).toHaveText("context.md\nKeep the title.\n\nKeep the checksum.");
});

test("moves linked projects, templates, profiles, tests and workflows between browser profiles", async ({ browser, page }) => {
  const project = newAsset("project", "Table editor", { body: "Retain alignment and formulas." });
  const profile = newAsset("profile", "Codex review", { target: "codex", body: "Use the documented verification command." });
  const template = newAsset("template", "Regression template", { body: "{{topic}}", values: { topic: "Table regression" } });
  const testcase = newAsset("test", "Review output", { project: project.id, assertions: "contains:table" });
  const workflow = newAsset("workflow", "Review pipeline", {
    project: project.id, profile: profile.id, nodes: [{ ...newWorkflowNode("Reviewer", 0), task: "Review the document.", output: "Review summary" }],
  });
  const prompt = recordRevision(newAsset("prompt", "Release check", {
    body: "Verify {{topic}}.", profile: profile.id, project: project.id, template: template.id, contextMode: "brief",
  }), "Saved before transfer");
  const data = Buffer.from(storeText({ ...emptyStore, assets: [project, profile, template, testcase, workflow, prompt] }, "yaml"));

  async function importWith(target: typeof page, contents: Buffer, filename: string) {
    await target.goto("./");
    await target.getByRole("button", { name: "Prompt Studio", exact: true }).click();
    const library = target.getByRole("complementary", { name: "Asset library" });
    await library.locator('input[type=file][accept=".json,.yml,.yaml"]').setInputFiles({
      name: filename, buffer: contents, mimeType: "text/plain",
    });
    await expect(library.getByText("Ready to import 6 assets")).toBeVisible();
    await library.getByRole("button", { name: "Import assets", exact: true }).last().click();
    await expect(library.getByRole("button", { name: /Release check/ })).toBeVisible();
    return library;
  }

  const library = await importWith(page, data, "linked-assets.yaml");
  const pending = page.waitForEvent("download");
  await library.getByRole("button", { name: "Export asset pack" }).click();
  const saved = await readFile((await (await pending).path())!);
  const newProfile = await browser.newContext({ locale: "en-US" });
  try {
    const recovered = await newProfile.newPage();
    const recoveredLibrary = await importWith(recovered, saved, "restored-assets.json");
    await recoveredLibrary.getByRole("button", { name: /Release check/ }).click();
    const studio = recovered.locator(".studio-page");
    await studio.getByRole("button", { name: "Preview", exact: true }).click();
    await studio.getByRole("button", { name: "Plain text", exact: true }).click();
    await expect(studio.locator("pre.product-preview").first()).toContainText("Verify Table regression.");
    await expect(studio.locator("pre.product-preview").first()).toContainText("Retain alignment and formulas.");
    const management = studio.locator(".prompt-panel-menu").last();
    await management.locator("summary").click();
    await management.getByRole("button", { name: "Versions", exact: true }).click();
    await expect(studio.getByText(/Saved before transfer/)).toBeVisible();
    await recoveredLibrary.getByRole("button", { name: /Review pipeline/ }).click();
    await expect(studio.locator(".workflow-map .workflow-node")).toHaveText("Reviewer");
  } finally { await newProfile.close(); }
});

test("resizes AI Writing panes with pointer and keyboard while preserving text", async ({ page }) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.setViewportSize({ width: 1280, height: 720 });
  await page.goto("./");
  await page.getByRole("navigation", { name: "Workspace" }).getByRole("button", { name: "AI Writing", exact: true }).click();

  const writing = page.locator(".writing-page");
  const source = writing.locator(".product-pane textarea").first();
  const original = "Keep this multilingual draft intact while resizing the writing workspace.";
  await source.fill(original);
  const separator = writing.getByRole("separator", { name: "Resize source and result panes" });
  await expect(separator).toHaveAttribute("aria-valuenow", "50");
  await expect(writing.locator(".product-split")).toHaveCSS("column-gap", "0px");

  const separatorStyle = await separator.evaluate((element) => {
    const handle = getComputedStyle(element);
    const visibleLine = getComputedStyle(element, "::before");
    return {
      width: handle.width,
      background: handle.backgroundColor,
      border: handle.borderTopWidth,
      cornerRadius: handle.borderTopLeftRadius,
      lineWidth: visibleLine.width,
      lineHeight: visibleLine.height,
    };
  });
  expect(separatorStyle).toEqual({
    width: "12px",
    background: "rgba(0, 0, 0, 0)",
    border: "0px",
    cornerRadius: "0px",
    lineWidth: "2px",
    lineHeight: "34px",
  });

  const bounds = await separator.boundingBox();
  expect(bounds).not.toBeNull();
  const split = await writing.locator(".product-split").boundingBox();
  if (!bounds || !split) throw new Error("Writing split is not visible");
  const y = bounds.y + bounds.height / 2;
  await page.mouse.move(bounds.x + bounds.width / 2, y);
  await page.mouse.down();
  await page.mouse.move(split.x + split.width * 0.60, y, { steps: 5 });
  await page.mouse.up();
  // WebKit can still be painting intermediate pointer moves after mouse.up().
  await expect(separator).toHaveAttribute("aria-valuenow", "60");
  await expect(source).toHaveValue(original);

  await separator.focus();
  await page.keyboard.press("ArrowLeft");
  await expect(separator).toHaveAttribute("aria-valuenow", "57");
  await page.keyboard.press("Escape");
  await expect(separator).toHaveAttribute("aria-valuenow", "50");
  await expect(source).toHaveValue(original);

  const workspaceNavigation = page.getByRole("navigation", { name: "Workspace" });
  await workspaceNavigation.getByRole("button", { name: "Text cleanup", exact: true }).click();
  await workspaceNavigation.getByRole("button", { name: "AI Writing", exact: true }).click();
  await expect(writing.locator(".product-pane textarea").first()).toHaveValue(original);

  const screenshots = path.resolve(process.env.CLEANTEXT_SCREENSHOT_DIR ?? "test-results/screenshots", test.info().project.name);
  await mkdir(screenshots, { recursive: true });
  await page.screenshot({ path: path.join(screenshots, "ai-writing-light.png") });
  await page.emulateMedia({ colorScheme: "dark" });
  await page.screenshot({ path: path.join(screenshots, "ai-writing-dark.png") });
  await workspaceNavigation.getByRole("button", { name: "Text cleanup", exact: true }).click();
  await page.screenshot({ path: path.join(screenshots, "text-cleanup-dark.png") });
  await page.emulateMedia({ colorScheme: "light" });
  await page.screenshot({ path: path.join(screenshots, "text-cleanup-light.png") });
  await workspaceNavigation.getByRole("button", { name: "AI Writing", exact: true }).click();
  await expect(writing.locator(".product-pane textarea").first()).toHaveValue(original);

  await page.setViewportSize({ width: 390, height: 844 });
  await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await expect.poll(() => writing.evaluate((element) => {
    const panes = element.querySelectorAll<HTMLElement>(".product-pane");
    const status = element.querySelector<HTMLElement>(".product-status");
    return !!panes[1] && !!status
      && status.getBoundingClientRect().top >= panes[1].getBoundingClientRect().bottom - 1;
  })).toBe(true);
  await writing.evaluate((element) => { element.scrollTop = 0; });
  await page.screenshot({ path: path.join(screenshots, "ai-writing-mobile-top.png") });
  await writing.evaluate((element) => { element.scrollTop = element.scrollHeight; });
  await page.screenshot({ path: path.join(screenshots, "ai-writing-mobile.png") });
  await page.setViewportSize({ width: 1920, height: 1080 });
  await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await writing.evaluate((element) => { element.scrollTop = 0; });
  await page.screenshot({ path: path.join(screenshots, "ai-writing-wide.png") });
  expect(errors).toEqual([]);
});
