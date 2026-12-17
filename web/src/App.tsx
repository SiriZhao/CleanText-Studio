import * as Dialog from "@radix-ui/react-dialog";
import * as Tabs from "@radix-ui/react-tabs";
import { invoke, isTauri } from "@tauri-apps/api/core";
import { AnimatePresence, motion, useReducedMotion } from "motion/react";
import {
  AlignLeft,
  ArrowDownToLine,
  ArrowLeftRight,
  Bell,
  Check,
  Coffee,
  Copy,
  FilePlus2,
  FileText,
  Blocks,
  PenLine,
  LoaderCircle,
  Moon,
  PanelLeftClose,
  PanelLeftOpen,
  RefreshCw,
  Settings2,
  Sun,
  SunMoon,
  X,
} from "lucide-react";
import { lazy, Suspense, useCallback, useDeferredValue, useEffect, useMemo, useRef, useState } from "react";
import appIcon from "../../assets/icon.svg";
import { sponsorConfiguration } from "./sponsors";
import { applyDesignTokens, type DesignTheme } from "./design-system";
import {
  englishCatalog,
  loadLocale,
  resolveLocale,
  translate,
  type LocalePreference,
  type TranslationCatalog,
} from "./i18n-catalog";
import {
  checkForUpdates,
  checkForWebBuildUpdate,
  RELEASES_PAGE,
  remindAboutReleaseLater,
  skipRelease,
  type UpdateChannel,
  type UpdateResult,
  type DesktopPackageTarget,
} from "./updates";
import { createPlatformAdapter, webDocumentSelections, type CleanOptions, type DocumentSelection, type ProductSection } from "./platform";
import { DocumentQueue, type QueueEntry } from "./document-queue";
import { localizeWarning } from "./document-warnings";
import SourceEditor, { type SourceEditorHandle } from "./product/SourceEditor";
import { editorDefaults, editorVariables, type EditorSettings } from "./product/editor-settings";
import { useModelCatalog } from "./product/use-model-catalog";
import ResizableSeparator from "./product/ResizableSeparator";
import { usePersisted } from "./product/persistence";
import { localeNames } from "./i18n-catalog";
import "./product/product.css";

const WritingWorkspace = lazy(() => import("./product/WritingWorkspace"));
const PromptStudio = lazy(() => import("./product/PromptStudio"));
const SettingsWorkspace = lazy(() => import("./product/SettingsWorkspace"));
const loadMarkdownPreview = () => import("./product/MarkdownPreview");
const MarkdownPreview = lazy(loadMarkdownPreview);


type ThemePreference = "system" | "light" | "dark";
type ConversionMode = "faithful" | "smart" | "agent-ready";
type UpdateViewState = "idle" | "checking" | "result";
const APP_VERSION = __APP_VERSION__;

const DEFAULT_OPTIONS: CleanOptions = {
  removeMarkdown: true,
  removeEmoji: true,
  cleanInstructionalLabels: false,
  preserveMath: true,
};

function taskErrorKey(cause: unknown, fallback: string): string {
  const detail = typeof cause === "string" ? cause : cause instanceof Error ? cause.message : "";
  switch (detail.split(":")[0]) {
    case "legacy_doc": return "conversion.web_legacy_doc";
    case "structure_input_limit":
    case "structure_grid_limit": return "product.error.resource_limit";
    case "resource_limit": return "workspace.resource_limit";
    case "file_write_failed": return "workspace.export_failed";
    case "engine_timeout": return "workspace.task_timeout";
    default: return fallback;
  }
}

function readStored<T>(key: string, fallback: T): T {
  try {
    const value = localStorage.getItem(key);
    return value === null ? fallback : (JSON.parse(value) as T);
  } catch {
    return fallback;
  }
}

function readRawStorage(key: string): string | null {
  try {
    return localStorage.getItem(key);
  } catch {
    return null;
  }
}

function writeStored<T>(key: string, value: T): void {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch {
    // Workspace preferences remain active for the current window.
  }
}

function readThemePreference(): ThemePreference {
  try {
    const value = localStorage.getItem("cleantext-theme");
    if (value === "light" || value === "dark") return value;
  } catch {
    // System preference is used when storage is unavailable.
  }
  return "system";
}

function readLocalePreference(): LocalePreference {
  try {
    const value = localStorage.getItem("cleantext-language");
    if (value === "system" || (value !== null && value in localeNames)) return value as LocalePreference;
  } catch {
    // Follow the browser language when storage is unavailable.
  }
  return "system";
}

function openExternal(url: string): void {
  if (!url.startsWith("https://")) return;
  if (isTauri()) {
    void invoke("open_external", { url });
    return;
  }
  window.open(url, "_blank", "noopener,noreferrer");
}

function Button({
  children,
  onClick,
  disabled = false,
  variant = "secondary",
  className = "",
  type = "button",
}: {
  children: React.ReactNode;
  onClick?: () => void;
  disabled?: boolean;
  variant?: "primary" | "secondary" | "quiet";
  className?: string;
  type?: "button" | "submit";
}) {
  return (
    <button
      className={`button button-${variant} ${className}`.trim()}
      type={type}
      onClick={onClick}
      disabled={disabled}
    >
      {children}
    </button>
  );
}

function IconButton({
  children,
  label,
  onClick,
  active = false,
  badge = false,
}: {
  children: React.ReactNode;
  label: string;
  onClick: () => void;
  active?: boolean;
  badge?: boolean;
}) {
  return (
    <button
      className={`icon-button${active ? " is-active" : ""}`}
      type="button"
      aria-label={label}
      title={label}
      onClick={onClick}
    >
      {children}
      {badge && <span className="icon-badge" aria-hidden="true" />}
    </button>
  );
}

function EmptyState({ title, detail, icon }: { title: string; detail: string; icon: React.ReactNode }) {
  return (
    <div className="empty-state" role="status">
      <span className="empty-icon" aria-hidden="true">{icon}</span>
      <strong>{title}</strong>
      <span>{detail}</span>
    </div>
  );
}

