import type { ProductSection } from "../platform";

export type ExportFormat = "md" | "txt" | "docx";
export interface EditorSettings {
  font: "system" | "mono";
  size: number;
  lineHeight: number;
  wrap: boolean;
  lineNumbers: boolean;
  preview: boolean;
  split: number;
  exportFormat: ExportFormat;
  startup: ProductSection;
  autoSave: boolean;
  restoreDraft: boolean;
  shortcuts: boolean;
  layout: "split" | "focus";
}

export const editorDefaults: EditorSettings = {
  font: "system", size: 14, lineHeight: 1.6, wrap: true, lineNumbers: false, preview: true, split: 50,
  exportFormat: "md", startup: "clean", autoSave: true, restoreDraft: true, shortcuts: true, layout: "split",
};

export function editorVariables(settings: EditorSettings): React.CSSProperties {
  return {
    "--document-font": settings.font === "mono" ? "ui-monospace, Consolas, monospace" : "inherit",
    "--document-size": Math.max(12, Math.min(24, settings.size)) + "px",
    "--document-line-height": Math.max(1.2, Math.min(2.4, settings.lineHeight)),
  } as React.CSSProperties;
}
