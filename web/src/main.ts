import { Marked, marked, type Token } from "marked";
import { htmlToMarkdown, sanitizeDocumentHtml } from "./document-html";
import {
  cleanText,
  cleanMarkdown,
  type ConversionMode,
  type ConversionRequest,
  type ConversionResponse,
  type SourceFormat,
  type TargetFormat,
} from "./conversion";
import { applyTheme, readTheme, type ThemePreference } from "./appearance";
import { getPreference, languagePreference, languages, matchLocale, savePreference, translate as localized } from "./i18n";
import "../styles.css";

type WorkspaceMode = "clean" | "convert" | "settings";

interface WorkspaceState {
  mode: WorkspaceMode;
  sourceFormat: SourceFormat;
  sourceName: string;
  resultFormat: TargetFormat | null;
  resultText: string;
  resultBlob: Blob | null;
  warnings: string[];
  requestId: number;
  cleanedMarkdown: string | null;
}

const state: WorkspaceState = {
  mode: "clean",
  sourceFormat: "txt",
  sourceName: "",
  resultFormat: null,
  resultText: "",
  resultBlob: null,
  warnings: [],
  requestId: 0,
  cleanedMarkdown: null,
};

let preference = languagePreference(getPreference("cleantext-language"));
let activeLocale = preference === "system" ? matchLocale(navigator.languages) : preference;
let currentDiagnostic = { key: "ready", warning: false, values: {} as Record<string, string> };
let sourceRevision = 0;
let busy = false;
let importWarning = "";
const MAX_FILE_BYTES = 20 * 1024 * 1024;
const $ = <T extends HTMLElement>(id: string): T => {
  const element = document.getElementById(id);
  if (!element) throw new Error(`Missing workspace control: ${id}`);
  return element as T;
};

const sourceText = $("sourceText") as HTMLTextAreaElement;
const resultText = $("resultText") as HTMLTextAreaElement;
const preview = $("preview");
const diagnosticText = $("diagnosticText");
const diagnostics = $("diagnostics");
const runButton = $("runButton") as HTMLButtonElement;
const copyButton = $("copyButton") as HTMLButtonElement;
const downloadButton = $<HTMLButtonElement>("downloadButton");
const exportFormats = $("exportFormats");
const fileInput = $("fileInput") as HTMLInputElement;
const languageSelector = $("language") as HTMLSelectElement;
const markedParser = new Marked({ gfm: true, breaks: false, async: false });

let worker: Worker | undefined;
let pendingResolve: ((response: ConversionResponse) => void) | undefined;
let pendingReject: ((error: Error) => void) | undefined;
let timeoutId = 0;

function translate(key: string): string {
  return localized(activeLocale, key);
}

function applyLanguage(): void {
  document.querySelectorAll<HTMLElement>("[data-i18n]").forEach((element) => {
    element.textContent = translate(element.dataset.i18n ?? "");
  });
  document.querySelectorAll<HTMLTextAreaElement>("[data-i18n-placeholder]").forEach((element) => {
    element.placeholder = translate(element.dataset.i18nPlaceholder ?? "");
  });
  document.querySelectorAll<HTMLElement>("[data-i18n-aria]").forEach((element) => {
    element.setAttribute("aria-label", translate(element.dataset.i18nAria!));
  });
  document.querySelectorAll<HTMLElement>("#workspaceNav button, #aboutOpen").forEach((button) => {
    button.title = button.textContent?.trim() ?? "";
  });
  document.documentElement.lang = activeLocale.replace("_", "-");
  document.documentElement.dir = activeLocale === "ar" ? "rtl" : "ltr";
  $("sourceName").textContent = state.sourceName || translate("untitled");
  runButton.textContent = state.mode === "clean" ? translate("cleanButton") : translate("convertButton");
  const title = translate({ clean: "cleanMode", convert: "convertMode", settings: "settings" }[state.mode]);
  $("workspaceTitle").textContent = title;
  $("workspaceCrumb").textContent = title;
  updateSourceMeta();
  updateStats(state.cleanedMarkdown ?? state.resultText, state.warnings);
  renderDiagnostic();
  setSidebar(document.body.classList.contains("sidebar-expanded"));
}

