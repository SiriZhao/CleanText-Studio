import { describe, expect, it } from "vitest";
import type { CleanOptions } from "./platform";
import { cleanBrowserText } from "./browser-clean";

const defaults: CleanOptions = {
  removeMarkdown: true,
  removeEmoji: true,
  cleanInstructionalLabels: false,
  preserveMath: true,
};

describe("browser text cleaning", () => {
  it("applies Markdown and emoji choices independently", () => {
    const source = "# Heading 😀\n\nA useful paragraph.";

    expect(cleanBrowserText(source, defaults)).toBe("Heading \n\nA useful paragraph.");
    expect(cleanBrowserText(source, { ...defaults, removeMarkdown: false })).toContain("# Heading ");
    expect(cleanBrowserText(source, { ...defaults, removeEmoji: false })).toContain("😀");
  });

  it("removes only high-confidence multilingual AI wrappers when enabled", () => {
    const source = "Certainly: Here is the result.\n\nInput:\n\n123\n\nThe result is 42.\n\nThanks for reading.";
    const enabled = cleanBrowserText(source, {
      ...defaults,
      removeMarkdown: false,
      removeEmoji: false,
      cleanInstructionalLabels: true,
    });

    expect(enabled).toContain("Here is the result.");
    expect(enabled).not.toContain("Certainly:");
    expect(enabled).not.toContain("Input:");
    expect(enabled).not.toContain("Thanks for reading.");
  });

  it("leaves instructional scaffolding intact when the option is disabled", () => {
    const source = "Sure: Here is the result.\n\nClick:\n\nOpen the link.";
    expect(cleanBrowserText(source, { ...defaults, removeMarkdown: false, cleanInstructionalLabels: false }))
      .toContain("Click:");
  });

  it("preserves equations and removes decorations around them", () => {
    const source = "⭐ $x_i = mc^2$ 😀";
    expect(cleanBrowserText(source, defaults)).toBe("$x_i = mc^2$");
    expect(cleanBrowserText(source, { ...defaults, preserveMath: false })).not.toContain("$x_i");
  });
});
