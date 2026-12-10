import tokens from "../../assets/design-system/tokens.json";

export type DesignTheme = "light" | "dark";

export function applyDesignTokens(theme: DesignTheme): void {
  const palette = tokens.themes[theme];
  const root = document.documentElement;
  const variables: Record<string, string> = {
    "--bg": palette.background,
    "--sidebar": palette.sidebar,
    "--surface": palette.surface,
    "--surface-2": palette.surface_alt,
    "--ink": palette.text_primary,
    "--muted": palette.text_secondary,
    "--line": palette.border,
    "--accent": palette.accent,
    "--accent-soft": palette.selection,
    "--accent-ink": palette.accent_ink,
    "--ok": palette.success,
    "--warning": palette.warning,
    "--error": palette.error,
    "--info": palette.info,
    "--focus": palette.focus,
    "--shadow": palette.shadow,
    "--panel": `${tokens.radius.md}px`,
    "--control": `${tokens.radius.sm}px`,
    "--control-height": `${tokens.controls.normal}px`,
    "--rail": `${tokens.layout.sidebar}px`,
    "--font-ui": tokens.typography.ui,
    "--font-mono": tokens.typography.mono,
    "--font-body-size": `${tokens.typography.sizes.body}px`,
    "--line-height-reading": String(tokens.typography.lineHeights.reading),
    "--icon-size": `${tokens.icons.normal}px`,
    "--motion-fast": `${tokens.motion.fast}ms`,
  };
  for (const [name, value] of Object.entries(variables)) {
    root.style.setProperty(name, value);
  }
}
