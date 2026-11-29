import { Marked, marked, type Token } from "marked";
import { htmlToMarkdown, sanitizeDocumentHtml } from "./document-html";
import {
  cleanText,
  type ConversionMode,
  type ConversionRequest,
  type ConversionResponse,
  type SourceFormat,
  type TargetFormat,
} from "./conversion";
import "../styles.css";

type WorkspaceMode = "clean" | "convert";

interface WorkspaceState {
  mode: WorkspaceMode;
  sourceFormat: SourceFormat;
  sourceName: string;
  resultFormat: TargetFormat | null;
  resultText: string;
  resultBlob: Blob | null;
  warnings: string[];
  requestId: number;
  language: "en" | "zh";
}

const copy: Record<"en" | "zh", Record<string, string>> = {
  en: {
    eyebrow: "LOCAL DOCUMENT WORKSPACE",
    title: "Clean. Convert. Structure.",
    subtitle: "A private browser workspace for clean text and agent-ready Markdown.",
    local: "Files stay in your browser",
    cleanMode: "Text cleanup",
    convertMode: "File conversion",
    dropTitle: "Open file",
    sample: "Load example",
    workspace: "Workspace",
    appearance: "Appearance",
    editable: "Editable",
    quickStartTitle: "Quick start",
    dropHint: "Markdown · TXT · DOCX · DOC (desktop)",
    paste: "Paste",
    target: "Target",
    preset: "Preset",
    faithful: "Faithful",
    agent: "Agent-ready Markdown",
    smart: "Smart structure",
    cleanButton: "Clean text",
    convertButton: "Convert document",
    ready: "Ready for a local document.",
    source: "SOURCE",
    result: "RESULT",
    untitled: "Untitled document",
    preview: "Rendered preview",
    copy: "Copy",
    download: "Download",
    rendered: "Preview",
    markdownSource: "Text",
    empty: "Your converted document will appear here.",
    structure: "STRUCTURE",
    warnings: "WARNINGS",
    privacy: "PRIVACY",
    localOnly: "Local only",
    desktop: "DESKTOP",
    downloadDesktop: "Download app",
    security: "Privacy & security",
    sourcePlaceholder: "Paste text or Markdown here…",
    loading: "Reading this document locally…",
    docxReady: "DOCX ready. Preview shows the source structure.",
    emptyInput: "Add a document before running a conversion.",
    tooLarge: "This browser workspace supports files up to 20 MB.",
    copied: "Copied to clipboard.",
    docxOnly: "Legacy .doc files require the desktop app and LibreOffice.",
    cleanNotice: "Browser cleaning covers basic Markdown cleanup. The desktop app provides the complete structured cleaner.",
    toggleTheme: "Toggle theme",
    about: "About & help",
    quickStart: "Open or paste a document, choose a mode, then review and download the result.",
    close: "Close",
    themeSystem: "System",
    themeLight: "Light",
    themeDark: "Dark",
  },
  zh: {
    eyebrow: "本地文档工作台",
    title: "清洗 · 转换 · 结构化",
    subtitle: "面向人类与 AI Agent 的隐私优先浏览器文档工具。",
    local: "文件只在浏览器本地处理",
    cleanMode: "文本清洗",
    convertMode: "文档转换",
    dropTitle: "打开文件",
    dropHint: "Markdown · TXT · DOCX · DOC（桌面版）",
    sample: "加载示例",
    workspace: "工作区",
    appearance: "外观",
    editable: "可编辑",
    about: "关于与帮助",
    quickStartTitle: "快速上手",
    quickStart: "打开或粘贴文档，选择处理模式，再检查并下载结果。",
    close: "关闭",
    paste: "粘贴",
    target: "目标格式",
    preset: "预设",
    faithful: "忠实转换",
    agent: "Agent-ready Markdown",
    smart: "智能结构识别",
    cleanButton: "清洗文本",
    convertButton: "转换文档",
    ready: "等待本地文档。",
    source: "源内容",
    result: "结果",
    untitled: "未命名文档",
    preview: "渲染预览",
    copy: "复制",
    download: "下载",
    rendered: "预览",
    markdownSource: "文本",
    empty: "转换结果将在这里显示。",
    structure: "结构",
    warnings: "告警",
    privacy: "隐私",
    localOnly: "仅本地处理",
    desktop: "桌面版",
    downloadDesktop: "下载客户端",
    security: "隐私与安全",
    sourcePlaceholder: "在此粘贴文本或 Markdown…",
    loading: "正在本地读取文档…",
    docxReady: "DOCX 已生成。预览显示源文档结构。",
    emptyInput: "请先添加文档再开始转换。",
    tooLarge: "浏览器工作台支持最大 20 MB 的文件。",
    copied: "已复制到剪贴板。",
    docxOnly: "旧版 .doc 文件需要桌面版和 LibreOffice。",
    cleanNotice: "浏览器版提供基础 Markdown 清理。完整结构化清洗请使用桌面版。",
    toggleTheme: "切换主题",
    themeSystem: "跟随系统",
    themeLight: "浅色",
    themeDark: "深色",
  },
};

