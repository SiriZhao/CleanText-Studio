import { expect, test, type Page } from "@playwright/test";

async function visit(page: Page, name: "AI Writing" | "Prompt Studio") {
  await page.goto("./", { waitUntil: "domcontentloaded" });
  await page.getByRole("navigation", { name: "Workspace" }).getByRole("button", { name, exact: true }).click();
  return page.locator(name === "AI Writing" ? ".writing-page" : ".studio-page");
}

test("revises a selection locally, preserves review choices and refuses stale edits", async ({ page }) => {
  const writing = await visit(page, "AI Writing");
  const source = writing.getByRole("textbox", { name: "Source", exact: true });
  const result = writing.getByRole("textbox", { name: "Result", exact: true });
  const button = (name: string) => writing.getByRole("button", { name, exact: true });
  await source.fill("Keep. Old words stay here. End.");
  await source.evaluate((field: HTMLTextAreaElement) => {
    field.focus();
    field.setSelectionRange(6, 26);
    field.dispatchEvent(new Event("select", { bubbles: true }));
  });
  await writing.getByLabel("Process selected text").check();
  await button("Revise from source").click();
  await expect(result).toHaveValue("Old words stay here.");
  await result.fill("New words stay there.");
  await button("Diff").click();
  const choices = writing.getByRole("checkbox", { name: "Use this change" });
  await expect(choices).toHaveCount(2);
  await choices.first().uncheck();
  await button("Compare").click();
  await expect(writing.locator(".product-compare pre").last()).toHaveText("Old words stay there.");
  await button("Diff").click();
  await writing.getByRole("combobox", { name: "Diff" }).selectOption("paragraphs");
  await button("Result").click();
  await expect(result).toHaveValue("Old words stay there.");
  await button("Apply to source").click();
  await expect(source).toHaveValue("Keep. Old words stay there. End.");
  await button("Undo").click();
  await expect(source).toHaveValue("Keep. Old words stay here. End.");
  await button("Redo").click();
  await source.fill("Unrelated source");
  await expect(button("Apply to source")).toBeDisabled();
  await expect(writing.getByRole("status")).toContainText("The source changed");
});

test("keeps the selected candidate when a newer version is saved", async ({ page }) => {
  const studio = await visit(page, "Prompt Studio");
  const button = (name: string) => studio.getByRole("button", { name, exact: true });
  await button("Start with a blank prompt").click();
  await studio.locator(".prompt-body").fill("Keep this.\n\nKeep this.");
  await studio.locator(".prompt-panel-menu summary").click();
  await button("Compress").click();
  await expect(studio.locator(".product-diff del")).toContainText("Keep this.");
  await studio.locator(".prompt-task-actions").getByRole("button", { name: "Save version" }).click();
  await expect(studio.getByText(/Manual snapshot/)).toBeVisible();
  await studio.locator(".prompt-panel-menu summary").click();
  await studio.locator(".prompt-panel-menu").getByRole("button", { name: "Diff" }).click();
  await expect(studio.locator(".product-diff del")).toContainText("Keep this.");
  await button("Apply to source").click();
  await expect(studio.locator(".prompt-body")).toHaveValue(/^Keep this\.\s*$/);
  await expect(studio.locator(".prompt-tray")).toHaveCount(0);
});

test("adds a localized section and keeps it in the Chinese prompt preview", async ({ page }) => {
  await page.addInitScript(() => localStorage.setItem("cleantext-language", "zh_CN"));
  await page.goto("./");
  await page.getByRole("button", { name: "指令工坊" }).click();
  const studio = page.locator(".studio-page");
  await studio.getByRole("button", { name: "新建空白指令" }).click();
  await studio.getByRole("combobox", { name: "添加区块" }).selectOption({ label: "验收标准" });
  const field = studio.getByRole("textbox", { name: "验收标准" });
  await expect(field).toBeFocused();
  await field.fill("保留所有引用。");
  await studio.getByRole("button", { name: "预览", exact: true }).click();
  await studio.getByRole("button", { name: "纯文本" }).click();
  await expect(studio.locator("pre.product-preview")).toContainText("## 验收标准\n\n保留所有引用。");
});