export default function App() {
  const platform = useMemo(() => createPlatformAdapter(), []);
  const reducedMotion = useReducedMotion();
  const [theme, setTheme] = useState<ThemePreference>(readThemePreference);
  const [systemDark, setSystemDark] = useState(() => matchMedia("(prefers-color-scheme: dark)").matches);
  const [languagePreference, setLanguagePreference] = useState<LocalePreference>(readLocalePreference);
  const locale = useMemo(() => resolveLocale(languagePreference), [languagePreference]);
  const [messages, setMessages] = useState<TranslationCatalog>(englishCatalog);
  const t = useCallback(
    (key: string, values?: Record<string, string | number>) => translate(key, values, messages),
    [locale, messages],
  );
  const [editor, setEditor] = usePersisted<EditorSettings>("cleantext-settings-v1", {
    ...editorDefaults, split: Math.max(30, Math.min(70, Number(readStored("cleantext-editor-split", 50)) || 50)),
  });
  const [section, setSection] = useState<ProductSection>(editor.startup);
  const [sampleLocale, setSampleLocale] = useState<LocalePreference>("system");
  const [incoming, setIncoming] = useState<{ text: string; name: string; id: string }>();
  const consumeIncoming = useCallback(() => setIncoming(undefined), []);
  const [catalogRequested, setCatalogRequested] = useState(false);
  const modelCatalog = useModelCatalog(platform.kind === "desktop" && catalogRequested);
  useEffect(() => {
    if (["ai", "prompts", "settings"].includes(section)) setCatalogRequested(true);
  }, [section]);
  const [savedDraft, saveDraft, draftStorageError] = usePersisted("cleantext-editor-draft", "");

  const [sidebarCollapsed, setSidebarCollapsed] = useState(() => readStored("cleantext-sidebar-collapsed", false));
  const [inspectorOpen, setInspectorOpen] = useState(() => readStored("cleantext-inspector-open", false));
  const [source, setSource] = useState(editor.restoreDraft ? savedDraft : "");
  const [result, setResult] = useState("");
  const [resultBlob, setResultBlob] = useState<Blob | null>(null);
  const [sourceName, setSourceName] = useState("");
  const [sourceFormat, setSourceFormat] = useState<"md" | "txt">("md");
  const [targetFormat, setTargetFormat] = useState<"md" | "txt" | "docx">(editor.exportFormat);
  const [conversionMode, setConversionMode] = useState<ConversionMode>("faithful");
  const [options, setOptions] = useState<CleanOptions>(DEFAULT_OPTIONS);
  const [busy, setBusy] = useState(false);
  const [progress, setProgress] = useState<number>();
  const [taskLabel, setTaskLabel] = useState("");
  const [queue, setQueue] = useState<QueueEntry[]>([]);
  const [activeDocument, setActiveDocument] = useState<string>();
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [warnings, setWarnings] = useState<string[]>([]);
  const visibleWarnings = useMemo(() => warnings.map((warning) =>
    warning === "invalid_utf8" ? t("workspace.invalid_utf8") : localizeWarning(warning, locale)), [warnings, locale, t]);
  const [split, setSplit] = useState(editor.split);
  useEffect(() => { setSplit(editor.split); }, [editor.split]);
  useEffect(() => {
    if (editor.autoSave && source.length <= 500_000) saveDraft(source);
  }, [editor.autoSave, source, saveDraft]);
  useEffect(() => { setTargetFormat(editor.exportFormat); }, [editor.exportFormat]);
  const [mobilePane, setMobilePane] = useState<"source" | "result">("source");
  const [isMobile, setIsMobile] = useState(() => matchMedia("(max-width: 760px)").matches);
  const [supportOpen, setSupportOpen] = useState(false);
  const [updateOpen, setUpdateOpen] = useState(false);
  const [updateState, setUpdateState] = useState<UpdateViewState>("idle");
  const [webBuildAvailable, setWebBuildAvailable] = useState(false);
  const [webBuildDismissed, setWebBuildDismissed] = useState(false);
  const [updateResult, setUpdateResult] = useState<UpdateResult>();
  const [updateChannel, setUpdateChannel] = useState<UpdateChannel>(() => readStored("cleantext-update-channel", "stable"));
  const legacyPreferences = useRef({
    theme: !readRawStorage("cleantext-theme"),
    language: !readRawStorage("cleantext-language"),
    automaticUpdates: readRawStorage("cleantext-auto-updates") === null,
  });
  const [automaticUpdates, setAutomaticUpdates] = useState(() => readStored("cleantext-auto-updates", true));
  const [settingsTab, setSettingsTab] = useState("appearance");
  const [notification, setNotification] = useState("");
  const fileInput = useRef<HTMLInputElement>(null);
  const sourcePane = useRef<SourceEditorHandle | null>(null);
  const abortController = useRef<AbortController | null>(null);
  const documentDrafts = useRef(new Map<string, string>());
  const openSelection = useRef<(files: DocumentSelection[], conversion: boolean) => void>(() => undefined);
  const pendingImport = useRef(false);
  const updateController = useRef<AbortController | null>(null);
  const packageTarget = useMemo(() => platform.kind === "desktop"
    ? invoke<DesktopPackageTarget>("desktop_package_target").catch(() => undefined)
    : Promise.resolve(undefined), [platform]);
  const notificationTimer = useRef<number | undefined>(undefined);

  const resolvedTheme = theme === "system" ? (systemDark ? "dark" : "light") : theme;
  const cleanAvailable = source.trim().length > 0 && !busy;
  const sectionTitle = t({
    clean: "workspace.cleanup",
    convert: "workspace.conversion",
    ai: "product.writing.title",
    prompts: "product.prompt.title",
    settings: "product.settings.title",
  }[section]);

  useEffect(() => {
    if (platform.kind !== "desktop" || readRawStorage("cleantext-legacy-preferences-v1")) return;
    const available = legacyPreferences.current;
    if (!Object.values(available).some(Boolean)) return;
    let alive = true;
    const timer = window.setTimeout(async () => {
      try {
        const { readLegacyPreferences } = await import("./product/legacy-preferences");
        const values = await readLegacyPreferences();
        if (!alive) return;
        if (available.theme && values.theme) setTheme(values.theme);
        if (available.language && values.language) setLanguagePreference(values.language);
        if (available.automaticUpdates && typeof values.automaticUpdates === "boolean") {
          setAutomaticUpdates(values.automaticUpdates);
          writeStored("cleantext-auto-updates", values.automaticUpdates);
        }
        writeStored("cleantext-legacy-preferences-v1", true);
      } catch { /* The current profile continues with its preferences. */ }
    }, 600);
    return () => { alive = false; window.clearTimeout(timer); };
  }, [platform.kind]);

  useEffect(() => {
    let active = true;
    void loadLocale(locale).then((catalog) => {
      if (active) setMessages(catalog);
    });
    return () => {
      active = false;
    };
  }, [locale]);

  useEffect(() => {
    document.documentElement.lang = locale.replace("_", "-");
    document.documentElement.dir = locale === "ar" ? "rtl" : "ltr";
    document.documentElement.dataset.theme = resolvedTheme;
    applyDesignTokens(resolvedTheme as DesignTheme);
    try {
      localStorage.setItem("cleantext-theme", theme);
    } catch {
      // Theme remains active for the current window without storage.
    }
  }, [locale, resolvedTheme, theme]);

  useEffect(() => {
    const preference = matchMedia("(prefers-color-scheme: dark)");
    const update = (): void => setSystemDark(preference.matches);
    preference.addEventListener("change", update);
    return () => preference.removeEventListener("change", update);
  }, []);

  useEffect(() => {
    const query = matchMedia("(max-width: 760px)");
    const resize = (): void => setIsMobile(query.matches);
    query.addEventListener("change", resize);
    return () => query.removeEventListener("change", resize);
  }, []);

  useEffect(() => {
    try {
      localStorage.setItem("cleantext-language", languagePreference);
    } catch {
      // Language selection remains active for the current window.
    }
  }, [languagePreference]);

  useEffect(() => {
    writeStored("cleantext-sidebar-collapsed", sidebarCollapsed);
  }, [sidebarCollapsed]);

  useEffect(() => {
    writeStored("cleantext-inspector-open", inspectorOpen);
  }, [inspectorOpen]);

  useEffect(() => {
    writeStored("cleantext-editor-split", split);
  }, [split]);

  useEffect(() => {
    if (!platform.listenForDocumentDrops) return;
    let active = true;
    const unlisten = platform.listenForDocumentDrops((files) => {
      if (active) openSelection.current(files, files.length > 1);
    }).catch(() => undefined);
    return () => {
      active = false;
      void unlisten.then((stop) => stop?.());
    };
  }, [platform]);


  useEffect(() => {
    if (!automaticUpdates || platform.kind !== "desktop") return;
    let active = true;
    const controller = new AbortController();
    const timer = window.setTimeout(async () => {
      if (updateController.current) return;
      updateController.current = controller;
      setUpdateState("checking");
      const outcome = await checkForUpdates(APP_VERSION, updateChannel, { signal: controller.signal, platform: await packageTarget });
      if (updateController.current === controller) {
        updateController.current = null;
      } else {
        return;
      }
      if (active) {
        setUpdateState("result");
        setUpdateResult(outcome);
        if (outcome.status === "available") setNotification(t("update.available_accessible", { version: outcome.release?.version ?? "" }));
      }
    }, 1200);
    return () => {
      active = false;
      window.clearTimeout(timer);
      controller.abort();
      if (updateController.current === controller) {
        updateController.current = null;
        setUpdateState("idle");
      }
    };
  }, [automaticUpdates, packageTarget, platform.kind, t, updateChannel]);

  useEffect(() => {
    if (platform.kind !== "web") return;
    let active = true;
    const controller = new AbortController();
    const check = async (): Promise<void> => {
      const available = await checkForWebBuildUpdate(APP_VERSION, __BUILD_ID__, controller.signal);
      if (active && available && !webBuildDismissed) setWebBuildAvailable(true);
    };
    const refreshOnFocus = (): void => {
      if (!document.hidden) void check();
    };
    void check();
    const interval = window.setInterval(() => void check(), 5 * 60 * 1000);
    document.addEventListener("visibilitychange", refreshOnFocus);
    return () => {
      active = false;
      controller.abort();
      window.clearInterval(interval);
      document.removeEventListener("visibilitychange", refreshOnFocus);
    };
  }, [platform.kind, webBuildDismissed]);

  useEffect(() => {
    if (!notification) return;
    notificationTimer.current = window.setTimeout(() => setNotification(""), 4500);
    return () => window.clearTimeout(notificationTimer.current);
  }, [notification]);

  useEffect(() => () => {
    abortController.current?.abort();
    updateController.current?.abort();
  }, []);

  const clearResult = (): void => {
    setResult("");
    setResultBlob(null);
    setWarnings([]);
    setError("");
    setNotice("");
  };

  const updateSource = (text: string): void => {
    if (abortController.current) stopCurrentTask();
    if (activeDocument) documentDrafts.current.set(activeDocument, text);
    setSource(text);
    clearResult();
  };

  const stopCurrentTask = (): void => {
    if (!abortController.current) return;
    abortController.current.abort();
    abortController.current = null;
    setBusy(false);
    setProgress(undefined);
  };

  const runClean = async (): Promise<void> => {
    if (busy || !source.trim()) return;
    stopCurrentTask();
    const controller = new AbortController();
    abortController.current = controller;
    setBusy(true);
    setTaskLabel("status.cleaning");
    setProgress(undefined);
    setError("");
    setNotice("");
    setWarnings([]);
    try {
      if (editor.preview) void loadMarkdownPreview().catch(() => undefined);
      const cleaned = await platform.clean(source, options, controller.signal, setProgress);
      if (controller.signal.aborted) return;
      setResult(cleaned);
      setResultBlob(null);
      // Adding missing table separators can increase the result length.
      // A net delta cannot tell how many symbols or line breaks were removed.
      let characters = 0;
      for (const _character of cleaned) characters += 1;
      setNotice(t("workspace.result") + " · " + t("workspace.characters", {
        count: new Intl.NumberFormat(locale.replace("_", "-")).format(characters),
      }));
      setMobilePane("result");
    } catch (cause) {
      if (!controller.signal.aborted && !(cause instanceof DOMException && cause.name === "AbortError")) {
        setError(t(taskErrorKey(cause, "workspace.clean_failed")));
      }
    } finally {
      if (abortController.current === controller) {
        abortController.current = null;
        setBusy(false);
      }
    }
  };

  const convertDocument = async (): Promise<void> => {
    if (busy) return;
    if (!source.trim()) {
      setError(t("workspace.empty_source"));
      return;
    }
    stopCurrentTask();
    const controller = new AbortController();
    abortController.current = controller;
    setBusy(true);
    setTaskLabel("workspace.converting");
    setProgress(undefined);
    setError("");
    setNotice("");
    setWarnings([]);
    try {
      const converted = await platform.convert(source, sourceFormat, targetFormat, conversionMode, controller.signal, setProgress);
      if (controller.signal.aborted) return;
      setResult(converted.text);
      setResultBlob(converted.blob ?? null);
      setWarnings(converted.warnings);
      if (activeDocument) setQueue((entries) => entries.map((entry) => entry.id === activeDocument
        ? { ...entry, status: "converted" } : entry));
      setNotice(t("conversion.converted"));
      setMobilePane("result");
    } catch (cause) {
      if (!controller.signal.aborted && !(cause instanceof DOMException && cause.name === "AbortError")) {
        setError(t(taskErrorKey(cause, "workspace.convert_failed")));
        if (activeDocument) setQueue((entries) => entries.map((entry) => entry.id === activeDocument
          ? { ...entry, status: "error" } : entry));
      }
    } finally {
      if (abortController.current === controller) {
        abortController.current = null;
        setBusy(false);
      }
    }
  };

  const importDocument = async (selection: DocumentSelection, inQueue: boolean): Promise<void> => {
    if (pendingImport.current) {
      if (!inQueue) platform.releaseDocument?.(selection.id);
      return;
    }
    stopCurrentTask();
    const controller = platform.kind === "web" ? new AbortController() : null;
    abortController.current = controller;
    pendingImport.current = true;
    setBusy(true);
    setTaskLabel("workspace.importing");
    setProgress(undefined);
    setError("");
    setNotice("");
    try {
      const imported = await platform.importDocument(selection, setProgress, controller?.signal);
      if (controller?.signal.aborted) return;
      setActiveDocument(inQueue ? selection.id : undefined);
      setSource(documentDrafts.current.get(selection.id) ?? imported.text);
      setSourceName(imported.name);
      setSourceFormat(imported.format === "txt" ? "txt" : "md");
      setWarnings(imported.warnings);
      setResult("");
      setResultBlob(null);
      setNotice(imported.warnings.length ? t("conversion.importWarning") : t("status.ready"));
      setMobilePane("source");
      if (inQueue) setQueue((entries) => entries.map((entry) => entry.id === selection.id
        ? { ...entry, status: "ready", format: imported.format } : entry));
    } catch (cause) {
      if (controller?.signal.aborted) return;
      setError(t(taskErrorKey(cause, "status.file_open_failed")));
      if (inQueue) setQueue((entries) => entries.map((entry) => entry.id === selection.id
        ? { ...entry, status: "error" } : entry));
    } finally {
      pendingImport.current = false;
      if (!inQueue) platform.releaseDocument?.(selection.id);
      if (abortController.current === controller) {
        abortController.current = null;
        setBusy(false);
        setProgress(undefined);
      }
    }
  };

  const addDocuments = (selections: DocumentSelection[], conversion: boolean): void => {
    if (!selections.length) return;
    if (!conversion && section === "clean") {
      selections.slice(1).forEach(({ id }) => platform.releaseDocument?.(id));
      void importDocument(selections[0], false);
      return;
    }
    const accepted = selections.slice(0, Math.max(0, 100 - queue.length));
    selections.slice(accepted.length).forEach(({ id }) => platform.releaseDocument?.(id));
    setQueue((entries) => [...entries, ...accepted.map((selection): QueueEntry => ({ ...selection, status: "queued" }))].slice(0, 100));
    setSection("convert");
    if (!source && !busy && accepted[0]) void importDocument(accepted[0], true);
  };
  openSelection.current = addDocuments;

  const removeDocument = (id: string): void => {
    setQueue((entries) => entries.filter((entry) => entry.id !== id));
    platform.releaseDocument?.(id);
    documentDrafts.current.delete(id);
    if (id === activeDocument) setActiveDocument(undefined);
  };

  const loadSample = async (): Promise<void> => {
    const { sampleDocument } = await import("./product/sample-document");
    if (abortController.current) stopCurrentTask();
    setActiveDocument(undefined);
    setSourceName("");
    setSourceFormat("md");
    setOptions((current) => ({ ...current, removeMarkdown: false, removeEmoji: true, preserveMath: true }));
    setSource(sampleDocument(sampleLocale === "system" ? locale : sampleLocale));
    setMobilePane("source");
    clearResult();
  };

  const saveResult = async (format: "md" | "txt" | "docx"): Promise<void> => {
    if (busy || !result) return;
    const controller = platform.kind === "web" && format === "docx" && !resultBlob ? new AbortController() : null;
    try {
      let blob = resultBlob ?? undefined;
      if (controller) {
        abortController.current = controller;
        setBusy(true);
        setTaskLabel("workspace.converting");
        setProgress(undefined);
        const word = await platform.convert(result, "md", "docx", "faithful", controller.signal);
        if (controller.signal.aborted) return;
        if (!word.blob) throw new Error("engine_failure");
        blob = word.blob;
        setResultBlob(blob);
        setWarnings((current) => Array.from(new Set([...current, ...word.warnings])));
      }
      if (await platform.saveDocument(result, format, blob)) setNotice(t("workspace.exported"));
    } catch (cause) {
      if (!controller?.signal.aborted) setError(t(taskErrorKey(cause, "workspace.export_failed")));
    } finally {
      if (controller && abortController.current === controller) {
        abortController.current = null;
        setBusy(false);
      }
    }
  };

  const copyResult = async (): Promise<void> => {
    if (!result) return;
    try {
      await platform.writeClipboardText(result);
      setNotice(t("status.copy_ok"));
    } catch {
      setError(t("clipboardFailed"));
    }
  };

  const pasteText = async (): Promise<void> => {
    try {
      const text = await platform.readClipboardText();
      updateSource(source + text);
      sourcePane.current?.focus();
    } catch {
      setError(t("clipboardFailed"));
    }
  };

  const onDrop = (event: React.DragEvent): void => {
    if (!event.dataTransfer.types.includes("Files")) return;
    event.preventDefault();
    const files = webDocumentSelections(event.dataTransfer.files);
    addDocuments(files, section === "convert" || files.length > 1);
  };

  const openFile = (): void => {
    if (busy) return;
    if (!platform.pickDocuments) {
      fileInput.current?.click();
      return;
    }
    void platform.pickDocuments(section === "convert", t("conversion.open"))
      .then((files) => addDocuments(files, section === "convert"))
      .catch(() => setError(t("status.file_open_failed")));
  };

  const updateTheme = (value: ThemePreference): void => { legacyPreferences.current.theme = false; setTheme(value); };

  const checkUpdates = async (force = true): Promise<void> => {
    updateController.current?.abort();
    const controller = new AbortController();
    updateController.current = controller;
    setUpdateState("checking");
    const outcome = await checkForUpdates(APP_VERSION, updateChannel, { force, signal: controller.signal, platform: await packageTarget });
    if (updateController.current !== controller) return;
    updateController.current = null;
    setUpdateResult(outcome);
    setUpdateState("result");
    if (outcome.status === "available") {
      setNotification(t("update.available_accessible", { version: outcome.release?.version ?? "" }));
    }
  };

  const changeUpdateChannel = (channel: UpdateChannel): void => {
    updateController.current?.abort();
    updateController.current = null;
    setUpdateChannel(channel);
    setUpdateState("idle");
    setUpdateResult(undefined);
    setNotification("");
    writeStored("cleantext-update-channel", channel);
  };

  const changeAutomaticUpdates = (enabled: boolean): void => {
    legacyPreferences.current.automaticUpdates = false;
    setAutomaticUpdates(enabled);
    writeStored("cleantext-auto-updates", enabled);
  };

  const skipUpdate = (): void => {
    if (!updateResult?.release) return;
    skipRelease(updateResult.release.version);
    setUpdateResult({ ...updateResult, status: "skipped" });
    setNotification("");
  };

  const remindLater = (): void => {
    if (!updateResult?.release) return;
    remindAboutReleaseLater(updateResult.release.version);
    setUpdateResult({ ...updateResult, status: "snoozed" });
    setNotification("");
  };

  const handleCopy = (): void => void copyResult();
  const goTo = (next: ProductSection): void => {
    setSection(next);
    setError("");
  };

  const openModels = () => { setSettingsTab("ai"); goTo("settings"); };
  const transferToWriting = (text: string) => {
    if (!text) return;
    setIncoming({ text, name: sourceName, id: crypto.randomUUID() });
    goTo("ai");
  };
  const transferToConverter = (text: string, name: string) => {
    if (!text) return;
    setActiveDocument(undefined);
    setSourceName(name);
    setSourceFormat("md");
    updateSource(text);
    setMobilePane("source");
    goTo("convert");
  };
  const modelProps = { models: modelCatalog.catalog?.models ?? [], model: modelCatalog.model, setModel: modelCatalog.select, openModels };
  const statsSource = useDeferredValue(source);
  const [sourceCharacters, sourceWords, sourceLines] = useMemo(() => {
    const format = new Intl.NumberFormat(locale.replace("_", "-"));
    let characters = 0;
    let words = 0;
    let lines = statsSource ? 1 : 0;
    let previousWasWhitespace = true;
    const whitespace = /\s/u;
    for (const character of statsSource) {
      characters += 1;
      if (character === "\n") lines += 1;
      const isWhitespace = whitespace.test(character);
      if (!isWhitespace && previousWasWhitespace) words += 1;
      previousWasWhitespace = isWhitespace;
    }
    return [
      format.format(characters),
      format.format(words),
      format.format(lines),
    ];
  }, [locale, statsSource]);
  const isNewUpdate = updateResult?.status === "available";
  const hasEditorStatus = section === "ai" || section === "prompts";
  const runtimeDetails = <>
    <span className="runtime-kind">{platform.kind === "desktop" ? t("workspace.python_engine") : t("workspace.web")}</span>
    <span className="status-version" dir="ltr">v{APP_VERSION}</span>
  </>;

  return (
    <div className={`app-frame${sidebarCollapsed ? " sidebar-collapsed" : ""}`} data-testid="app-frame">
      <aside className="sidebar" aria-label={t("workspace.title")}>
        <div className="sidebar-brand">
          <img src={appIcon} alt="" width="30" height="30" />
          {!sidebarCollapsed && <span>CleanText <strong>Studio</strong></span>}
          <IconButton
            label={sidebarCollapsed ? t("workspace.expand") : t("workspace.collapse")}
            onClick={() => {
              const nextCollapsed = !sidebarCollapsed;
              writeStored("cleantext-sidebar-collapsed", nextCollapsed);
              setSidebarCollapsed(nextCollapsed);
            }}
          >
            {sidebarCollapsed ? <PanelLeftOpen size={17} /> : <PanelLeftClose size={17} />}
          </IconButton>
        </div>
        <div className="sidebar-section-label">{!sidebarCollapsed && t("workspace.title")}</div>
        <nav className="primary-nav" aria-label={t("workspace.title")}>
          <NavButton active={section === "clean"} collapsed={sidebarCollapsed} label={t("workspace.cleanup")} onClick={() => goTo("clean")}><AlignLeft size={17} /></NavButton>
          <NavButton active={section === "convert"} collapsed={sidebarCollapsed} label={t("workspace.conversion")} onClick={() => goTo("convert")}><ArrowLeftRight size={17} /></NavButton>
          <NavButton active={section === "ai"} collapsed={sidebarCollapsed} label={t("product.writing.title")} onClick={() => goTo("ai")}><PenLine size={17} /></NavButton>
          <NavButton active={section === "prompts"} collapsed={sidebarCollapsed} label={t("product.prompt.title")} onClick={() => goTo("prompts")}><Blocks size={17} /></NavButton>
        </nav>
        <div className="sidebar-spacer" />
        <nav className="sidebar-bottom" aria-label={t("product.settings.title")}>
          <NavButton active={section === "settings"} collapsed={sidebarCollapsed} label={t("product.settings.title")} onClick={() => goTo("settings")}><Settings2 size={17} /></NavButton>
        </nav>
        {!sidebarCollapsed && <div className="sidebar-footnote">{t("workspace.local")}</div>}
      </aside>

      <main className="main-column">
        <header className="topbar">
          <div className="topbar-context">
            {hasEditorStatus ? runtimeDetails : <span className="topbar-current">{sectionTitle}</span>}
          </div>
          <div className="topbar-actions">
            {platform.kind === "desktop" && <span className="runtime-label"><span className="runtime-dot" />{t("workspace.local")}</span>}
            <IconButton label={t("sponsor.open")} onClick={() => setSupportOpen(true)}><Coffee size={17} /></IconButton>
            <IconButton label={t("update.open")} badge={Boolean(isNewUpdate)} onClick={() => setUpdateOpen(true)}><Bell size={17} /></IconButton>
            <div className="theme-switcher" role="group" aria-label={t("settings.theme")}>
              <button type="button" className={theme === "system" ? "selected" : ""} aria-pressed={theme === "system"} onClick={() => updateTheme("system")} title={t("theme.system")} aria-label={t("theme.system")}><SunMoon size={15} /></button>
              <button type="button" className={theme === "light" ? "selected" : ""} aria-pressed={theme === "light"} onClick={() => updateTheme("light")} title={t("theme.light")} aria-label={t("theme.light")}><Sun size={15} /></button>
              <button type="button" className={theme === "dark" ? "selected" : ""} aria-pressed={theme === "dark"} onClick={() => updateTheme("dark")} title={t("theme.dark")} aria-label={t("theme.dark")}><Moon size={15} /></button>
            </div>
          </div>
        </header>

        <section className="workspace-content" aria-label={sectionTitle} style={editorVariables(editor)}
          onDragOver={(event) => { if ((section === "clean" || section === "convert") && event.dataTransfer.types.includes("Files")) event.preventDefault(); }}
          onDrop={platform.kind === "web" && (section === "clean" || section === "convert") ? onDrop : undefined}>
          {webBuildAvailable && (
            <div className="web-build-notification" role="status">
              <span>{source.trim() ? t("web_build.export_before_refresh") : t("web_build.available")}</span>
              {!source.trim() && <Button variant="quiet" onClick={() => window.location.reload()}>{t("web_build.refresh")}</Button>}
              <IconButton label={t("dialog.close")} onClick={() => { setWebBuildDismissed(true); setWebBuildAvailable(false); }}><X size={15} /></IconButton>
            </div>
          )}
          {section === "clean" && (
            <Workspace
              mode="clean"
              t={t}
              editor={editor}
              sampleLocale={sampleLocale}
              setSampleLocale={setSampleLocale}
              transferToWriting={transferToWriting}
              isMobile={isMobile || editor.layout === "focus"}
              mobilePane={mobilePane}
              setMobilePane={setMobilePane}
              source={source}
              result={result}
              sourceName={sourceName}
              sourceFormat={sourceFormat}
              setSourceFormat={setSourceFormat}
              sourcePane={sourcePane}
              sourceCharacters={sourceCharacters}
              sourceWords={sourceWords}
              sourceLines={sourceLines}
              options={options}
              setOptions={setOptions}
              inspectorOpen={inspectorOpen}
              setInspectorOpen={setInspectorOpen}
              split={split}
              setSplit={setSplit}
              updateSource={updateSource}
              cleanAvailable={cleanAvailable}
              busy={busy}
              taskLabel={taskLabel}
              canCancel={Boolean(abortController.current)}
              progress={progress}
              runClean={() => void runClean()}
              stopTask={stopCurrentTask}
              openFile={openFile}
              pasteText={() => void pasteText()}
              loadSample={() => void loadSample()}
              copyResult={handleCopy}
              saveResult={(format) => void saveResult(format)}
              error={error}
              notice={notice}
              warnings={visibleWarnings}
            />
          )}

          {section === "convert" && (
            <Workspace
              mode="convert"
              t={t}
              editor={editor}
              sampleLocale={sampleLocale}
              setSampleLocale={setSampleLocale}
              transferToWriting={transferToWriting}
              isMobile={isMobile || editor.layout === "focus"}
              mobilePane={mobilePane}
              setMobilePane={setMobilePane}
              source={source}
              result={result}
              sourceName={sourceName}
              sourceFormat={sourceFormat}
              setSourceFormat={setSourceFormat}
              sourcePane={sourcePane}
              sourceCharacters={sourceCharacters}
              sourceWords={sourceWords}
              sourceLines={sourceLines}
              options={options}
              setOptions={setOptions}
              inspectorOpen={inspectorOpen}
              setInspectorOpen={setInspectorOpen}
              split={split}
              setSplit={setSplit}
              updateSource={updateSource}
              cleanAvailable={cleanAvailable}
              busy={busy}
              taskLabel={taskLabel}
              canCancel={Boolean(abortController.current)}
              progress={progress}
              queue={<DocumentQueue entries={queue} activeId={activeDocument} busy={busy} open={openFile}
                select={(selection) => void importDocument(selection, true)} remove={removeDocument} t={t} />}
              runClean={() => void convertDocument()}
              stopTask={stopCurrentTask}
              openFile={openFile}
              pasteText={() => void pasteText()}
              loadSample={() => void loadSample()}
              copyResult={handleCopy}
              saveResult={(format) => void saveResult(format)}
              error={error}
              notice={notice}
              warnings={visibleWarnings}
              targetFormat={targetFormat}
              setTargetFormat={(format) => { clearResult(); setTargetFormat(format); }}
              conversionMode={conversionMode}
              setConversionMode={(mode) => { clearResult(); setConversionMode(mode); }}
            />
          )}

          <Suspense fallback={<p className="product-loading" role="status">{t("product.loading")}</p>}>
            {section === "ai" && <WritingWorkspace t={t} locale={locale} platform={platform} {...modelProps}
              incoming={incoming} consumeIncoming={consumeIncoming} transfer={transferToConverter} autoSave={editor.autoSave} />}
            {section === "prompts" && <PromptStudio t={t} locale={locale} platform={platform} {...modelProps}
              refreshModels={modelCatalog.refresh} localBackend={modelCatalog.catalog?.runtime.backend} />}
            {section === "settings" && <SettingsWorkspace
              t={t} tab={settingsTab} setTab={setSettingsTab} platform={platform}
              theme={theme} setTheme={updateTheme} language={languagePreference} setLanguage={(value) => {
                legacyPreferences.current.language = false;
                setLanguagePreference(value);
              }}
              editor={{ ...editor, split }} setEditor={setEditor} version={APP_VERSION} channel={updateChannel} setChannel={changeUpdateChannel}
              autoUpdates={automaticUpdates} setAutoUpdates={changeAutomaticUpdates} checkUpdates={() => void checkUpdates(true)}
              lastChecked={readRawStorage("cleantext-update-last-success")}
              onSponsor={() => setSupportOpen(true)} openExternal={openExternal}
              catalog={modelCatalog.catalog} setCatalog={modelCatalog.setCatalog} model={modelCatalog.model} selectModel={modelCatalog.select}
              catalogError={modelCatalog.error} catalogLoading={modelCatalog.loading} refresh={() => void modelCatalog.refresh()}
            />}
          </Suspense>
        </section>

        {!hasEditorStatus && <footer className="statusbar" aria-live="polite">
          <span className={`status-indicator${busy ? " status-busy" : ""}`} aria-hidden="true" />
          <span>{error || notice || (busy ? t(taskLabel) : t("status.ready"))}</span>
          {draftStorageError && <span className="status-warning">{t("product.storage.failed")}</span>}
          {warnings.length > 0 && <span className="status-warning">{t("warnings", { n: warnings.length })}</span>}
          <span className="status-spacer" />
          {runtimeDetails}
        </footer>}
      </main>

      {(section === "clean" || section === "convert") && (
        <input
          ref={fileInput}
          className="visually-hidden"
          type="file"
          accept=".md,.markdown,.txt,.docx"
          multiple={section === "convert"}
          tabIndex={-1}
          aria-label={t("conversion.open")}
          onChange={(event) => {
            addDocuments(webDocumentSelections(event.target.files ?? []), section === "convert");
            event.target.value = "";
          }}
        />
      )}

      <SupportDialog open={supportOpen} onOpenChange={setSupportOpen} t={t} />
      <UpdateDialogView
        open={updateOpen}
        onOpenChange={setUpdateOpen}
        state={updateState}
        result={updateResult}
        channel={updateChannel}
        check={() => void checkUpdates(true)}
        cancel={() => updateController.current?.abort()}
        download={() => updateResult?.recommendedAsset && openExternal(updateResult.recommendedAsset.url)}
        openRelease={() => openExternal(updateResult?.release?.url ?? RELEASES_PAGE)}
        openChecksum={() => updateResult?.checksumAsset && openExternal(updateResult.checksumAsset.url)}
        skip={skipUpdate}
        later={remindLater}
        t={t}
      />
      <AnimatePresence>
        {notification && (
          <motion.div
            className="toast-notification"
            role="status"
            initial={reducedMotion ? false : { opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 6 }}
            transition={{ duration: reducedMotion ? 0 : 0.16 }}
          >
            <span>{notification}</span>
            <button type="button" onClick={() => { setNotification(""); setUpdateOpen(true); }}>{t("update.open")}</button>
            <IconButton label={t("dialog.close")} onClick={() => setNotification("")}><X size={15} /></IconButton>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

function NavButton({
  active,
  collapsed,
  label,
  onClick,
  children,
}: {
  active: boolean;
  collapsed: boolean;
  label: string;
  onClick: () => void;
  children: React.ReactNode;
}) {
  return (
    <button
      type="button"
      className={`nav-item${active ? " active" : ""}`}
      onClick={onClick}
      aria-current={active ? "page" : undefined}
      aria-label={label}
      title={label}
    >
      <span className="nav-icon" aria-hidden="true">{children}</span>
      {!collapsed && <span className="nav-label">{label}</span>}
    </button>
  );
}

interface WorkspaceProps {
  mode: "clean" | "convert";
  t: (key: string, values?: Record<string, string | number>) => string;
  isMobile: boolean;
  mobilePane: "source" | "result";
  setMobilePane: (pane: "source" | "result") => void;
  editor: EditorSettings;
  sampleLocale: LocalePreference;
  setSampleLocale: (value: LocalePreference) => void;
  transferToWriting: (text: string) => void;
  source: string;
  result: string;
  sourceName: string;
  sourceFormat: "md" | "txt";
  setSourceFormat: (format: "md" | "txt") => void;
  sourcePane: React.RefObject<SourceEditorHandle | null>;
  sourceCharacters: string;
  sourceWords: string;
  sourceLines: string;
  options: CleanOptions;
  setOptions: React.Dispatch<React.SetStateAction<CleanOptions>>;
  inspectorOpen: boolean;
  setInspectorOpen: React.Dispatch<React.SetStateAction<boolean>>;
  split: number;
  setSplit: React.Dispatch<React.SetStateAction<number>>;
  updateSource: (text: string) => void;
  cleanAvailable: boolean;
  busy: boolean;
  canCancel: boolean;
  taskLabel: string;
  progress?: number;
  queue?: React.ReactNode;
  runClean: () => void;
  stopTask: () => void;
  openFile: () => void;
  pasteText: () => void;
  loadSample: () => void;
  copyResult: () => void;
  saveResult: (format: "md" | "txt" | "docx") => void;
  error: string;
  notice: string;
  warnings: string[];
  targetFormat?: "md" | "txt" | "docx";
  setTargetFormat?: (format: "md" | "txt" | "docx") => void;
  conversionMode?: ConversionMode;
  setConversionMode?: (mode: ConversionMode) => void;
}

function Workspace(props: WorkspaceProps) {
  const {
    mode, t, editor, sampleLocale, setSampleLocale, transferToWriting, isMobile, mobilePane, setMobilePane, source, result, sourceName, sourceFormat,
    sourcePane, sourceCharacters, sourceWords, sourceLines, inspectorOpen, setInspectorOpen,
    split, updateSource, cleanAvailable, busy, runClean, stopTask,
    openFile, pasteText, loadSample, copyResult, saveResult, error, warnings, options,
    targetFormat = "md", setTargetFormat, conversionMode = "faithful", setConversionMode,
  } = props;
  const [exportMenuOpen, setExportMenuOpen] = useState(false);
  const readable = useReducedMotion();
  const title = mode === "clean" ? t("workspace.cleanup") : t("workspace.conversion");
  const [resultView, setResultView] = useState<"preview" | "source">(editor.preview ? "preview" : "source");
  useEffect(() => setResultView(editor.preview ? "preview" : "source"), [editor.preview]);

  useEffect(() => {
    if (!editor.shortcuts) return;
    const handleKey = (event: KeyboardEvent): void => {
      const modifier = event.ctrlKey || event.metaKey;
      if (modifier && event.key.toLowerCase() === "enter") {
        event.preventDefault();
        if (busy) stopTask();
        else if (cleanAvailable) runClean();
      }
      if (modifier && event.key.toLowerCase() === "o") {
        event.preventDefault();
        openFile();
      }
    };
    window.addEventListener("keydown", handleKey);
    return () => window.removeEventListener("keydown", handleKey);
  }, [busy, cleanAvailable, editor.shortcuts, openFile, runClean, stopTask]);

  const changeOption = (key: keyof CleanOptions): void => {
    props.setOptions((current) => ({ ...current, [key]: !current[key] }));
  };

  return (
    <div className={`workspace-page ${mode === "convert" ? "is-conversion" : ""}`}>
      <div className="page-toolbar">
        <div className="workspace-heading">
          <h1>{title}</h1>
          <span className="workspace-caption">{mode === "clean" ? t("workspace.ai_privacy") : t("conversion.local")}</span>
        </div>
        <div className="toolbar-controls">
          <Button disabled={busy} onClick={openFile}><FilePlus2 size={16} />{t("conversion.open")}</Button>
          <Button disabled={busy} onClick={loadSample}><FileText size={16} />{t("workspace.example")}</Button>
          {mode === "convert" && (
            <>
              <label className="toolbar-select">
                <span>{t("conversion.target")}</span>
                <select disabled={busy} value={targetFormat} onChange={(event) => setTargetFormat?.(event.target.value as "md" | "txt" | "docx")}>
                  <option value="md">Markdown</option><option value="txt">TXT</option><option value="docx">DOCX</option>
                </select>
              </label>
              <label className="toolbar-select mode-select">
                <span>{t("conversion.preset")}</span>
                <select disabled={busy} value={conversionMode} onChange={(event) => setConversionMode?.(event.target.value as ConversionMode)}>
                  <option value="faithful">{t("conversion.faithful")}</option>
                  <option value="agent-ready">{t("conversion.agent")}</option>
                  <option value="smart">{t("conversion.smart")}</option>
                </select>
              </label>
            </>
          )}
          {mode === "clean" && (
            <Button variant="quiet" onClick={pasteText}>{t("action.paste")}</Button>
          )}
          <Button variant="primary" disabled={!cleanAvailable} onClick={runClean}>
            {busy ? <LoaderCircle size={15} className="spin-icon" /> : <Check size={15} />}
            {busy ? t(props.taskLabel) : mode === "clean" ? t("workspace.clean_text") : t("conversion.convert")}
          </Button>
          {props.canCancel && <Button onClick={stopTask}>{t("dialog.cancel")}</Button>}
          {mode === "clean" && <IconButton label={t("workspace.rules")} active={inspectorOpen} onClick={() => setInspectorOpen((value) => !value)}><Settings2 size={17} /></IconButton>}
        </div>
      </div>

      {props.queue}
      {busy && <progress className="operation-progress" max={100} value={props.progress} aria-label={t(props.taskLabel)} />}

      {isMobile && (
        <Tabs.Root className="mobile-pane-tabs" value={mobilePane} onValueChange={(value) => setMobilePane(value as "source" | "result")}>
          <Tabs.List aria-label={t("workspace.title")}>
            <Tabs.Trigger value="source">{t("workspace.source")}</Tabs.Trigger>
            <Tabs.Trigger value="result">{t("workspace.result")}</Tabs.Trigger>
          </Tabs.List>
        </Tabs.Root>
      )}

      <div className={`editor-layout${inspectorOpen && mode === "clean" ? " inspector-visible" : ""}`} style={{ "--source-split": `${split}%` } as React.CSSProperties}>
        <section className={`editor-panel source-panel${isMobile && mobilePane !== "source" ? " mobile-hidden" : ""}`} aria-labelledby="source-title">
          <div className="panel-toolbar">
            <div className="panel-heading">
              <span className="panel-overline">{t("workspace.source")}</span>
              <h2 id="source-title">{sourceName || t("file.untitled")}</h2>
            </div>
            <div className="panel-heading-actions">
              <span className="format-chip">{sourceFormat.toUpperCase()}</span>
              <span className="editable-state">{t("workspace.editable")}</span>
            </div>
          </div>
          <div className="document-editor-wrap">
            <SourceEditor
              ref={sourcePane}
              value={source}
              label={t("workspace.source")}
              placeholderText={t("conversion.placeholder")}
              wrap={editor.wrap}
              showLineNumbers={editor.lineNumbers}
              readOnly={busy && !props.canCancel}
              onChange={updateSource}
            />
          </div>
          <div className="panel-footer" id="source-stats">
            <span>{sourceCharacters} {t("workspace.characters", { count: "" }).trim()}</span>
            <span>{sourceWords} {t("workspace.words")}</span>
            <span>{sourceLines} {t("workspace.lines")}</span>
          </div>
        </section>

        {!isMobile && (
          <ResizableSeparator label={t("workspace.resize_panes")} value={split} onChange={props.setSplit} />
        )}

        <section className={`editor-panel result-panel${isMobile && mobilePane !== "result" ? " mobile-hidden" : ""}`} aria-labelledby="result-title">
          <div className="panel-toolbar">
            <div className="panel-heading">
              <span className="panel-overline">{t("workspace.result")}</span>
              <h2 id="result-title">{t("workspace.document_preview")}</h2>
            </div>
            <div className="panel-heading-actions result-actions">
              <button type="button" className="button button-quiet" disabled={!result} onClick={() => setResultView(resultView === "preview" ? "source" : "preview")}>
                {t(resultView === "preview" ? "product.preview.source" : "product.preview.rendered")}</button>
              <button type="button" className="button button-quiet" disabled={!result && !source} onClick={() => {
                const selected = sourcePane.current?.getSelectedText() ?? "";
                transferToWriting(selected || result || source);
              }}>{t("product.writing.title")}</button>
              <IconButton label={t("action.copy")} onClick={copyResult}><Copy size={16} /></IconButton>
              <div className="export-menu-wrap">
                <IconButton label={t("action.export_txt")} active={exportMenuOpen} onClick={() => setExportMenuOpen((value) => !value)}><ArrowDownToLine size={16} /></IconButton>
                {exportMenuOpen && (
                  <div className="export-menu" role="group" aria-label={t("workspace.export")}>
                    <button type="button" onClick={() => { saveResult(editor.exportFormat); setExportMenuOpen(false); }}>{t("product.settings.defaultFormat")} · {editor.exportFormat.toUpperCase()}</button>
                    <button type="button" onClick={() => { saveResult("md"); setExportMenuOpen(false); }}>Markdown</button>
                    <button type="button" onClick={() => { saveResult("txt"); setExportMenuOpen(false); }}>TXT</button>
                    <button type="button" onClick={() => { saveResult("docx"); setExportMenuOpen(false); }}>DOCX</button>
                  </div>
                )}
              </div>
            </div>
          </div>
          {result ? (
            <div id="result-preview" className="result-preview" data-testid="result-preview" role="region" aria-labelledby="result-title">
              {resultView === "preview" ? <Suspense fallback={<p role="status">{t("product.loading")}</p>}>
                <MarkdownPreview text={result} limitMessage={t("product.preview.large")}
                  resourceMessage={t("product.error.resource_limit")} failureMessage={t("dialog.processing_failed")} />
              </Suspense> : <pre className="document-source" dir="auto">{result}</pre>}
            </div>
          ) : (
            <EmptyState
              title={t("workspace.empty_result")}
              detail={t("workspace.empty_result_hint")}
              icon={busy ? <LoaderCircle size={20} className="spin-icon" /> : <AlignLeft size={20} />}
            />
          )}
          <div className="panel-footer result-footer">
            {!result && <span>{t("status.not_cleaned")}</span>}
            {error && <span className="inline-error" role="alert">{error}</span>}
            {warnings.length > 0 && (
              <details className="warning-count">
                <summary>{t("warnings", { n: warnings.length })}</summary>
                <ul>{warnings.map((warning, index) => <li key={index}><bdi>{warning}</bdi></li>)}</ul>
              </details>
            )}
            {props.notice && !error && !result && <span className="result-notice">{props.notice}</span>}
          </div>
        </section>

        <AnimatePresence>
          {inspectorOpen && mode === "clean" && (
            <motion.aside
              className="inspector-panel"
              initial={readable ? false : { opacity: 0, x: 8 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: 8 }}
              transition={{ duration: readable ? 0 : 0.14 }}
              aria-label={t("workspace.processing_rules")}
            >
              <div className="inspector-heading">
                <div><span className="panel-overline">{t("workspace.configuration")}</span><h2>{t("workspace.processing_rules")}</h2></div>
                <IconButton label={t("dialog.close")} onClick={() => props.setInspectorOpen(false)}><X size={16} /></IconButton>
              </div>
              <div className="rule-section">
                <h3>{t("workspace.text_cleanup")}</h3>
                <RuleToggle label={t("option.remove_markdown")} checked={options.removeMarkdown} onChange={() => changeOption("removeMarkdown")} />
                {props.mode === "clean" && <RuleToggle label={t("option.remove_emoji")} checked={options.removeEmoji} onChange={() => changeOption("removeEmoji")} />}
                <RuleToggle label={t("option.instructional")} checked={options.cleanInstructionalLabels} onChange={() => changeOption("cleanInstructionalLabels")} />
                <RuleToggle label={t("option.protect_math")} checked={options.preserveMath} onChange={() => changeOption("preserveMath")} />
              </div>
              <div className="rule-section inspector-note">
                <h3>{t("workspace.local")}</h3>
                <p>{t("workspace.ai_privacy")}</p>
              </div>
              <div className="inspector-spacer" />
              <div className="inspector-foot">{platformText(t, props.mode === "clean" ? "clean" : "convert")}</div>
            </motion.aside>
          )}
        </AnimatePresence>
      </div>
      <div className="workspace-shortcuts">
        {editor.shortcuts && <><kbd>Ctrl</kbd><span>+</span><kbd>Enter</kbd><span>{t("workspace.run_shortcut")}</span></>}
        <label className="sample-language">{t("product.sample.language")}
          <select value={sampleLocale} onChange={(event) => setSampleLocale(event.target.value as LocalePreference)}>
            {Object.entries(localeNames).map(([value, label]) => <option key={value} value={value}>{value === "system" ? t("settings.interface_language") : label}</option>)}
          </select>
        </label>
      </div>
    </div>
  );
}

function RuleToggle({ label, checked, onChange }: { label: string; checked: boolean; onChange: () => void }) {
  const [title, ...description] = label.split("\n");
  return (
    <label className="rule-toggle">
      <input type="checkbox" checked={checked} onChange={onChange} />
      <span className="toggle-track" aria-hidden="true" />
      <span>{title}{description.length > 0 && <small>{description.join(" ")}</small>}</span>
    </label>
  );
}

function platformText(t: (key: string) => string, mode: "clean" | "convert"): string {
  return mode === "clean" ? t("workspace.local") : t("conversion.local");
}

function SupportDialog({ open, onOpenChange, t }: { open: boolean; onOpenChange: (open: boolean) => void; t: (key: string) => string }) {
  return (
    <Dialog.Root open={open} onOpenChange={onOpenChange}>
      <Dialog.Portal>
        <Dialog.Overlay className="dialog-overlay support-overlay" />
        <Dialog.Content className="support-dialog" aria-describedby="support-message">
          <div className="dialog-heading">
            <div className="about-brand"><img src={appIcon} width="34" height="34" alt="" /><div><Dialog.Title>{t("sponsor.title")}</Dialog.Title><span>CleanText Studio</span></div></div>
            <Dialog.Close className="icon-button" aria-label={t("dialog.close")}><X size={16} /></Dialog.Close>
          </div>
          <Dialog.Description id="support-message" className="support-message">{t("sponsor.message")}</Dialog.Description>
          <div className="payment-options">
            {sponsorConfiguration.payment.map((channel) => (
              <article key={channel.id}><img src={channel.image} alt={t(`sponsor.${channel.id}`)} /><span>{t(`sponsor.${channel.id}`)}</span></article>
            ))}
          </div>
          <div className="support-links">
            <Button onClick={() => openExternal(sponsorConfiguration.repository)}>{t("sponsor.star")}</Button>
            {sponsorConfiguration.external.map(({ id, url }) => (
              <Button key={id} onClick={() => openExternal(url)}>{t("sponsor." + id)}</Button>
            ))}
          </div>
          <p className="voluntary-copy">{t("sponsor.voluntary")}</p>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}

function UpdateDialogView({
  open,
  onOpenChange,
  state,
  result,
  channel,
  check,
  cancel,
  download,
  openRelease,
  openChecksum,
  skip,
  later,
  t,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  state: UpdateViewState;
  result?: UpdateResult;
  channel: UpdateChannel;
  check: () => void;
  cancel: () => void;
  download: () => void;
  openRelease: () => void;
  openChecksum: () => void;
  skip: () => void;
  later: () => void;
  t: (key: string, values?: Record<string, string | number>) => string;
}) {
  const statusKey = result ? `update.${result.status.replaceAll("-", "_")}` : "update.ready";
  const showChoices = result?.status === "available" || result?.status === "skipped" || result?.status === "snoozed";
  const published = result?.release?.publishedAt && Number.isFinite(Date.parse(result.release.publishedAt))
    ? new Intl.DateTimeFormat(document.documentElement.lang, { dateStyle: "long" }).format(new Date(result.release.publishedAt))
    : "";
  return (
    <Dialog.Root open={open} onOpenChange={onOpenChange}>
      <Dialog.Portal>
        <Dialog.Overlay className="dialog-overlay" />
        <Dialog.Content className="update-dialog" aria-describedby="update-status">
          <div className="dialog-heading"><div><Dialog.Title>{t("update.title")}</Dialog.Title><span className="panel-overline">{channel === "stable" ? t("update.channel.stable") : t("update.channel.beta")}</span></div><Dialog.Close className="icon-button" aria-label={t("dialog.close")}><X size={16} /></Dialog.Close></div>
          <div className={`update-status-card status-${result?.status ?? "idle"}`} id="update-status" role="status">
            {state === "checking" ? <LoaderCircle size={17} className="spin-icon" /> : <span className="status-indicator" />}
            <span>{t(state === "checking" ? "update.checking" : statusKey)}</span>
          </div>
          {state !== "checking" && result?.release && (
            <>
              <div className="update-version-row"><div><span>{t("update.current_version")}</span><strong>v{result.currentVersion}</strong></div><span className="version-arrow">→</span><div><span>{t("update.latest_version")}</span><strong>v{result.release.version}</strong></div></div>
              {published && <div className="update-release-date">{t("update.published", { date: published })}</div>}
              <section className="release-notes"><h3>{t("update.notes")}</h3><pre>{result.release.notes || t("update.no_notes")}</pre></section>
              <p className="package-hint">{result.recommendedAsset ? t("update.package", { name: result.recommendedAsset.name }) : t("update.no_package")}</p>
            </>
          )}
          <div className="dialog-actions update-actions">
            {state === "checking" ? <Button onClick={cancel}>{t("dialog.cancel")}</Button> : <Button onClick={check}><RefreshCw size={15} />{t("update.check")}</Button>}
            {state !== "checking" && result?.release && <Button onClick={openRelease}>{t("update.release")}</Button>}
            {state !== "checking" && showChoices && result?.recommendedAsset && <Button variant="primary" onClick={download}><ArrowDownToLine size={15} />{t("update.download")}</Button>}
            {state !== "checking" && showChoices && result?.checksumAsset && <Button onClick={openChecksum}>{t("update.checksum")}</Button>}
          </div>
          {state !== "checking" && result?.status === "available" && <div className="dialog-actions update-preferences"><Button variant="quiet" onClick={later}>{t("update.later")}</Button><Button variant="quiet" onClick={skip}>{t("update.skip")}</Button></div>}
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