function renderDiagnostic(): void {
  diagnosticText.textContent = localized(activeLocale, currentDiagnostic.key, currentDiagnostic.values);
  diagnostics.classList.toggle("warning", currentDiagnostic.warning);
}

function setDiagnostic(key: string, warning = false, values: Record<string, string> = {}): void {
  currentDiagnostic = { key, warning, values };
  renderDiagnostic();
}

function makeWorker(): Worker {
  const current = new Worker(new URL("./worker.ts", import.meta.url), { type: "module" });
  current.onmessage = (event: MessageEvent<ConversionResponse>) => {
    window.clearTimeout(timeoutId);
    current.terminate();
    worker = undefined;
    pendingResolve?.(event.data);
    pendingResolve = undefined;
    pendingReject = undefined;
  };
  current.onerror = () => {
    window.clearTimeout(timeoutId);
    current.terminate();
    worker = undefined;
    pendingReject?.(new Error("readFailed"));
    pendingResolve = undefined;
    pendingReject = undefined;
  };
  return current;
}

function runInWorker(request: Omit<ConversionRequest, "id">): Promise<ConversionResponse> {
  if (worker) return Promise.reject(new Error("readFailed"));
  const id = ++state.requestId;
  const current = makeWorker();
  worker = current;
  return new Promise((resolve, reject) => {
    pendingResolve = resolve;
    pendingReject = reject;
    timeoutId = window.setTimeout(() => {
      current.terminate();
      worker = undefined;
      pendingReject?.(new Error("readFailed"));
      pendingResolve = undefined;
      pendingReject = undefined;
    }, 45_000);
    const payload = { ...request, id } satisfies ConversionRequest;
    if (payload.bytes) current.postMessage(payload, [payload.bytes]);
    else current.postMessage(payload);
  });
}

function formatForFile(name: string): SourceFormat {
  const extension = name.split(".").pop()?.toLowerCase();
  if (extension === "md" || extension === "markdown") return "md";
  if (extension === "txt") return "txt";
  if (extension === "docx") return "docx";
  if (extension === "doc") return "doc";
  throw new Error("readFailed");
}

async function importFile(file: File): Promise<void> {
  if (busy) return;
  if (file.size > MAX_FILE_BYTES) { setDiagnostic("tooLarge", true); return; }
  const format = formatForFile(file.name);
  if (format === "doc") { setDiagnostic("docxOnly", true); return; }
  const revision = sourceRevision;
  setBusy(true);
  setDiagnostic("loading");
  try {
    const bytes = await file.arrayBuffer();
    let text: string;
    let warning = "";
    let warningMessages: string[] = [];
    if (format === "docx") {
      const imported = await runInWorker({
        action: "import", sourceFormat: "docx", targetFormat: "md", mode: "faithful", bytes,
      });
      if (!imported.ok || imported.html === undefined) throw new Error("readFailed");
      const converted = htmlToMarkdown(imported.html);
      text = converted.markdown;
      warning = "importWarning";
      warningMessages = [...imported.warnings, ...converted.warnings];
    } else {
      try {
        text = new TextDecoder("utf-8", { fatal: true }).decode(bytes);
      } catch {
        text = new TextDecoder().decode(bytes);
        warning = "encodingWarning";
        warningMessages = [warning];
      }
    }
    if (revision !== sourceRevision) return;
    sourceText.value = text;
    state.sourceFormat = format === "docx" ? "md" : format;
    state.sourceName = file.name;
    resetResult();
    $("sourceName").textContent = file.name;
    updateSourceMeta(format);
    importWarning = warning;
    state.warnings = warningMessages;
    updateStats("", warningMessages);
    setDiagnostic(warning || "ready", Boolean(warning));
  } finally {
    setBusy(false);
  }
}

