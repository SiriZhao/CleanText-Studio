import { describe, expect, it } from "vitest";
import tokens from "../../assets/design-system/tokens.json";

function luminance(hex: string): number {
  const channels = [1, 3, 5].map((index) => Number.parseInt(hex.slice(index, index + 2), 16) / 255);
  const [r, g, b] = channels.map((channel) => channel <= 0.04045
    ? channel / 12.92
    : ((channel + 0.055) / 1.055) ** 2.4);
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

function contrast(first: string, second: string): number {
  const a = luminance(first);
  const b = luminance(second);
  return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
}

describe.each(Object.entries(tokens.themes))("%s design tokens", (_name, palette) => {
  it("keeps navigation labels, editor text and active button labels legible", () => {
    for (const surface of [palette.surface, palette.sidebar, palette.background, palette.surface_alt]) {
      expect(contrast(palette.text_primary, surface)).toBeGreaterThanOrEqual(4.5);
      expect(contrast(palette.text_secondary, surface)).toBeGreaterThanOrEqual(4.5);
    }
    expect(contrast(palette.accent_ink, palette.accent)).toBeGreaterThanOrEqual(4.5);
    expect(contrast(palette.focus, palette.surface)).toBeGreaterThanOrEqual(3);
  });
});