const state: WorkspaceState = {
  mode: "clean",
  sourceFormat: "txt",
  sourceName: "",
  resultFormat: null,
  resultText: "",
  resultBlob: null,
  warnings: [],
  requestId: 0,
  language: "en",
};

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
const fileInput = $("fileInput") as HTMLInputElement;
const languageSelector = $("language") as HTMLSelectElement;
const markedParser = new Marked({ gfm: true, breaks: false, async: false });

let worker: Worker | undefined;
let pendingResolve: ((response: ConversionResponse) => void) | undefined;
let pendingReject: ((error: Error) => void) | undefined;
let timeoutId = 0;

function translate(key: string): string {
  return copy[state.language][key] ?? copy.en[key] ?? key;
}

function applyLanguage(): void {
  document.querySelectorAll<HTMLElement>("[data-i18n]").forEach((element) => {
    element.textContent = translate(element.dataset.i18n ?? "");
  });
  document.querySelectorAll<HTMLTextAreaElement>("[data-i18n-placeholder]").forEach((element) => {
    element.placeholder = translate(element.dataset.i18nPlaceholder ?? "");
  });
  document.documentElement.lang = state.language === "zh" ? "zh-CN" : "en";
  $("sourceName").textContent = state.sourceName || translate("untitled");
  runButton.textContent = state.mode === "clean" ? translate("cleanButton") : translate("convertButton");
  const title = translate(state.mode === "convert" ? "convertMode" : "cleanMode");
  $("workspaceTitle").textContent = title;
  $("workspaceCrumb").textContent = title;
  $("themePreference").setAttribute("aria-label", translate("appearance"));
}

function setDiagnostic(message: string, warning = false): void {
  diagnosticText.textContent = message;
  diagnostics.classList.toggle("warning", warning);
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
    pendingReject?.(new Error("The local conversion worker stopped unexpectedly."));
    pendingResolve = undefined;
    pendingReject = undefined;
  };
  return current;
}