function structureStats(markdown: string): { headings: number; lists: number; tables: number } {
  const count = (tokens: Token[]): { headings: number; lists: number; tables: number } => {
    const result = { headings: 0, lists: 0, tables: 0 };
    for (const token of tokens) {
      if (token.type === "heading") result.headings += 1;
      if (token.type === "table") result.tables += 1;
      if (token.type === "list") {
        result.lists += token.items.length;
        for (const item of token.items) {
          const nested = count(item.tokens);
          result.headings += nested.headings;
          result.lists += nested.lists;
          result.tables += nested.tables;
        }
      } else if ("tokens" in token && token.tokens) {
        const nested = count(token.tokens);
        result.headings += nested.headings;
        result.lists += nested.lists;
        result.tables += nested.tables;
      }
    }
    return result;
  };
  return count(marked.lexer(markdown));
}

function updateStats(markdown: string, warnings: string[]): void {
  const stats = structureStats(markdown);
  const number = new Intl.NumberFormat(document.documentElement.lang);
  $("structureStats").textContent = localized(activeLocale, "stats", {
    h: number.format(stats.headings), l: number.format(stats.lists), t: number.format(stats.tables),
  });
  $("warningStats").textContent = localized(activeLocale, "warnings", { n: number.format(warnings.length) });
}

function renderMarkdown(markdown: string): void {
  const html = markedParser.parse(markdown, { async: false });
  const safeHtml = sanitizeDocumentHtml(html);
  const detached = document.createElement("div");
  detached.innerHTML = safeHtml;
  detached.querySelectorAll<HTMLAnchorElement>("a[href]").forEach((anchor) => {
    anchor.target = "_blank";
    anchor.rel = "noreferrer noopener";
  });
  preview.replaceChildren(...detached.childNodes);
}

function updateSourceMeta(format?: SourceFormat): void {
  $("sourceMeta").textContent = localized(activeLocale, "characters", {
    count: new Intl.NumberFormat(document.documentElement.lang).format(sourceText.value.length),
  });
  if (format) $("sourceFormat").textContent = format.toUpperCase();
}

function showResult(text: string, format: TargetFormat, warnings: string[], blob: Blob | null = null): void {
  state.resultText = text;
  state.resultFormat = format;
  state.resultBlob = blob;
  state.warnings = warnings;
  resultText.value = text;
  if (format === "txt" && state.cleanedMarkdown === null) {
    const plain = document.createElement("pre");
    plain.className = "plain-text-preview";
    plain.textContent = text;
    preview.replaceChildren(plain);
  } else {
    renderMarkdown(state.cleanedMarkdown ?? text);
  }
  updateStats(state.cleanedMarkdown ?? text, warnings);
  updateActions();
  setActivePane("result");
}

function currentMode(): ConversionMode {
  const preset = ($("preset") as HTMLSelectElement).value;
  if (preset === "agent-ready" || preset === "smart") return preset;
  return "faithful";
}

async function run(): Promise<void> {
  if (busy) return;
  const source = sourceText.value;
  if (!source.trim()) {
    setDiagnostic("emptyInput", true);
    return;
  }
  const revision = sourceRevision;
  const warnings = importWarning ? [importWarning] : [];
  setBusy(true);
  closeExportMenu();
  setDiagnostic("loading");
  try {
    if (state.mode === "clean") {
      state.cleanedMarkdown = cleanMarkdown(source);
      const cleaned = cleanText(source);
      showResult(cleaned, "txt", warnings);
      setDiagnostic(importWarning || "ready", Boolean(importWarning));
      return;
    }

    const target = ($("targetFormat") as HTMLSelectElement).value as TargetFormat;
    const converted = await runInWorker({
      action: "convert",
      sourceFormat: state.sourceFormat,
      targetFormat: target,
      mode: currentMode(),
      text: source,
    });
    if (revision !== sourceRevision) return;
    if (!converted.ok) throw new Error("readFailed");
    state.cleanedMarkdown = null;
    const allWarnings = [...warnings, ...converted.warnings];
    if (target === "docx") {
      if (!converted.blob) throw new Error("readFailed");
      showResult(source, "docx", allWarnings, converted.blob);
      setDiagnostic("docxReady", allWarnings.length > 0);
    } else {
      const output = converted.text ?? "";
      showResult(output, target, allWarnings);
      setDiagnostic(allWarnings.length ? "conversionWarning" : "ready", allWarnings.length > 0);
    }
  } catch {
    setDiagnostic("readFailed", true);
  } finally {
    setBusy(false);
  }
}