test("keeps instructions specific to the tool without copying source text", async ({ context, page, browserName }) => {
  test.skip(browserName !== "chromium", "Clipboard permissions are exercised in Chromium.");
  await context.grantPermissions(["clipboard-read", "clipboard-write"]);
  const writing = await visit(page, "AI Writing");
  await writing.getByRole("textbox", { name: "Source" }).fill("Private draft");
  const more = writing.getByRole("combobox", { name: "More tools" });
  await more.selectOption("translate");
  await writing.getByRole("textbox", { name: "Output language" }).fill("Korean");
  await writing.getByRole("button", { name: "Proofread" }).click();
  const copy = writing.getByRole("button", { name: "Copy instructions" });
  await copy.click();
  await expect(writing.getByRole("status")).toContainText("Copied");
  const instruction = await page.evaluate(() => navigator.clipboard.readText());
  expect(instruction).toContain("Correct spelling");
  expect(instruction).not.toMatch(/Korean|Private draft/);
  await more.selectOption("translate");
  await expect(writing.getByRole("textbox", { name: "Output language" })).toHaveValue("Korean");
  await copy.click();
  await expect.poll(() => page.evaluate(() => navigator.clipboard.readText())).toContain("Korean");
});

test("searches templates independently and returns to a fresh editor after review", async ({ page }) => {
  const studio = await visit(page, "Prompt Studio");
  const button = (name: string) => studio.getByRole("button", { name, exact: true });
  const objective = studio.getByRole("textbox", { name: "What should the agent do?" });
  await expect(studio.getByRole("complementary")).toHaveCount(0);
  await objective.fill("Check the proposed wording");
  await button("Asset library").click();
  await studio.locator(".prompt-library input[type=search]").fill("unrelated");
  await button("Search assets").click();
  const dialog = page.getByRole("dialog", { name: "Search assets" });
  await dialog.getByRole("textbox").fill("Verify a claim");
  await dialog.getByRole("button", { name: /Verify a claim/ }).click();
  await expect(studio.getByRole("combobox", { name: "Scenario templates" })).toHaveValue("research-fact-check");
  await expect(objective).toHaveValue("Check the proposed wording");
  await button("Use template").click();
  await expect(studio.locator(".prompt-block textarea").first()).toHaveValue("Check the proposed wording");
  await button("Preview").click();
  await button("Review").click();
  await expect(studio.locator(".prompt-tray")).toBeVisible();
  await button("Quick start").click();
  await expect(objective).toHaveValue("");
  await button("Start with a blank prompt").click();
  await expect(button("Structured")).toHaveAttribute("aria-pressed", "true");
  await expect(studio.locator(".prompt-tray")).toHaveCount(0);
  await expect(studio.locator(".prompt-body")).toHaveValue("");
  await studio.locator(".prompt-panel-menu summary").click();
  await page.keyboard.press("Escape");
  await expect(studio.locator(".prompt-panel-menu")).not.toHaveAttribute("open");
});

test("uses the desktop controls with a simulated local model in focus mode", async ({ page }) => {
  await page.addInitScript(() => {
    localStorage.setItem("cleantext-auto-updates", "false");
    localStorage.setItem("cleantext-legacy-preferences-v1", "true");
    let cancel: (() => void) | undefined;
    Object.assign(window, {
      isTauri: true,
      __TAURI_INTERNALS__: {
        transformCallback: () => 1,
        invoke: async (cmd: string, args?: { request?: { operation: string; payload: { text: string } } }) => {
          if (cmd === "cancel_request") { cancel?.(); return; }
          const request = args?.request;
          if (request?.operation === "intelligence.catalog") return {
            models: [{ id: "fixture", name: "Local test model", lifecycle: "ready", provider: "local" }],
            runtime: { backend: "cpu" }, network: false,
          };
          if (request?.operation === "intelligence.generate") {
            if (request.payload.text === "wait") await new Promise<void>((resolve) => { cancel = resolve; });
            return { text: request.payload.text.replace("typo", "corrected"), modelId: "fixture" };
          }
        },
      },
    });
  });
  const writing = await visit(page, "AI Writing");
  const button = (name: string) => writing.getByRole("button", { name, exact: true });
  const source = writing.getByRole("textbox", { name: "Source", exact: true });
  await source.fill("A typo in 2026.");
  await button("Focus mode").click();
  await button("Generate").click();
  await expect(writing.getByRole("textbox", { name: "Result" })).toHaveValue("A corrected in 2026.");
  await expect(source).toBeHidden();
  await button("Apply to source").click();
  await expect(source).toHaveValue("A corrected in 2026.");
  await source.fill("wait");
  await button("Generate").click();
  await button("Cancel").click();
  await expect(writing.getByRole("status")).toContainText("Operation cancelled");
  await expect(writing.getByRole("textbox", { name: "Result" })).toHaveValue("A corrected in 2026.");
});
