import { Channel, invoke, isTauri } from "@tauri-apps/api/core";
import { listen, type UnlistenFn } from "@tauri-apps/api/event";
import { readText, writeText } from "@tauri-apps/plugin-clipboard-manager";
import type { IntelligenceAdapter } from "./intelligence-contract";
import {
  type ConversionMode,
  type ConversionRequest,
  type ConversionResponse,
  type SourceFormat,
  type TargetFormat,
} from "./conversion";

export interface CleanOptions {
  removeMarkdown: boolean;
  removeEmoji: boolean;
  cleanInstructionalLabels: boolean;
  preserveMath: boolean;
}

export interface ImportedDocument {
  name: string;
  format: SourceFormat;
  text: string;
  warnings: string[];
}

export interface ConvertedDocument {
  format: TargetFormat;
  text: string;
  warnings: string[];
  blob?: Blob;
}

export type ProductSection = "clean" | "convert" | "ai" | "prompts" | "settings";
export interface DocumentSelection {
  id: string;
  name: string;
  file?: File;
}

type OnProgress = (percent: number) => void;

export interface PlatformAdapter {
  readonly kind: "web" | "desktop";
  readonly supportsLegacyDoc: boolean;
  readonly usesPythonEngine: boolean;
  readonly intelligence?: IntelligenceAdapter;
  readClipboardText(): Promise<string>;
  writeClipboardText(text: string): Promise<void>;
  clean(text: string, options: CleanOptions, signal?: AbortSignal, progress?: OnProgress): Promise<string>;
  pickDocuments?(multiple: boolean, filterLabel: string): Promise<DocumentSelection[]>;
  listenForDocumentDrops?(receive: (files: DocumentSelection[]) => void): Promise<UnlistenFn>;
  releaseDocument?(id: string): void;
  importDocument(selection: DocumentSelection, progress?: OnProgress, signal?: AbortSignal): Promise<ImportedDocument>;
  convert(
    text: string,
    sourceFormat: SourceFormat,
    targetFormat: TargetFormat,
    mode: ConversionMode,
    signal?: AbortSignal,
    progress?: OnProgress,
  ): Promise<ConvertedDocument>;
  saveDocument(text: string, format: TargetFormat, preparedBlob?: Blob): Promise<boolean>;
}

export function webDocumentSelections(files: Iterable<File>): DocumentSelection[] {
  return Array.from(files, (file) => ({ id: crypto.randomUUID(), name: file.name, file }));
}

let nextWorkerRequest = 0;

function runBrowserWorker<T>(worker: Worker, payload: unknown, signal?: AbortSignal, transfer: Transferable[] = []): Promise<T> {
  return new Promise((resolve, reject) => {
    const timeout = window.setTimeout(() => fail(new Error("engine_timeout")), 120_000);
    const finish = (): void => {
      window.clearTimeout(timeout);
      worker.terminate();
      signal?.removeEventListener("abort", cancel);
    };
    const fail = (reason: unknown): void => {
      finish();
      reject(reason);
    };
    const cancel = (): void => fail(new DOMException("Cancelled", "AbortError"));
    if (signal?.aborted) return cancel();
    signal?.addEventListener("abort", cancel, { once: true });
    worker.onmessage = (event: MessageEvent<T>) => {
      finish();
      resolve(event.data);
    };
    worker.onerror = worker.onmessageerror = () => fail(new Error("engine_failure"));
    try {
      worker.postMessage(payload, transfer);
    } catch (cause) {
      fail(cause);
    }
  });
}

async function browserConversion(request: Omit<ConversionRequest, "id">, signal?: AbortSignal): Promise<ConversionResponse> {
  signal?.throwIfAborted();
  const worker = new Worker(new URL("./worker.ts", import.meta.url), { type: "module" });
  const payload = { ...request, id: ++nextWorkerRequest } satisfies ConversionRequest;
  const response = await runBrowserWorker<ConversionResponse>(worker, payload, signal, request.bytes ? [request.bytes] : []);
  if (response.id !== payload.id || !response.ok) throw new Error(response.error || "engine_failure");
  return response;
}

function sourceFormat(fileName: string): SourceFormat {
  const extension = fileName.split(".").pop()?.toLowerCase();
  if (extension === "md" || extension === "markdown") return "md";
  if (extension === "txt") return "txt";
  if (extension === "docx") return "docx";
  if (extension === "doc") return "doc";
  throw new Error("Choose a Markdown, TXT, DOCX, or DOC document.");
}