function updateActions(): void {
  const available = Boolean(state.resultBlob || state.resultText.trim() || state.cleanedMarkdown?.trim());
  downloadButton.disabled = busy || !available;
  copyButton.disabled = busy || state.resultFormat === "docx" || !state.resultText.trim();
}

function setBusy(value: boolean): void {
  busy = value;
  runButton.disabled = value;
  updateActions();
}

function resetResult(): void {
  sourceRevision += 1;
  state.resultFormat = null;
  state.resultBlob = null;
  state.resultText = "";
  state.cleanedMarkdown = null;
  state.warnings = [];
  resultText.value = "";
  preview.replaceChildren();
  const empty = document.createElement("p");
  empty.dataset.i18n = "empty";
  empty.className = "empty-state";
  empty.textContent = translate("empty");
  preview.append(empty);
  updateActions();
  closeExportMenu();
  updateStats("", []);
}

function closeExportMenu(restoreFocus = false): void {
  exportFormats.hidden = true;
  downloadButton.setAttribute("aria-expanded", "false");
  if (restoreFocus) downloadButton.focus();
}

async function downloadResult(extension: TargetFormat): Promise<void> {
  if (downloadButton.disabled) return;
  const revision = sourceRevision;
  const name = (state.sourceName || "document").replace(/\.[^.]+$/, "");
  closeExportMenu(true);
  setBusy(true);
  try {
    let blob = state.resultBlob;
    if (extension === "docx" && !blob && state.cleanedMarkdown !== null) {
      const converted = await runInWorker({
        action: "convert", sourceFormat: "md", targetFormat: "docx",
        mode: "faithful", text: state.cleanedMarkdown,
      });
      if (!converted.ok || !converted.blob) throw new Error("exportFailed");
      blob = converted.blob;
    } else if (extension !== "docx") {
      const markdown = state.cleanedMarkdown ?? state.resultText;
      blob = new Blob([extension === "md" ? markdown : state.resultText], {
        type: extension === "md" ? "text/markdown;charset=utf-8" : "text/plain;charset=utf-8",
      });
    }
    if (!blob) throw new Error("exportFailed");
    if (revision !== sourceRevision) return;
    const link = document.createElement("a");
    const url = URL.createObjectURL(blob);
    link.href = url;
    link.download = `${name}-${state.cleanedMarkdown === null ? "converted" : "cleaned"}.${extension}`;
    document.body.append(link);
    link.click();
    link.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    setDiagnostic("downloaded", false, { format: extension.toUpperCase() });
  } catch {
    setDiagnostic("exportFailed", true);
  } finally {
    setBusy(false);
    if (document.activeElement === document.body && !downloadButton.disabled) downloadButton.focus();
  }
}

function setMode(mode: WorkspaceMode): void {
  state.mode = mode;
  document.body.classList.toggle("mode-convert", mode === "convert");
  $("workbench").hidden = mode === "settings";
  $("settingsPanel").hidden = mode !== "settings";
  document.querySelectorAll<HTMLButtonElement>(".mode-tab").forEach((tab) => {
    const active = tab.dataset.mode === mode;
    tab.classList.toggle("active", active);
    tab.setAttribute("aria-pressed", String(active));
  });
  applyLanguage();
}