function runInWorker(request: Omit<ConversionRequest, "id">): Promise<ConversionResponse> {
  if (worker) {
    worker.terminate();
    worker = undefined;
    pendingResolve = undefined;
    pendingReject = undefined;
  }
  const id = ++state.requestId;
  const current = makeWorker();
  worker = current;
  return new Promise((resolve, reject) => {
    pendingResolve = resolve;
    pendingReject = reject;
    timeoutId = window.setTimeout(() => {
      current.terminate();
      worker = undefined;
      pendingReject?.(new Error("Local conversion timed out. Try a smaller document."));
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
  throw new Error("Choose a Markdown, TXT, or DOCX file.");
}

async function readTextFile(file: File): Promise<string> {
  const bytes = await file.arrayBuffer();
  try {
    return new TextDecoder("utf-8", { fatal: true }).decode(bytes);
  } catch {
    setDiagnostic("This file is not valid UTF-8. It was decoded with replacement characters.", true);
    return new TextDecoder("utf-8").decode(bytes);
  }
}

async function importFile(file: File): Promise<void> {
  if (file.size > MAX_FILE_BYTES) throw new Error(translate("tooLarge"));
  const format = formatForFile(file.name);
  state.sourceName = file.name;
  state.resultFormat = null;
  state.resultBlob = null;
  state.warnings = [];
  $("sourceName").textContent = file.name;
  $("sourceFormat").textContent = (format ?? "txt").toUpperCase();
  $("sourceMeta").textContent = `${(file.size / 1024).toFixed(1)} KB`;
  if (format === "doc") {
    sourceText.value = "";
    state.sourceFormat = format;
    updateStats("", []);
    setDiagnostic(translate("docxOnly"), true);
    return;
  }
  if (format === "docx") {
    setDiagnostic(translate("loading"));
    const bytes = await file.arrayBuffer();
    const imported = await runInWorker({
      action: "import",
      sourceFormat: "docx",
      targetFormat: "md",
      mode: "faithful",
      bytes,
    });
    if (!imported.ok || imported.html === undefined) {
      throw new Error(imported.error ?? "The DOCX body could not be read.");
    }
    const converted = htmlToMarkdown(imported.html);
    state.sourceFormat = "md";
    sourceText.value = converted.markdown;
    state.warnings = [...imported.warnings, ...converted.warnings];
  } else {
    state.sourceFormat = format;
    sourceText.value = await readTextFile(file);
  }
  await renderInputPreview();
  updateStats(state.sourceFormat === "md" ? sourceText.value : "", state.warnings);
  setDiagnostic(state.warnings.join(" ") || translate("ready"), state.warnings.length > 0);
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
  $("structureStats").textContent = `${stats.headings} headings · ${stats.lists} list items · ${stats.tables} tables`;
  $("warningStats").textContent = String(warnings.length);
}

async function renderMarkdown(markdown: string): Promise<void> {
  const html = await markedParser.parse(markdown);
  const safeHtml = sanitizeDocumentHtml(html);
  const detached = document.createElement("div");
  detached.innerHTML = safeHtml;
  detached.querySelectorAll<HTMLAnchorElement>("a[href]").forEach((anchor) => {
    anchor.target = "_blank";
    anchor.rel = "noreferrer noopener";
  });
  preview.replaceChildren(...detached.childNodes);
}

async function renderInputPreview(): Promise<void> {
  const value = sourceText.value;
  if (state.sourceFormat === "txt") {
    const plain = document.createElement("pre");
    plain.className = "plain-text-preview";
    plain.textContent = value;
    preview.replaceChildren(plain);
  } else {
    await renderMarkdown(value);
  }
}

async function showResult(text: string, format: TargetFormat, warnings: string[], blob: Blob | null = null): Promise<void> {
  state.resultText = text;
  state.resultFormat = format;
  state.resultBlob = blob;
  state.warnings = warnings;
  resultText.value = text;
  copyButton.disabled = format === "docx";
  copyButton.title = format === "docx" ? "Copy is available for text formats." : "";
  if (format === "txt") {
    const plain = document.createElement("pre");
    plain.className = "plain-text-preview";
    plain.textContent = text;
    preview.replaceChildren(plain);
  } else {
    await renderMarkdown(format === "docx" ? sourceText.value : text);
  }
  updateStats(format === "docx" ? sourceText.value : text, warnings);
  setActivePane("result");
}

function currentMode(): ConversionMode {
  const preset = ($("preset") as HTMLSelectElement).value;
  if (preset === "agent-ready" || preset === "smart") return preset;
  return "faithful";
}

async function run(): Promise<void> {
  const source = sourceText.value;
  if (!source.trim()) {
    setDiagnostic(translate("emptyInput"), true);
    return;
  }
  runButton.disabled = true;
  setDiagnostic(translate("loading"));
  try {
    const warnings = [...state.warnings];
    if (state.mode === "clean") {
      if (/\$\$?[\s\S]+?\$\$?/.test(source)) {
        warnings.push("Browser cleaning does not parse or render LaTeX or OMML formulas.");
      }
      const cleaned = cleanText(source);
      await showResult(cleaned, "txt", warnings);
      setDiagnostic(`${translate("cleanNotice")} ${warnings.join(" ")}`.trim(), true);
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
    if (!converted.ok) throw new Error(converted.error ?? "The document could not be converted.");
    const allWarnings = [...warnings, ...converted.warnings];
    if (target === "docx") {
      if (!converted.blob) throw new Error("DOCX output was not generated.");
      await showResult(source, "docx", allWarnings, converted.blob);
      setDiagnostic(`${translate("docxReady")} ${allWarnings.join(" ")}`.trim(), allWarnings.length > 0);
    } else {
      const output = converted.text ?? "";
      await showResult(output, target, allWarnings);
      setDiagnostic(allWarnings.join(" ") || translate("ready"), allWarnings.length > 0);
    }
  } catch (error) {
    setDiagnostic(error instanceof Error ? error.message : String(error), true);
  } finally {
    runButton.disabled = false;
  }
}

function downloadResult(): void {
  if (!state.resultFormat) return;
  const extension = state.resultFormat;
  const blob = state.resultBlob ?? new Blob([state.resultText], {
    type: extension === "md" ? "text/markdown;charset=utf-8" : "text/plain;charset=utf-8",
  });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = `${(state.sourceName || "document").replace(/\.[^.]+$/, "")}-converted.${extension}`;
  document.body.append(link);
  link.click();
  link.remove();
  window.setTimeout(() => URL.revokeObjectURL(link.href), 1000);
}

function setMode(mode: WorkspaceMode): void {
  state.mode = mode;
  document.body.classList.toggle("mode-convert", mode === "convert");
  document.querySelectorAll<HTMLButtonElement>(".mode-tab").forEach((tab) => {
    const active = tab.dataset.mode === mode;
    tab.classList.toggle("active", active);
    tab.setAttribute("aria-pressed", String(active));
  });
  applyLanguage();
}

function setResultTab(tab: HTMLButtonElement): void {
  document.querySelectorAll<HTMLButtonElement>(".result-tab").forEach((button) => {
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
  if (file) void importFile(file).catch((error: unknown) => {
    setDiagnostic(error instanceof Error ? error.message : String(error), true);
  });
});

$("pasteButton").addEventListener("click", async () => {
  try {
    sourceText.value = await navigator.clipboard.readText();
    state.sourceFormat = "txt";
    state.sourceName = "Pasted text";
    $("sourceName").textContent = state.sourceName;
    $("sourceMeta").textContent = `${sourceText.value.length.toLocaleString()} ${state.language === "zh" ? "字符" : "characters"}`;
    $("sourceFormat").textContent = state.sourceFormat.toUpperCase();
    await renderInputPreview();
    setDiagnostic(translate("ready"));
  } catch {
    setDiagnostic("Clipboard access was denied. Paste directly into the source pane.", true);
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
  sourceText.focus();
});
runButton.addEventListener("click", () => void run());
copyButton.addEventListener("click", async () => {
  if (state.resultFormat === "docx") return;
  try {
    await navigator.clipboard.writeText(state.resultText);
    setDiagnostic(translate("copied"));
  } catch {
    setDiagnostic("Clipboard access was denied.", true);
  }
});
$("downloadButton").addEventListener("click", downloadResult);
const themePreference = $("themePreference") as HTMLSelectElement;
const systemTheme = window.matchMedia("(prefers-color-scheme: dark)");
function applyTheme(): void {
  document.documentElement.dataset.theme = themePreference.value === "system"
    ? (systemTheme.matches ? "dark" : "light")
    : themePreference.value;
}
themePreference.addEventListener("change", () => {
  applyTheme();
  try { localStorage.setItem("cleantext-theme", themePreference.value); } catch { /* Storage can be disabled. */ }
});
systemTheme.addEventListener("change", applyTheme);
languageSelector.addEventListener("change", () => {
  state.language = languageSelector.value === "zh" ? "zh" : "en";
  applyLanguage();
});
document.querySelectorAll<HTMLButtonElement>(".mode-tab").forEach((tab) => {
  tab.addEventListener("click", () => setMode(tab.dataset.mode === "convert" ? "convert" : "clean"));
});
document.querySelectorAll<HTMLButtonElement>(".result-tab").forEach((tab) => {
  tab.addEventListener("click", () => setResultTab(tab));
});
document.querySelectorAll<HTMLButtonElement>(".pane-tab").forEach((tab) => {
  tab.addEventListener("click", () => setActivePane(tab.dataset.pane === "result" ? "result" : "source"));
});
sourceText.addEventListener("input", () => {
  state.resultFormat = null;
  state.resultBlob = null;
  copyButton.disabled = true;
  $("sourceMeta").textContent = `${sourceText.value.length.toLocaleString()} ${state.language === "zh" ? "字符" : "characters"}`;
  $("sourceFormat").textContent = state.sourceFormat.toUpperCase();
});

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
  if (file) void importFile(file).catch((error: unknown) => {
    setDiagnostic(error instanceof Error ? error.message : String(error), true);
  });
});

try {
  const savedTheme = localStorage.getItem("cleantext-theme");
  if (savedTheme === "dark" || savedTheme === "light" || savedTheme === "system") themePreference.value = savedTheme;
} catch { /* Storage can be disabled. */ }
applyTheme();
copyButton.disabled = true;
applyLanguage();

const sidebarToggle = $("sidebarToggle");
const compactWorkspace = matchMedia("(max-width: 760px)");
let desktopSidebarExpanded = true;
try { desktopSidebarExpanded = localStorage.getItem("cleantext-sidebar") !== "collapsed"; } catch { /* Storage is optional. */ }
function setSidebar(expanded: boolean): void {
  document.body.classList.toggle("sidebar-expanded", expanded);
  sidebarToggle.setAttribute("aria-expanded", String(expanded));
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