function downloadInBrowser(text: string, format: TargetFormat): void {
  const blob = new Blob([text], { type: "text/plain;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = `cleantext-result.${format}`;
  link.click();
  URL.revokeObjectURL(url);
}

const browserAdapter: PlatformAdapter = {
  kind: "web",
  supportsLegacyDoc: false,
  usesPythonEngine: false,
  readClipboardText() {
    return navigator.clipboard.readText();
  },
  writeClipboardText(text) {
    return navigator.clipboard.writeText(text);
  },
  async clean(text, options, signal) {
    signal?.throwIfAborted();
    const worker = new Worker(new URL("./clean-worker.ts", import.meta.url), { type: "module" });
    return runBrowserWorker<string>(worker, { text, options }, signal);
  },
  async importDocument({ file }, _progress, signal) {
    signal?.throwIfAborted();
    if (!file) throw new Error("file_access");
    if (file.size > 20 * 1024 * 1024) throw new Error("resource_limit");
    const format = sourceFormat(file.name);
    if (format === "doc") throw new Error("legacy_doc");
    if (format === "docx") {
      const response = await browserConversion({
        action: "import",
        sourceFormat: format,
        targetFormat: "md",
        mode: "faithful",
        bytes: await file.arrayBuffer(),
      }, signal);
      const { htmlToMarkdown } = await import("./document-html");
      signal?.throwIfAborted();
      const converted = htmlToMarkdown(response.html ?? "");
      return { name: file.name, format, text: converted.markdown, warnings: [...response.warnings, ...converted.warnings] };
    }
    const bytes = await file.arrayBuffer();
    signal?.throwIfAborted();
    let text: string;
    try {
      text = new TextDecoder("utf-8", { fatal: true }).decode(bytes);
    } catch {
      text = new TextDecoder().decode(bytes);
      return { name: file.name, format, text, warnings: ["invalid_utf8"] };
    }
    return { name: file.name, format, text, warnings: [] };
  },
  async convert(text, from, to, mode, signal) {
    const response = await browserConversion({ action: "convert", sourceFormat: from, targetFormat: to, mode, text }, signal);
    return { format: to, text: response.text ?? text, warnings: response.warnings, blob: response.blob };
  },
  async saveDocument(text, format, preparedBlob) {
    if (format === "docx") {
      const blob = preparedBlob ?? (await browserConversion({
        action: "convert", sourceFormat: "md", targetFormat: "docx", mode: "faithful", text,
      })).blob;
      if (!blob) throw new Error("engine_failure");
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = "cleantext-result.docx";
      link.click();
      URL.revokeObjectURL(url);
      return true;
    }
    downloadInBrowser(text, format);
    return true;
  },
};

async function requestDesktopTask<T>(
  operation: "clean" | "convert",
  payload: object,
  signal?: AbortSignal,
  progress?: OnProgress,
): Promise<T> {
  signal?.throwIfAborted();
  const requestId = crypto.randomUUID();
  const channel = progressChannel(progress, signal);
  const cancel = (): void => {
    void invoke("cancel_request", { cancellationId: requestId }).catch(() => undefined);
  };
  signal?.addEventListener("abort", cancel, { once: true });
  try {
    const result = await invoke<T>("engine_request", {
      request: { protocolVersion: 1, requestId, cancellationId: requestId, operation, payload },
      progress: channel,
    });
    signal?.throwIfAborted();
    return result;
  } finally {
    signal?.removeEventListener("abort", cancel);
  }
}

function progressChannel(progress?: OnProgress, signal?: AbortSignal): Channel<{ percent: number }> {
  return new Channel(({ percent }) => {
    if (!signal?.aborted && Number.isFinite(percent)) progress?.(percent);
  });
}

const desktopAdapter: PlatformAdapter = {
  kind: "desktop",
  supportsLegacyDoc: true,
  usesPythonEngine: true,
  async readClipboardText() {
    try {
      return await readText();
    } catch (error) {
      console.warn("Tauri clipboard read failed", String(error));
      throw error;
    }
  },
  async writeClipboardText(text) {
    try {
      await writeText(text);
    } catch (error) {
      console.warn("Tauri clipboard write failed", String(error));
      throw error;
    }
  },
  async clean(text, options, signal, progress) {
    const result = await requestDesktopTask<{ text: string }>("clean", {
      text,
      options: {
        remove_markdown: options.removeMarkdown,
        remove_emoji: options.removeEmoji,
        clean_instructional_labels: options.cleanInstructionalLabels,
        protect_math: options.preserveMath,
      },
    }, signal, progress);
    return result.text;
  },
  pickDocuments(multiple, filterLabel) {
    return invoke<DocumentSelection[]>("pick_documents", { multiple, filterLabel });
  },
  listenForDocumentDrops(receive) {
    return listen<DocumentSelection[]>("cleantext-document-drop", ({ payload }) => receive(payload));
  },
  releaseDocument(id) {
    void invoke("release_document", { id }).catch(() => undefined);
  },
  importDocument({ id }, progress) {
    return invoke<ImportedDocument>("import_document", { id, progress: progressChannel(progress) });
  },
  convert(text, from, to, mode, signal, progress) {
    return requestDesktopTask<ConvertedDocument>("convert", { text, sourceFormat: from, targetFormat: to, mode }, signal, progress);
  },
  async saveDocument(text, format) {
    return await invoke<boolean | null>("export_document", { text, format }) === true;
  },
};

export function createPlatformAdapter(): PlatformAdapter {
  return isTauri() ? desktopAdapter : browserAdapter;
}
