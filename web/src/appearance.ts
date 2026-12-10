export type ThemePreference = "system" | "light" | "dark";

import { applyDesignTokens, type DesignTheme } from "./design-system";

export function readTheme(): ThemePreference {
  try {
    const value = localStorage.getItem("cleantext-theme");
    if (value === "light" || value === "dark") return value;
  } catch { /* Storage is optional. */ }
  return "system";
}

const systemTheme = matchMedia("(prefers-color-scheme: dark)");
export function applyTheme(preference: ThemePreference): void {
  const theme = preference === "system"
    ? (systemTheme.matches ? "dark" : "light") : preference;
  document.documentElement.dataset.theme = theme;
  applyDesignTokens(theme as DesignTheme);
}

applyTheme(readTheme());
systemTheme.addEventListener("change", () => applyTheme(readTheme()));