function setResultTab(tab: HTMLButtonElement): void {
  document.querySelectorAll<HTMLButtonElement>(".result-tab[data-result]").forEach((button) => {
    const active = button === tab;
    button.classList.toggle("active", active);
    button.setAttribute("aria-pressed", String(active));
  });
  preview.classList.toggle("hidden", tab.dataset.result !== "preview");
  resultText.classList.toggle("visible", tab.dataset.result === "markdown");
}

function setActivePane(pane: "source" | "result"): void {
  $("panes").setAttribute("data-active-pane", pane);
  document.querySelectorAll<HTMLButtonElement>(".pane-tab").forEach((button) => {
    const active = button.dataset.pane === pane;
    button.classList.toggle("active", active);
    button.setAttribute("aria-pressed", String(active));
  });
}

fileInput.addEventListener("change", () => {
  const file = fileInput.files?.[0];
  fileInput.value = "";
  if (file) void importFile(file).catch(() => setDiagnostic("readFailed", true));
});

$("pasteButton").addEventListener("click", async () => {
  try {
    sourceText.value = await navigator.clipboard.readText();
    state.sourceFormat = "txt";
    state.sourceName = "";
    $("sourceName").textContent = translate("untitled");
    sourceText.dispatchEvent(new Event("input"));
    setActivePane("source");
    sourceText.focus();
  } catch {
    setDiagnostic("clipboardFailed", true);
  }
});

$("sampleButton").addEventListener("click", () => {
  sourceText.value = `# A clearer way to work

Good documents make ideas easier to understand. Preserve the structure, remove distractions, and keep the meaning intact.

## Project overview

This sample shows a reading hierarchy for headings, paragraphs, tables, and formulas.

| Stage | Focus | Status |
| --- | --- | --- |
| 01 | Review the source | Ready |
| 02 | Refine the structure | Next |

$$E = mc^2$$

- Check the headings and lists.
- Review the document before exporting.`;
  state.sourceFormat = "md";
  state.sourceName = "workspace-example.md";
  $("sourceName").textContent = state.sourceName;
  sourceText.dispatchEvent(new Event("input"));
  setActivePane("source");
  sourceText.focus();
});
runButton.addEventListener("click", () => void run());
copyButton.addEventListener("click", async () => {
  if (state.resultFormat === "docx") return;
  try {
    await navigator.clipboard.writeText(state.resultText);
    setDiagnostic("copied");
  } catch {
    setDiagnostic("clipboardFailed", true);
  }
});
$("downloadButton").addEventListener("click", () => {
  if (state.cleanedMarkdown === null && state.resultFormat) {
    void downloadResult(state.resultFormat);
  } else if (exportFormats.hidden) {
    exportFormats.hidden = false;
    downloadButton.setAttribute("aria-expanded", "true");
    exportFormats.querySelector("button")?.focus();
  } else closeExportMenu();
});
for (const button of exportFormats.querySelectorAll("button")) {
  button.addEventListener("click", () => void downloadResult(button.dataset.export as TargetFormat));
}
document.addEventListener("click", (event) => {
  if (event.target instanceof Node && !exportFormats.contains(event.target) && !downloadButton.contains(event.target)) closeExportMenu();
});
const themePreference = $("themePreference") as HTMLSelectElement;
themePreference.value = readTheme();
themePreference.addEventListener("change", () => {
  applyTheme(themePreference.value as ThemePreference);
  savePreference("cleantext-theme", themePreference.value);
});
for (const [code, name] of Object.entries(languages)) {
  const option = new Option(name, code);
  option.lang = code.replace("_", "-");
  option.dir = code === "ar" ? "rtl" : "ltr";
  languageSelector.add(option);
}
languageSelector.value = preference;
function refreshLocale(): void {
  activeLocale = preference === "system" ? matchLocale(navigator.languages) : preference;
  applyLanguage();
}
languageSelector.addEventListener("change", () => {
  preference = languagePreference(languageSelector.value);
  savePreference("cleantext-language", preference);
  refreshLocale();
});
window.addEventListener("languagechange", refreshLocale);
document.querySelectorAll<HTMLButtonElement>(".mode-tab").forEach((tab) => {
  tab.addEventListener("click", () => setMode(tab.dataset.mode as WorkspaceMode));
});
for (const pane of ["language", "theme"]) {
  $(`${pane}Tab`).addEventListener("click", () => {
    for (const name of ["language", "theme"]) {
      const active = name === pane;
      $(`${name}Panel`).hidden = !active;
      $(`${name}Tab`).classList.toggle("active", active);
      $(`${name}Tab`).setAttribute("aria-pressed", String(active));
    }
  });
}
document.querySelectorAll<HTMLButtonElement>(".result-tab[data-result]").forEach((tab) => {
  tab.addEventListener("click", () => setResultTab(tab));
});
document.querySelectorAll<HTMLButtonElement>(".pane-tab").forEach((tab) => {
  tab.addEventListener("click", () => setActivePane(tab.dataset.pane === "result" ? "result" : "source"));
});
sourceText.addEventListener("input", () => {
  resetResult();
  importWarning = "";
  updateSourceMeta(state.sourceFormat);
  setDiagnostic("ready");
});
for (const control of [$("targetFormat"), $("preset")]) {
  control.addEventListener("change", () => { resetResult(); setDiagnostic("ready"); });
}

const dropzone = $("dropzone");
for (const eventName of ["dragenter", "dragover"] as const) {
  dropzone.addEventListener(eventName, (event) => {
    event.preventDefault();
    dropzone.classList.add("dragging");
  });
}
for (const eventName of ["dragleave", "drop"] as const) {
  dropzone.addEventListener(eventName, (event) => {
    event.preventDefault();
    dropzone.classList.remove("dragging");
  });
}
dropzone.addEventListener("drop", (event) => {
  const file = (event as DragEvent).dataTransfer?.files[0];
  if (file) void importFile(file).catch(() => setDiagnostic("readFailed", true));
});

const sidebarToggle = $("sidebarToggle");
const compactWorkspace = matchMedia("(max-width: 760px)");
let desktopSidebarExpanded = true;
try { desktopSidebarExpanded = localStorage.getItem("cleantext-sidebar") !== "collapsed"; } catch { /* Storage is optional. */ }
function setSidebar(expanded: boolean): void {
  document.body.classList.toggle("sidebar-expanded", expanded);
  sidebarToggle.setAttribute("aria-expanded", String(expanded));
  sidebarToggle.title = translate(expanded ? "collapse" : "expand");
  sidebarToggle.setAttribute("aria-label", sidebarToggle.title);
}
function resetSidebar(): void { setSidebar(!compactWorkspace.matches && desktopSidebarExpanded); }
compactWorkspace.addEventListener("change", resetSidebar);
resetSidebar();
sidebarToggle.addEventListener("click", () => {
  const expanded = sidebarToggle.getAttribute("aria-expanded") !== "true";
  setSidebar(expanded);
  if (!compactWorkspace.matches) {
    desktopSidebarExpanded = expanded;
    try { localStorage.setItem("cleantext-sidebar", expanded ? "expanded" : "collapsed"); } catch { /* Storage is optional. */ }
  }
});
for (const item of document.querySelectorAll<HTMLButtonElement>("#workspaceNav button, #aboutOpen")) {
  item.addEventListener("click", () => { if (compactWorkspace.matches) setSidebar(false); });
}
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && !exportFormats.hidden) {
    event.preventDefault();
    closeExportMenu(true);
    return;
  }
  if (event.key === "Escape" && compactWorkspace.matches && document.body.classList.contains("sidebar-expanded")) {
    setSidebar(false);
    sidebarToggle.focus();
  }
});
const aboutOpen = $("aboutOpen");
const aboutDialog = $<HTMLDialogElement>("aboutDialog");
aboutOpen.addEventListener("click", () => {
  aboutOpen.focus();
  aboutDialog.showModal();
});
aboutDialog.addEventListener("close", () => aboutOpen.focus());
$("aboutClose").addEventListener("click", () => aboutDialog.close());
applyLanguage();
