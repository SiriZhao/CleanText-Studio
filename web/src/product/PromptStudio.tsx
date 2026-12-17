import { useWorkspaceData } from "./workspace-storage";
import { lazy, Suspense, useDeferredValue, useEffect, useMemo, useRef, useState } from "react";
import * as Dialog from "@radix-ui/react-dialog";
import { Archive, Blocks, Check, Copy, Ellipsis, FilePlus2, FolderOpen, History, ListChecks, Maximize2, Minimize2, PanelLeft, Save, Search,
  Share, Sparkles, Star, X } from "lucide-react";
import PromptStart from "./PromptStart";
import WorkspaceMenu from "./WorkspaceMenu";
import { parseDocument } from "yaml";
import type { PlatformAdapter } from "../platform";
import { generate, errorKey, nativeIntelligence, type NativeModel } from "./native-intelligence";
import { downloadFile, readProductData, sensitiveText, usePersisted, type Translate } from "./persistence";
import { ExportCenter, SectionEditor, VariablesEditor, WorkflowEditor } from "./PromptTools";
import { AttachmentEditor } from "./AttachmentEditor";
import { policyFields, policyGuidance, policyPresets } from "./prompt-policy";
import { projectFields, updateProjectField } from "./project-context";
import { fromTemplate, officialTemplates, templateText } from "./prompt-templates";
import { applyReviewFix, assetKinds, assetSubset, assemble, attachmentSelection, compactPrompt, compareSnapshotFields, editSource, emptyStore, inspect, mergeStores, newAsset, parseStore, recordRevision,
  requiredEvidence, restoreRevision, reviewFindings, searchAssets, sectionKinds, snapshot, sourceText, storeText,
  type AssetKind, type Attachment, type Section, type Snapshot, type StudioAsset, type StudioStore } from "./studio-domain";
import { adaptPrompt, targetProfile, targetProfiles } from "./studio-export";
import type { checkAssertions } from "./assertion-rules";
import { evaluateAssertions } from "./evaluate-assertions";
import { estimateTokens, writingDiff } from "./writing-tools";
import "./prompt-studio.css";

const PromptEditor = lazy(() => import("./PromptEditor").then(({ PromptEditor }) => ({ default: PromptEditor })));
const MarkdownPreview = lazy(() => import("./MarkdownPreview"));
const panes = ["structured", "source", "preview"];
const extraPanels = ["diff", "test", "workflow", "logs"];
const inspectors = ["config", "context", "variables", "policy", "analysis"];
const guidance: Record<string, string> = {
  generate: "Create a complete instruction for the described objective and context.",
  optimize: "Improve ordering, efficiency, specificity and verification.",
  review: "Identify ambiguities, conflicts, missing boundaries and actionable corrections. Return a JSON array using severity (warning or error), quote (exact source passage), explanation, suggestion and optional replacement. Use an empty quote when no source passage exists.",
  compress: "Reduce redundant wording and retain every substantive requirement.",
  adapt: "Adapt the source to the specified target and its actual constraints.",
};

type Props = { t: Translate; locale: string; platform: PlatformAdapter; models: NativeModel[];
  model: string; setModel: (id: string) => void; openModels: () => void; refreshModels: () => Promise<void>; localBackend?: string | null };
type BindingScope = "global" | "project" | "profile" | "template" | "task";
const scopeOrder: BindingScope[] = ["global", "project", "profile", "template", "task"];

type LegacyTemplate = { id: string; title: string; body: string; variables: string[]; scenario: string; version: string; favorite: boolean };

type TestRequest = {
  variant: string;
  model: string;
  system: string;
  input: string;
  assertions: string;
  parameters: { temperature: number; maxTokens: number };
};
type TestResult = { variant: string; model: string; sent: string; output: string; elapsed: number; error?: string;
  request?: TestRequest; parameters?: TestRequest["parameters"]; usage?: Record<string, number>; checks: ReturnType<typeof checkAssertions> };

function initialStore(): StudioStore {
  const old = readProductData<{ title: string; instruction?: string; instructionKey?: string }[]>("cleantext-prompts", []);
  return { ...emptyStore, assets: Array.isArray(old) ? old.filter((entry) => entry?.instruction && !entry.instructionKey)
    .map((entry) => newAsset("prompt", entry.title || "Imported prompt", { body: entry.instruction })) : [] };
}

export default function PromptStudio({ t, locale, platform, models, model, setModel, openModels, refreshModels, localBackend }: Props) {
  const [store, setStore, storageFailed, storageReady, commitStore] = useWorkspaceData("cleantext-prompt-studio-v1", initialStore());
  const [legacyImported, markLegacyImported] = usePersisted("cleantext-native-templates-migrated", false);
  const [testHistory, setTestHistory] = useWorkspaceData<TestResult[]>("cleantext-prompt-test-history-v1", []);
  const [tabs, setTabs] = usePersisted<string[]>("cleantext-studio-open-tabs", []);
  const [active, setActive] = usePersisted("cleantext-studio-active-tab", "");
  const activeId = useRef(active);
  activeId.current = active;
  const [mode, setMode] = useState("structured");
  const [previewType, setPreviewType] = useState("markdownPreview");
  const [excluded, setExcluded] = useState<number[]>([]);
  const [excludedFields, setExcludedFields] = useState<(keyof Snapshot)[]>([]);
  const [panel, setPanel] = useState("");
  const [alternateTemperature, setAlternateTemperature] = useState("");
  const [inspector, setInspector] = useState("config");
  const [bindingScope, setBindingScope] = useState<BindingScope>("task");
  const [side, setSide] = useState<"library" | "inspector" | "">("");
  const [focused, setFocused] = useState(false);
  const [commandQuery, setCommandQuery] = useState("");
  const searchTrigger = useRef<HTMLButtonElement>(null);
  const tray = useRef<HTMLElement>(null);
  const editorArea = useRef<HTMLDivElement>(null);
  const [widths, setWidths] = useState({ library: 258, inspector: 316 });
  const [query, setQuery] = useState("");
  const [kind, setKind] = useState("");
  const [favorite, setFavorite] = useState(false);
  const [sort, setSort] = useState("recent");
  const [selected, setSelected] = useState<string[]>([]);
  const [command, setCommand] = useState(false);
  const [brief, setBrief] = useState("");
  const [templateId, setTemplate] = useState("coding-feature");
  const [note, setNote] = useState("");
  const [revisionId, setRevision] = useState("");
  const [candidateId, setCandidate] = useState("");
  const [secondModel, setSecondModel] = useState("");
  const [testCases, setTestCases] = useState<string[]>([]);
  const [target, setTarget] = useState("claude-code");
  const [method, setMethod] = useState("bytes");
  const [measured, setMeasured] = useState<{ id: string; texts: string[]; values: number[] }>();
  const [measuring, setMeasuring] = useState(false);
  const [format, setFormat] = useState<"json" | "yaml">("json");
  const [temperature, setTemperature] = useState(0.2);
  const [limit, setLimit] = useState(2048);
  const [live, setLive] = useState("");
  const [notice, setNotice] = useState("");
  const [reviewOrigin, setReviewOrigin] = useState("");
  const [running, setRunning] = useState(false);
  const [pendingImport, setPendingImport] = useState<StudioStore>();
  const [results, setResults] = useState<TestResult[]>([]);
  const [ignored, setIgnored] = useState<string[]>([]);
  const controller = useRef<AbortController | null>(null);
  const assetFile = useRef<HTMLInputElement>(null);
  const attachmentFile = useRef<HTMLInputElement>(null);
  const reloadAttachment = useRef("");
  const asset = store.assets.find((item) => item.id === active);
  const project = store.assets.find((item) => item.kind === "project" && item.id === asset?.project);
  const linkedProfile = store.assets.find((item) => item.kind === "profile" && item.id === asset?.profile);
  const profileGuidance = linkedProfile ? sourceText(linkedProfile) : "";
  const bindingAssetId = bindingScope === "global" || bindingScope === "task" ? active : asset?.[bindingScope];
  const bindingAsset = store.assets.find((item) => item.id === bindingAssetId);
  const boundValues = bindingScope === "global" ? store.globals : bindingAsset?.values ?? {};
  const source = asset ? sourceText(asset) : "";
  const currentStore = useRef(store);
  currentStore.current = store;
  const deferred = useDeferredValue(store);
  const rendered = useMemo(() => {
    const item = deferred.assets.find((entry) => entry.id === active);
    return item ? assemble(item, deferred) : undefined;
  }, [deferred, active]);
  const issues = useMemo(() => {
    const item = deferred.assets.find((entry) => entry.id === active);
    return item ? inspect(item, deferred) : [];
  }, [deferred, active]);
  const deferredQuery = useDeferredValue(command ? commandQuery : query);
  const recent = useMemo(() => asset ? [] : searchAssets(deferred, "").slice(0, 3), [asset, deferred]);
  const listed = useMemo(() => {
    const matches = searchAssets(deferred, deferredQuery, command ? "" : kind).filter((item) => command || !favorite || item.favorite);
    return sort === "name" ? matches.sort((first, second) => first.title.localeCompare(second.title)) : matches;
  }, [command, deferred, deferredQuery, favorite, kind, sort]);
  const templateMatches = useMemo(() => {
    if (!command || !deferredQuery.trim()) return [];
    const needles = deferredQuery.toLocaleLowerCase().split(/\s+/).filter(Boolean);
    return officialTemplates.filter((item) => {
      const entry = templateText(item, locale);
      const searchable = [entry.name, entry.body, item.category, ...item.tags].join(" ").toLocaleLowerCase();
      return needles.every((word) => searchable.includes(word));
    }).slice(0, 12);
  }, [command, deferredQuery, locale]);
  const ready = models.filter((entry) => entry.lifecycle === "ready");
  const eligibleForTest = models.filter((entry) => entry.lifecycle === "ready" || (entry.provider === "local" && entry.installed));
  const available = ready.some((entry) => entry.id === model);
  const localTokenizer = ready.some((entry) => entry.id === model && entry.provider === "local");
  const template = officialTemplates.find((entry) => entry.id === templateId) ?? officialTemplates[0];
  const candidate = asset?.revisions.find((item) => item.id === candidateId);
  const revision = asset?.revisions.find((item) => item.id === revisionId);
  const toCompare = candidate ?? revision;
  const stageDiff = useMemo(() => panel === "diff" && toCompare ? writingDiff(source, sourceText(toCompare.snapshot), "lines") : [],
    [panel, toCompare, source]);
  const count = (text: string) => method === "words" ? Math.ceil((text.match(/\S+/gu)?.length ?? 0) * 1.4) : estimateTokens(text);

  useEffect(() => {
    if (panel && tray.current) {
      tray.current.scrollTop = 0;
      tray.current.scrollIntoView({ block: "nearest" });
    }
  }, [panel]);
  useEffect(() => {
    if (editorArea.current) editorArea.current.scrollTop = 0;
  }, [active, mode]);
  function showInspector(item: string) {
    setInspector(item); setSide("inspector"); setFocused(false);
  }
  function open(id: string) {
    setPanel(""); setSide(""); setMode("structured"); setNote(""); setNotice(""); setFocused(false);
    setInspector("config"); setPreviewType("markdownPreview");
    if (id) setTabs((items) => items.includes(id) ? items : [...items, id]);
    setActive(id); setBindingScope("task"); setCommand(false); setCandidate(""); setRevision(""); setIgnored([]); setExcluded([]);
    setExcludedFields([]); setTestCases([]); setResults([]);
  }
  function add(item: StudioAsset) {
    setStore((state) => ({ ...state, assets: [...state.assets, item] })); open(item.id);
    setBrief("");
    if (item.kind === "project") showInspector("context");
  }
  function closeTab(id: string) {
    const entries = tabs.filter((tab) => tab !== id);
    setTabs(entries);
    if (id === active) open(entries.at(-1) ?? "");
  }
  function edit(change: (item: StudioAsset) => StudioAsset, id = active) {
    setStore((state) => ({ ...state, assets: state.assets.map((item) => item.id === id
      ? { ...change(item), updated: new Date().toISOString() } : item) }));
  }
  const patch = (changes: Partial<StudioAsset>) => edit((item) => ({ ...item, ...changes }));
  async function saveVersion() {
    if (!asset) return;
    const updated = recordRevision(asset, note || t("product.prompt.manualVersion"));
    const saved = await commitStore({ ...store, assets: store.assets.map((item) => item.id === updated.id ? updated : item) });
    if (!saved || activeId.current !== asset.id) return;
    setNote(""); setPanel("versions");
  }
  function remove(ids: string[]) {
    if (!window.confirm(t("product.prompt.confirmRemove", { count: ids.length }))) return;
    const remaining = tabs.filter((id) => !ids.includes(id));
    setStore((state) => ({ ...state, assets: state.assets.filter((item) => !ids.includes(item.id)) }));
    setTabs(remaining); setSelected([]);
    if (ids.includes(active)) open(remaining.at(-1) ?? "");
  }
  function stage(item: StudioAsset, operation: string, text: string) {
    const current = currentStore.current.assets.find((entry) => entry.id === item.id);
    if (!current) return;
    const title = t("product.op." + operation);
    const initial = recordRevision(current, t("product.prompt.before") + " " + title, snapshot(item));
    const generated = recordRevision(initial, title, snapshot(editSource(item, text)));
    edit((entry) => ({ ...entry, revisions: generated.revisions }), item.id);
    if (activeId.current !== item.id) return;
    setPanel("diff");
    setExcluded([]);
    setExcludedFields([]);
    setCandidate(generated.revisions[0].id);
  }
  const candidateText = toCompare ? sourceText(toCompare.snapshot) : "";
  const candidateFields = panel === "diff" && asset && toCompare ? compareSnapshotFields(asset, toCompare.snapshot) : [];
  const evidenceChanged = panel === "diff" && asset && toCompare ? requiredEvidence(asset, candidateText) : [];
  const findings = useMemo(() => panel === "problems" && !running && reviewOrigin === active ? reviewFindings(live) : [],
    [active, live, panel, reviewOrigin, running]);
  const tokenRows = [
    { key: "source", text: source },
    { key: "context", text: rendered?.context ?? "" },
    { key: "attachments", text: rendered?.references.join("\n") ?? "" },
    { key: "total", text: rendered?.text ?? "" },
    ...(toCompare ? [{ key: "candidate", text: candidateText }] : []),
  ];
  const currentMeasurement = measured?.id === model && measured.texts.length === tokenRows.length &&
    tokenRows.every((row, index) => row.text === measured.texts[index]) ? measured.values : undefined;
  async function measureTokens() {
    if (!localTokenizer || !rendered || controller.current || measuring) return;
    const texts = tokenRows.map((row) => row.text);
    setMeasuring(true);
    try {
      const { counts } = await nativeIntelligence<{ counts: number[] }>("tokenize", {
        modelId: model, texts,
      });
      setMeasured({ id: model, texts, values: counts });
      setNotice("");
    } catch (cause) { setNotice(errorKey(cause)); }
    finally { setMeasuring(false); }
  }

  async function copy(text: string) {
    if (sensitiveText(text)) { setNotice("product.problem.sensitive"); return; }
    try { await platform.writeClipboardText(text); setNotice("status.copy_ok"); } catch { setNotice("clipboardFailed"); }
  }
  useEffect(() => {
    const keydown = (event: KeyboardEvent) => {
      if (event.key === "Escape" && !document.querySelector(".studio-page .workspace-menu[open]")) {
        if (command) return;
        else if (panel) setPanel("");
        else if (side) setSide("");
        else if (focused) setFocused(false);
        return;
      }
      if (!(event.ctrlKey || event.metaKey)) return;
      if (event.shiftKey && event.key.toLowerCase() === "c" && asset) { event.preventDefault(); void copy(assemble(asset, store).text); }
      if (event.key.toLowerCase() === "k") { event.preventDefault(); setCommandQuery(""); setCommand(true); }
      if (command) return;
      if (event.key.toLowerCase() === "s" && asset) { event.preventDefault(); void saveVersion(); }
      if (event.key.toLowerCase() === "n") { event.preventDefault(); add(newAsset("prompt", t("product.prompt.untitled"))); }
    };
    window.addEventListener("keydown", keydown);
    return () => window.removeEventListener("keydown", keydown);
  });
  useEffect(() => () => controller.current?.abort(), []);
  useEffect(() => {
    if (!storageReady || legacyImported || platform.kind !== "desktop") return;
    const request = new AbortController();
    void nativeIntelligence<LegacyTemplate[]>("legacyTemplates", {}, request.signal).then(async (templates) => {
      const migrated = templates.map((item) => ({
        ...newAsset("template", item.title, {
          body: item.body, variables: item.variables.map((name) => ({
            name, label: name, type: "text", initial: "", required: true, choices: "", help: "",
          })),
        }),
        id: "legacy:" + item.id, tags: [item.scenario, item.version].filter(Boolean), favorite: item.favorite,
      } satisfies StudioAsset));
      const current = currentStore.current;
      const known = new Set(current.assets.map(({ id }) => id));
      const additions = migrated.filter(({ id }) => !known.has(id));
      const saved = !additions.length || await commitStore({ ...current, assets: [...current.assets, ...additions] });
      if (saved && !request.signal.aborted) markLegacyImported(true);
    }, (cause) => { if (!request.signal.aborted) setNotice(errorKey(cause)); });
    return () => request.abort();
  }, [commitStore, legacyImported, markLegacyImported, platform.kind, storageReady]);

  async function attach(file: File, attachmentId = "") {
    if (!asset || file.size > 2_000_000) { setNotice("product.error.resource_limit"); return; }
    try {
      if (/\.docx$/i.test(file.name)) {
        const { handleConversion } = await import("../conversion");
        const { htmlToMarkdown } = await import("../document-html");
        const converted = await handleConversion({ id: 0, action: "import", sourceFormat: "docx", targetFormat: "md", mode: "faithful", bytes: await file.arrayBuffer() });
        if (!converted.ok || !converted.html) throw new Error("Document import failed");
        saveAttachment(file.name, htmlToMarkdown(converted.html).markdown, asset.id, attachmentId);
        return;
      }
      const original = await file.text();
      if (original.includes("\0")) throw new Error("Binary attachment");
      saveAttachment(file.name, original, asset.id, attachmentId);
    } catch { setNotice("status.file_open_failed"); }
  }
  function saveAttachment(name: string, original: string, id: string, attachmentId: string) {
    const item: Attachment = { id: crypto.randomUUID(), name, original, start: 0, end: original.length, include: false };
    edit((current) => {
      const previous = current.attachments.find((entry) => entry.id === attachmentId);
      return { ...current, attachments: previous ? current.attachments.map((entry) => entry.id === previous.id
        ? { ...entry, original, previous: entry.original, start: 0, end: original.length, include: false,
          ranges: undefined, summary: undefined, useSummary: false } : entry)
        : [...current.attachments, item] };
    }, id);
    showInspector("context");
    if (sensitiveText(original)) setNotice("product.problem.sensitive");
  }

  function savePack(single: boolean) {
    const text = storeText(single && asset ? assetSubset(store, [asset.id]) : store, format);
    if (sensitiveText(text)) { setNotice("product.problem.sensitive"); return; }
    downloadFile("cleantext-assets." + format, text);
  }

  async function run(operation: string, ai = false) {
    if (!asset || controller.current) return;
    const assembled = assemble(asset, store);
    if (operation === "review" && !ai) { setPanel("problems"); setIgnored([]); return; }
    if (operation === "convert") { savePack(true); return; }
    if (!ai && operation === "compress") {
      stage(asset, operation, compactPrompt(sourceText(asset)));
      return;
    }
    if (inspect(asset, store).some((issue) => issue.severity === "error")) { setPanel("problems"); return; }
    if (!ai && operation === "adapt") {
      stage(asset, operation, adaptPrompt(asset.target, assembled.text, profileGuidance)); return;
    }
    if (!available) { setNotice("product.prompt.noAI"); return; }
    const linkedPolicy = store.assets.find((entry) => entry.id === asset.policy);
    const policyValues = { ...linkedPolicy?.values, ...asset.values };
    const system = [guidance[operation], policyGuidance(policyValues.policyPreset, policyValues),
      "Retain scope, facts, permissions, prohibitions, acceptance and deliverables. Do not infer authority. Return the actual deliverable.",
      "Target: " + asset.target, targetProfile(asset.target).guidance, profileGuidance, "Language: " + locale].filter(Boolean).join("\n");
    if (sensitiveText(system)) { setNotice("product.problem.sensitive"); return; }
    if (ready.find((item) => item.id === model)?.provider !== "local" && !window.confirm(t("product.ai.cloudConfirm"))) return;
    const request = new AbortController();
    controller.current = request; setRunning(true); setLive(""); setNotice("");
    setReviewOrigin(operation === "review" ? asset.id : "");
    setPanel(operation === "review" ? "problems" : "logs");
    try {
      const response = await generate(model, system, assembled.text, { temperature, maxTokens: limit }, request.signal,
        (event) => { if (event.event === "delta" && event.text) setLive((value) => value + event.text); });
      setLive(response.text);
      if (operation !== "review") stage(asset, operation, response.text);
    } catch (error) { setNotice(request.signal.aborted ? "product.error.cancelled" : errorKey(error)); }
    finally { controller.current = null; setRunning(false); }
  }

  async function generateScoped(text: string, system: string, receive: (text: string, modelId: string) => void) {
    if (!available || controller.current || !text.trim()) return;
    if (sensitiveText(system) || sensitiveText(text)) { setNotice("product.problem.sensitive"); return; }
    if (ready.find((entry) => entry.id === model)?.provider !== "local" && !window.confirm(t("product.ai.cloudConfirm"))) return;
    const request = new AbortController();
    controller.current = request;
    setRunning(true); setLive(""); setNotice(""); setPanel("logs");
    try {
      const response = await generate(model, system, text, { maxTokens: limit, temperature }, request.signal,
        (event) => { if (event.event === "delta" && event.text) setLive((value) => value + event.text); });
      setLive(response.text);
      receive(response.text, response.modelId);
    } catch (error) { setNotice(request.signal.aborted ? "product.error.cancelled" : errorKey(error)); }
    finally { controller.current = null; setRunning(false); }
  }

  function optimizeSection(section: Section) {
    if (!asset) return;
    void generateScoped(section.body,
      ["Revise this single prompt section. Preserve the original language, requirements, placeholders and constraints.",
        "Return only the revised section text, with no heading.", "Section: " + section.title].join("\n"),
      (text) => {
        const updated = { ...asset, sections: asset.sections.map((item) => item.id === section.id ? { ...item, body: text } : item) };
        stage(asset, "optimize", sourceText(updated));
      });
  }

  function summarizeAttachment(attachment: Attachment) {
    if (!asset) return;
    const { id, start, end, original } = attachment;
    const ranges = JSON.stringify(attachment.ranges);
    void generateScoped(attachmentSelection(attachment),
      "Summarize this selected project reference in its original language. Preserve technical facts, limitations and requirements. Return only the summary.",
      (text, modelId) => edit((item) => ({
        ...item, attachments: item.attachments.map((part) => part.id === id && part.original === original && part.start === start
          && part.end === end && JSON.stringify(part.ranges) === ranges
          ? { ...part, summary: { start, end, text, model: modelId, ranges }, useSummary: false } : part),
      }), asset.id));
  }

  async function testPrompt() {
    if (!asset || !available || controller.current) return;
    const variants = [{ name: t("workspace.source"), document: asset }];
    const comparison = revision ?? toCompare;
    if (comparison) variants.push({ name: comparison.note, document: { ...asset, ...comparison.snapshot } });
    const configurations = [asset, ...store.assets.filter((item) => item.kind === "test" && item.id !== asset.id && testCases.includes(item.id))];
    const ids = secondModel && secondModel !== model && eligibleForTest.some((item) => item.id === secondModel) ? [model, secondModel] : [model];
    const temperatures = alternateTemperature.trim() && Number.isFinite(Number(alternateTemperature))
      && Number(alternateTemperature) >= 0 && Number(alternateTemperature) <= 1 && Number(alternateTemperature) !== temperature
      ? [temperature, Number(alternateTemperature)] : [temperature];
    const requests: TestRequest[] = [];
    for (const variant of variants) for (const configuration of configurations) {
      const document = configuration.id === asset.id ? variant.document
        : { ...variant.document, values: { ...variant.document.values, ...configuration.values } };
      const assembled = assemble(document, store);
      if (inspect(document, store).some((issue) => issue.severity === "error")) {
        setPanel("problems"); setNotice("product.test.invalidCase"); return;
      }
      const input = configuration.testInput || "Proceed with the supplied instruction.";
      for (const id of ids) for (const runTemperature of temperatures) {
        requests.push({ variant: [variant.name, configuration.id === asset.id ? "" : configuration.title].filter(Boolean).join(" · "),
          model: id, system: assembled.text, input, assertions: configuration.assertions,
          parameters: { temperature: runTemperature, maxTokens: limit } });
      }
    }
    const grouped = ids.flatMap((id) => requests.filter((item) => item.model === id));
    await runTestRequests(grouped);
  }

  async function runTestRequests(requests: TestRequest[]) {
    if (!requests.length || controller.current) return;
    if (requests.some((item) => sensitiveText(item.system) || sensitiveText(item.input) || sensitiveText(item.assertions))) {
      setNotice("product.problem.sensitive"); return;
    }
    if (requests.some((item) => !eligibleForTest.some((entry) => entry.id === item.model))) {
      setNotice("product.prompt.noAI"); return;
    }
    if (requests.some((item) => eligibleForTest.find((entry) => entry.id === item.model)?.provider !== "local")
      && !window.confirm(t("product.ai.cloudConfirm"))) return;
    const request = new AbortController(); controller.current = request;
    setRunning(true); setNotice(""); setResults([]);
    const tests: TestResult[] = [];
    const originalLocal = ready.find((entry) => entry.provider === "local")?.id;
    let activeLocal = originalLocal;
    let attemptedSwitch = false;
    try {
      for (const item of requests) {
        request.signal.throwIfAborted();
        const start = performance.now();
        const result = { variant: item.variant, model: item.model, sent: item.system + "\n\n" + item.input,
          parameters: item.parameters, request: item };
        try {
          if (eligibleForTest.find((entry) => entry.id === item.model)?.provider === "local" && item.model !== activeLocal) {
            activeLocal = undefined;
            attemptedSwitch = true;
            await nativeIntelligence("load", { modelId: item.model, backend: localBackend ?? "cpu" }, request.signal);
            activeLocal = item.model;
          }
          const answer = await generate(item.model, item.system, item.input, item.parameters, request.signal);
          const elapsed = performance.now() - start;
          const checks = await evaluateAssertions(answer.text, item.assertions, request.signal);
          tests.push({ ...result, output: answer.text, elapsed, usage: answer.usage, checks });
        } catch (cause) {
          request.signal.throwIfAborted();
          tests.push({ ...result, output: "", elapsed: performance.now() - start, error: errorKey(cause), checks: [] });
        }
        setResults([...tests]);
      }
    } catch (error) { setNotice(request.signal.aborted ? "product.error.cancelled" : errorKey(error)); }
    finally {
      if (tests.length) setTestHistory((items) => [...tests, ...items].slice(0, 30));
      if (attemptedSwitch) {
        try {
          if (originalLocal && activeLocal !== originalLocal) {
            await nativeIntelligence("load", { modelId: originalLocal, backend: localBackend ?? "cpu" });
          } else if (!originalLocal) {
            await nativeIntelligence("unload", { modelId: activeLocal ?? "" });
          }
        } catch (error) { if (!request.signal.aborted) setNotice(errorKey(error)); }
        await refreshModels();
      }
      controller.current = null;
      setRunning(false);
    }
  }

  const label = (key: string) => t("product.prompt." + key);
  const sectionLabel = (kind: typeof sectionKinds[number]) =>
    t("product.section." + kind.charAt(0).toLowerCase() + kind.slice(1).replaceAll(" ", ""));
  const markMatch = (title: string) => {
    const needle = deferredQuery.trim().toLocaleLowerCase().split(/\s+/)[0];
    const position = needle ? title.toLocaleLowerCase().indexOf(needle) : -1;
    return position < 0 ? title : <>{title.slice(0, position)}<mark>{title.slice(position, position + needle.length)}</mark>
      {title.slice(position + needle.length)}</>;
  };
  const buttons = (items: string[], value: string, set: (id: string) => void, group: string) =>
    <div className="product-tabs segmented">{items.map((item) => <button type="button" key={item} aria-pressed={value === item}
      onClick={() => set(item)}>{t("product." + group + "." + item)}{item === "problems" && issues.length ? " (" + issues.length + ")" : ""}</button>)}</div>;
  const width = (name: "library" | "inspector") => <details className="prompt-panel-width">
    <summary>{label("workspaceLayout")}</summary>
    <input type="range" aria-label={label("workspaceLayout")} min="225" max="425" value={widths[name]}
      onChange={(event) => { const value = event.target.valueAsNumber; setWidths((state) => ({ ...state, [name]: value })); }} />
  </details>;
  const selectedText = rendered?.text ?? "";
  const updateAttachment = (id: string, change: Partial<Attachment>) => asset &&
    patch({ attachments: asset.attachments.map((item) => item.id === id ? { ...item, ...change } : item) });
  const link = (type: "project" | "profile" | "policy" | "template") => asset && <label key={type}>{t("product.kind." + type)}
    <select value={asset[type]} onChange={(event) => {
      const id = event.target.value;
      const linked = type === "profile" ? store.assets.find((entry) => entry.id === id && entry.kind === "profile") : undefined;
      patch({ [type]: id, ...(linked && { target: linked.target }) });
    }}><option value="" />
      {store.assets.filter((entry) => entry.kind === type && entry.id !== asset.id).map((entry) => <option key={entry.id} value={entry.id}>{entry.title}</option>)}
    </select></label>;
  const visibleIssues = issues.filter((item) => !ignored.includes(item.code + item.subject));
  const closeSide = <button type="button" className="quiet-button" aria-label={t("dialog.close")}
    title={t("dialog.close")} onClick={() => setSide("")}><X size={17} /></button>;
  if (!storageReady) return <p className="product-loading" role="status">{label("reading")}</p>;
  return <section className="product-page studio-page" onDragOver={(event) => { if (event.dataTransfer.types.includes("Files")) event.preventDefault(); }}
    onDrop={(event) => { if (event.dataTransfer.files[0]) { event.preventDefault(); event.stopPropagation(); void attach(event.dataTransfer.files[0]); } }}>
    <header className="product-bar prompt-studio-bar">
      <h1>{label("title")}</h1>
      <div className="prompt-studio-toolbar">
        {asset && platform.kind === "desktop" && <div className="prompt-model-controls">
          <select aria-label={t("product.ai.inference")} value={model} disabled={running} onChange={(event) => setModel(event.target.value)}>
            <option value="">{t("product.ai.select")}</option>
            {models.map((item) => <option value={item.id} key={item.id}>{item.name}</option>)}</select>
          <button type="button" className="quiet-button" disabled={running} onClick={openModels}>{t("product.ai.configure")}</button>
        </div>}
        <button type="button" className="quiet-button" aria-label={label("library")} title={label("library")}
          aria-expanded={side === "library"} onClick={() => { setFocused(false); setSide(side === "library" ? "" : "library"); }}>
          <PanelLeft size={16} /><span>{label("library")}</span>
        </button>
        <button type="button" className="quiet-button prompt-command-trigger" ref={searchTrigger}
          aria-label={label("search")} title={label("search") + " · Ctrl+K"} aria-keyshortcuts="Control+k Meta+k"
          onClick={() => { setCommandQuery(""); setCommand(true); }}><Search size={16} /><kbd>Ctrl K</kbd></button>
        {asset && <button type="button" className="quiet-button" aria-pressed={focused} aria-label={t("product.editor.focus")}
          title={t("product.editor.focus")} onClick={() => { setSide(""); setFocused(!focused); }}>
          {focused ? <Minimize2 size={16} /> : <Maximize2 size={16} />}<span>{t("product.editor.focus")}</span></button>}
        {asset && <button type="button" className="prompt-new" aria-label={label("quick")} title={label("quick")} onClick={() => open("")}>
          <FilePlus2 size={16} /><span>{label("quick")}</span></button>}
      </div>
    </header>
    <Dialog.Root open={command} onOpenChange={setCommand}>
      <Dialog.Overlay className="prompt-search-overlay" />
      <Dialog.Content className="product-command" aria-describedby={undefined} onCloseAutoFocus={(event) => {
        event.preventDefault(); searchTrigger.current?.focus();
      }}>
      <Dialog.Title className="visually-hidden">{label("search")}</Dialog.Title>
      <div className="product-actions">
        <Search size={17} />
        <input autoFocus type="text" aria-label={label("search")} placeholder={label("search")} value={commandQuery}
          onChange={(event) => setCommandQuery(event.target.value)}
          onKeyDown={(event) => {
            if (event.key !== "Enter" || event.nativeEvent.isComposing) return;
            if (listed[0]) open(listed[0].id);
            else if (templateMatches[0]) { setTemplate(templateMatches[0].id); open(""); }
          }} />
        <button type="button" className="quiet-button" aria-label={t("dialog.close")} onClick={() => {
          setCommand(false);
        }}><X size={18} /></button>
      </div>
      {listed.slice(0, 12).map((item) => <button type="button" className="quiet-button" key={item.id} onClick={() => open(item.id)}>
        <FolderOpen size={15} /><span>{markMatch(item.title)}</span><small>{t("product.kind." + item.kind)}</small></button>)}
      {templateMatches.map((item) => <button type="button" className="quiet-button" key={item.id} onClick={() => {
        setTemplate(item.id); open("");
      }}><Blocks size={15} /><span>{markMatch(templateText(item, locale).name)}</span><small>{label("templates")}</small></button>)}
      {deferredQuery && !listed.length && !templateMatches.length && <p>{label("noMatches")}</p>}
      </Dialog.Content>
    </Dialog.Root>
    <div className="studio-layout" data-side={side} data-start={!asset}
      style={{ "--studio-side": (side ? widths[side] : 0) + "px" } as React.CSSProperties}>
      {side === "library" && <aside className="product-panel product-fields prompt-library" aria-label={label("library")}>
        <div className="prompt-library-heading">
          <h2>{label("library")}</h2>{closeSide}
          <select className="prompt-library-create" aria-label={label("new")} value=""
            onChange={(event) => add(newAsset(event.target.value as AssetKind, label("untitled")))}>
            <option value="" disabled>{label("new")}</option>{assetKinds.map((value) => <option value={value} key={value}>{t("product.kind." + value)}</option>)}
          </select>
        </div>
        <label>{label("search")}<input type="search" value={query} onChange={(event) => setQuery(event.target.value)} /></label>
        <select aria-label={label("type")} value={kind} onChange={(event) => setKind(event.target.value)}>
          <option value="">{label("all")}</option>{assetKinds.map((item) => <option value={item} key={item}>{t("product.kind." + item)}</option>)}</select>
        <div className="product-actions">
          <button type="button" aria-pressed={favorite} onClick={() => setFavorite(!favorite)}>{label("favorite")}</button>
          <select aria-label={label("sort")} value={sort} onChange={(event) => setSort(event.target.value)}>
            <option value="recent">{label("recent")}</option><option value="name">{label("name")}</option></select></div>
        {!store.assets.length && <p className="product-meta">{t("prompts.empty")}</p>}
        {listed.map((item) => <div key={item.id} className="product-asset">
          <input type="checkbox" aria-label={label("select") + " " + item.title} checked={selected.includes(item.id)} onChange={(event) =>
            setSelected(event.target.checked ? [...selected, item.id] : selected.filter((id) => id !== item.id))} />
          <button type="button" aria-current={active === item.id ? "true" : undefined} onClick={() => open(item.id)}>
            <span>{item.favorite ? "★ " : ""}{item.title}</span><small>{item.folder || t("product.kind." + item.kind)}</small></button></div>)}
        {!!store.assets.length && !listed.length && <p>{label("noMatches")}</p>}
        {!!selected.length && <button type="button" onClick={() => remove(selected)}>{label("remove")} ({selected.length})</button>}
        <div className="product-actions"><button type="button" onClick={() => assetFile.current?.click()}><Archive size={15} />{label("import")}</button>
          <button type="button" onClick={() => savePack(false)}>{label("backup")}</button></div>
        {width("library")}
        <input type="file" hidden ref={assetFile} accept=".json,.yml,.yaml" onChange={async (event) => {
          const file = event.target.files?.[0]; event.target.value = ""; if (!file) return;
          try { if (file.size > 15_000_000) throw new Error("size"); setPendingImport(parseStore(await file.text())); }
          catch { setNotice("product.export.invalid"); }
        }} />
        {pendingImport && <div className="product-fields"><p>{t("product.prompt.importCount", { count: pendingImport.assets.length })}</p>
          <button type="button" onClick={() => { setStore((state) => mergeStores(state, pendingImport)); setPendingImport(undefined); }}>{label("import")}</button>
          <button type="button" onClick={() => setPendingImport(undefined)}>{t("dialog.cancel")}</button></div>}
      </aside>}
      <div className="product-panel prompt-editor">
        {!asset ? <PromptStart t={t} locale={locale} template={template} select={setTemplate} brief={brief} update={setBrief}
          create={() => add(fromTemplate(template, locale, "", brief))}
          blank={() => add(newAsset("prompt", label("untitled"), { body: brief }))} recent={side === "library" ? [] : recent} open={open} /> : <>
          {!focused && tabs.length > 1 && <div className="prompt-documents">
            {tabs.map((id) => {
              const item = store.assets.find((entry) => entry.id === id);
              return item && <span className="product-doc-tab" key={id}>
                <button type="button" className="quiet-button" aria-pressed={active === id} onClick={() => {
                  if (active !== id) open(id);
                }}>{item.title || label("untitled")}</button>
                <button type="button" className="quiet-button" aria-label={t("dialog.close") + " " + item.title}
                  onClick={() => closeTab(id)}><X size={13} /></button>
              </span>;
            })}
          </div>}
          <div className="prompt-editor-heading">
            <input className="prompt-asset-title" aria-label={label("name")} value={asset.title} placeholder={label("untitled")}
              onChange={(event) => patch({ title: event.target.value })} />
            <button type="button" className="quiet-button" aria-label={label("favorite")} title={label("favorite")}
              aria-pressed={asset.favorite} onClick={() => patch({ favorite: !asset.favorite })}>
              <Star size={17} fill={asset.favorite ? "currentColor" : "none"} /></button>
            <WorkspaceMenu className="prompt-asset-menu" label={t("product.editor.advanced")} icon={<Ellipsis size={17} />}>
                <button type="button" onClick={() => add(newAsset(asset.kind, asset.title + " · " + label("duplicate"), { ...snapshot(asset), title: asset.title + " · " + label("duplicate") }))}>{label("duplicate")}</button>
                <button type="button" onClick={() => add(newAsset("template", asset.title, snapshot(asset)))}>{label("saveTemplate")}</button>
                <button type="button" onClick={() => closeTab(asset.id)}>{t("dialog.close")}</button>
                <button type="button" onClick={() => remove([asset.id])}>{label("remove")}</button>
            </WorkspaceMenu>
            <div className="prompt-task-actions">
              <button type="button" className="quiet-button" title={label("saveVersion") + " · Ctrl+S"} onClick={saveVersion}>
                <Save size={16} />{label("saveVersion")}</button>
              <button type="button" className="product-primary" title={t("action.copy") + " · Ctrl+Shift+C"}
                onClick={() => void copy(assemble(asset, store).text)}><Copy size={16} />{t("action.copy")}</button>
            </div>
          </div>
          <div className="prompt-viewbar">
            {buttons(panes, mode, setMode, "prompt")}
            {!focused && <div className="product-tabs prompt-inspectors" role="group" aria-label={label("inspector")}>
              {inspectors.map((name) => <button className="quiet-button" type="button" key={name}
                aria-expanded={side === "inspector" && inspector === name}
                onClick={() => side === "inspector" && inspector === name ? setSide("") : showInspector(name)}>
                {t("product.inspector." + name)}</button>)}
            </div>}
          </div>
          <div className="prompt-edit-area" ref={editorArea}>
          {mode === "source" && <Suspense fallback={<p role="status">{t("product.loading")}</p>}>
            <PromptEditor key={asset.id} value={source} label={label("source")} onChange={(value) => edit((item) => editSource(item, value))} />
          </Suspense>}
          {mode === "structured" && <>
            {asset.sections.length > 0 ? <details className="prompt-preamble" open={!!asset.body}>
              <summary>{label("preamble")}</summary>
              <textarea aria-label={label("preamble")} rows={3} dir="auto" value={asset.body} onChange={(event) => patch({ body: event.target.value })} />
            </details> : <textarea className="prompt-body" aria-label={label("source")} placeholder={label("objective")}
              rows={8} dir="auto" value={asset.body} onChange={(event) => patch({ body: event.target.value })} />}
            <SectionEditor key={asset.id} sections={asset.sections} change={(sections) => patch({ sections })}
              optimize={available && !running ? optimizeSection : undefined} saveTemplate={(section) => add(newAsset("template", section.title, {
                sections: [{ ...section, id: crypto.randomUUID() }], target: asset.target,
                variables: asset.variables.filter(({ name }) => section.body.includes("{{" + name + "}}")),
              }))} t={t} />
            <select aria-label={label("addSection")} value="" onChange={(event) => {
              const kind = event.target.value as typeof sectionKinds[number];
              patch({ sections: [...asset.sections, { id: crypto.randomUUID(), title: sectionLabel(kind), kind, body: "", active: true }] });
              requestAnimationFrame(() => editorArea.current?.querySelector<HTMLTextAreaElement>(".prompt-block:last-child textarea")?.focus());
            }}><option value="" disabled>{label("addSection")}</option>{sectionKinds.map((item) =>
              <option key={item} value={item}>{sectionLabel(item)}</option>)}</select>
          </>}
          {mode === "preview" && <>
            {previewType === "targetPreview" && <label>{label("target")}<select value={target} onChange={(event) => setTarget(event.target.value)}>
              {targetProfiles.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}</select></label>}
            {buttons(["markdownPreview", "plainPreview", "targetPreview"], previewType, setPreviewType, "prompt")}
            {previewType === "targetPreview" ? <div className="product-compare">
              <pre>{adaptPrompt(asset.target, selectedText, profileGuidance)}</pre><pre>{adaptPrompt(target, selectedText, profileGuidance)}</pre>
            </div> : previewType === "plainPreview" ? <pre className="product-preview">{selectedText}</pre> :
              <Suspense fallback={<p>{t("product.loading")}</p>}>
                <MarkdownPreview text={selectedText} limitMessage={t("product.preview.large")}
                  resourceMessage={t("product.error.resource_limit")} failureMessage={t("dialog.processing_failed")} />
              </Suspense>}
          </>}
          {asset.kind === "workflow" && <WorkflowEditor asset={asset} change={(nodes) => patch({ nodes })}
            common={selectedText} store={store} platform={platform} t={t} />}
          </div>
          {panel && <section className="prompt-tray" key={panel} ref={tray} aria-label={t("product.panel." + panel)}>
            <header><h3>{t("product.panel." + panel)}</h3>
              <button type="button" className="quiet-button" aria-label={t("dialog.close")} onClick={() => setPanel("")}><X size={17} /></button>
            </header>
          {panel === "problems" && <div className="product-fields">
            <div className="product-actions"><button type="button" onClick={() => { setIgnored([]); setLive(""); }}>{label("recheck")}</button>
            <button type="button" disabled={!available || running} onClick={() => void run("review", true)}>{label("aiReview")}</button></div>
            {!visibleIssues.length && <p className="prompt-pass"><Check size={16} />{label("noIssues")}</p>}
            {visibleIssues.map((item, index) =>
              <div className="product-actions" key={index}><span>{t("product.problem." + item.code)} · {item.subject}</span>
                <button type="button" onClick={() => { showInspector(item.code.toLowerCase().includes("variable") ? "variables" : "analysis"); }}>{label("locate")}</button>
                <button type="button" onClick={() => setIgnored([...ignored, item.code + item.subject])}>{label("ignore")}</button></div>)}
            {reviewOrigin === active && findings.map((finding, index) => <div className="product-fields" key={index}>
              <strong>{t("product.prompt.aiReview")} · {t("product.problem.severity." + finding.severity)}</strong>
              {finding.quote && <blockquote>{finding.quote}</blockquote>}
              <p>{finding.explanation}</p><p>{finding.suggestion}</p>
              {applyReviewFix(source, finding) !== null && <button type="button" onClick={() => edit((item) => {
                const revised = applyReviewFix(sourceText(item), finding);
                return revised === null ? item : recordRevision(item, label("aiReview"), snapshot(editSource(item, revised)));
              })}>{t("product.editor.apply")}</button>}
            </div>)}
            {live && reviewOrigin === active && <details open={!findings.length}><summary>{t("product.panel.logs")}</summary>
              <pre className="product-preview">{live}</pre></details>}
          </div>}
          {panel === "diff" && <div className="product-fields">
            {!toCompare && (asset.revisions.length ? <button type="button" onClick={() => setPanel("versions")}>
              {t("product.panel.versions")}</button> : <p>{label("noVersions")}</p>)}
            {toCompare && <>
              <p>{t("product.prompt.compression", { original: count(source), revised: count(candidateText) })}</p>
              {currentMeasurement && <p>{currentMeasurement[0]} → {currentMeasurement[4]} {t("product.metric.raw")}</p>}
              {evidenceChanged.length > 0 && <details>
                <summary>{label("evidenceChanged")}</summary>
                <ul>{evidenceChanged.map((line) => <li key={line}>{line}</li>)}</ul>
              </details>}
              {candidateFields.map(({ name, details }) => <details key={name}><summary>{t("product.inspector." + name)}</summary>
                {details.map(({ name: field, original, revised }) => <section key={field}>
                  <div className="product-compare">
                    <pre>{JSON.stringify({ [field]: original }, null, 2)}</pre><pre>{JSON.stringify({ [field]: revised }, null, 2)}</pre>
                  </div>
                  <label><input type="checkbox" checked={!excludedFields.includes(field)} onChange={(event) => {
                    const checked = event.target.checked;
                    setExcludedFields((items) => checked ? items.filter((item) => item !== field) : [...items, field]);
                  }} />{t("product.editor.accept")}</label>
                </section>)}
              </details>)}
              <div className="product-actions">
                <button type="button" onClick={() => {
                  edit((item) => {
                    if (!excluded.length && !excludedFields.length) return restoreRevision(item, toCompare);
                    const merged = { ...toCompare.snapshot, ...Object.fromEntries(excludedFields.map((field) => [field, item[field]])) };
                    if (excluded.length) {
                      const text = stageDiff.map((part, index) => excluded.includes(index) ? part.original : part.replacement).join("");
                      const edited = editSource(item, text);
                      merged.body = edited.body;
                      merged.sections = edited.sections;
                    }
                    return recordRevision(item, t("product.editor.apply"), merged);
                  });
                  setCandidate(""); setRevision(""); setExcluded([]); setExcludedFields([]); setPanel("");
                }}>{t("product.editor.apply")}</button>
                <button type="button" onClick={() => { setCandidate(""); setRevision(""); setExcluded([]); setExcludedFields([]); setPanel(""); }}>{label("reject")}</button>
                <button type="button" onClick={() => downloadFile("prompt-version.md", sourceText(toCompare.snapshot))}>{t("workspace.export")}</button>
              </div>
            </>}
            <div className="product-diff">{stageDiff.map((item, index) => item.changed ?
              <span className="diff-change" key={index}><del>{item.original}</del><ins>{item.replacement}</ins>
                <label><input type="checkbox" checked={!excluded.includes(index)} onChange={(event) =>
                  setExcluded((items) => event.target.checked ? items.filter((id) => id !== index) : [...items, index])} />
                  {t("product.editor.accept")}</label></span> : <span key={index}>{item.original}</span>)}</div>
          </div>}
          {panel === "versions" && <div className="product-fields">
            <label>{label("note")}<input value={note} onChange={(event) => setNote(event.target.value)} /></label>
            <button type="button" onClick={saveVersion}>{label("saveVersion")}</button>
            {asset.revisions.map((item) => <div className="product-actions" key={item.id}><span>{item.note} · {new Date(item.date).toLocaleString()}</span>
              <button type="button" onClick={() => { setRevision(item.id); setCandidate(""); setExcluded([]); setExcludedFields([]); setPanel("diff"); }}>{t("product.editor.diff")}</button>
              <button type="button" onClick={() => edit((current) => restoreRevision(current, item))}>{t("product.writing.restore")}</button></div>)}
          </div>}
          {panel === "test" && <div className="product-fields">
            <label>{t("product.test.input")}<textarea value={asset.testInput} onChange={(event) => patch({ testInput: event.target.value })} /></label>
            <label>{t("product.test.assertions")}<textarea value={asset.assertions} onChange={(event) => patch({ assertions: event.target.value })} placeholder="contains:term&#10;json&#10;maxLength:300" /></label>
            <label>{t("product.test.variant")}<select value={revisionId} onChange={(event) => setRevision(event.target.value)}><option value="" />
              {asset.revisions.map((item) => <option key={item.id} value={item.id}>{item.note}</option>)}</select></label>
            <label>{t("product.test.secondModel")}<select value={secondModel} onChange={(event) => setSecondModel(event.target.value)}><option value="" />
              {eligibleForTest.filter((item) => item.id !== model).map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}</select></label>
            <label>{t("product.test.temperature")}<input type="number" min="0" max="1" step="0.1" value={alternateTemperature}
              onChange={(event) => setAlternateTemperature(event.target.value)} /></label>
            {store.assets.some((item) => item.kind === "test" && item.id !== asset.id) && <label>{t("product.test.variableCases")}
              <select multiple value={testCases} onChange={(event) => setTestCases(Array.from(event.target.selectedOptions, (option) => option.value))}>
                {store.assets.filter((item) => item.kind === "test" && item.id !== asset.id)
                  .map((item) => <option value={item.id} key={item.id}>{item.title}</option>)}
              </select></label>}
            <div className="product-actions">
              <button type="button" disabled={running || !available} onClick={() => void testPrompt()}>{t("product.test.run")}</button>
              <button type="button" onClick={() => add(newAsset("test", asset.title, snapshot(asset)))}>{t("product.test.save")}</button>
              <button type="button" onClick={() => setResults(testHistory)}>{t("product.editor.history")}</button>
              {!!results.length && <button type="button" onClick={() => downloadFile("prompt-test-report.json", JSON.stringify(results, null, 2))}>{t("workspace.export")}</button>}
            </div>
            {results.map((item, index) => <details key={index} open><summary>{item.variant} · {item.model} · {Math.round(item.elapsed)} ms</summary>
              {item.error ? <p role="status">{t(item.error)}</p> : <pre className="product-preview">{item.output}</pre>}
              {item.parameters && <p>{t("product.test.parameters")} · {item.parameters.temperature} / {item.parameters.maxTokens}</p>}
              {item.checks.map((check, position) => <p key={position}>{check.pass ? "✓" : "×"} {check.rule}</p>)}
              <details><summary>{t("product.test.sent")}</summary><pre className="product-preview">{item.sent}</pre></details>
              {!item.error && <p>{item.usage?.total_tokens ?? count(item.sent + item.output)} {t(item.usage?.total_tokens ? "product.ai.tokens" : "product.ai.estimatedTokens")}</p>}
              {item.request && <button type="button" disabled={running || !eligibleForTest.some((entry) => entry.id === item.model)}
                onClick={() => item.request && void runTestRequests([item.request])}>{t("product.test.rerun")}</button>}
            </details>)}
          </div>}
          {panel === "workflow" && asset.kind !== "workflow" && <WorkflowEditor asset={asset} change={(nodes) => patch({ nodes })}
            common={selectedText} store={store} platform={platform} t={t} />}
          {panel === "export" && <><ExportCenter asset={asset} rendered={selectedText} projectRules={profileGuidance} platform={platform} t={t} />
            <button type="button" onClick={() => savePack(true)}>{label("backup")}</button></>}
          {panel === "logs" && <pre className="product-preview" aria-live="polite">{live}</pre>}
          </section>}
          {(!focused || running) && <div className="prompt-bottom">
            {running ? <button type="button" onClick={() => controller.current?.abort()}>{t("dialog.cancel")}</button> :
              platform.kind === "desktop" && <button type="button" disabled={!available}
                title={!available ? t("product.prompt.noAI") : undefined} onClick={() => void run("generate")}>
                <Sparkles size={16} />{t("product.op.generate")}</button>}
            <button className="quiet-button" type="button" disabled={running} aria-label={t("product.op.review")} aria-expanded={panel === "problems"}
              onClick={() => panel === "problems" ? setPanel("") : void run("review")}>
              <ListChecks size={16} />{t("product.op.review")}{!!visibleIssues.length && <span className="prompt-issue-count">{visibleIssues.length}</span>}
            </button>
            <button className="quiet-button" type="button" aria-expanded={panel === "versions"}
              onClick={() => setPanel(panel === "versions" ? "" : "versions")}>
              <History size={16} />{t("product.panel.versions")}</button>
            <button className="quiet-button" type="button" aria-expanded={panel === "export"}
              onClick={() => setPanel(panel === "export" ? "" : "export")}>
              <Share size={16} />{t("product.panel.export")}</button>
            <WorkspaceMenu className="prompt-panel-menu menu-up" label={t("product.writing.more")}>
              {["optimize", "compress", "adapt", "convert"].map((item) => <button type="button" key={item}
                disabled={running || (item === "optimize" && !available)} onClick={() => void run(item)}>
                {t("product.op." + item)}</button>)}
              <hr />
              {extraPanels.filter((name) => name !== "workflow" || asset.kind !== "workflow").map((name) =>
                <button key={name} type="button" aria-pressed={panel === name} onClick={() => setPanel(panel === name ? "" : name)}>
                  {t("product.panel." + name)}</button>)}
            </WorkspaceMenu>
          </div>}
        </>}
      </div>
      {side === "inspector" && asset && <aside className="product-panel product-fields prompt-inspector" aria-label={label("inspector")}>
        <div className="prompt-library-heading"><h2>{t("product.inspector." + inspector)}</h2>{closeSide}</div>
        {inspector === "config" && <>
          <label>{label("target")}<select value={asset.target} onChange={(event) => patch({ target: event.target.value })}>
            {targetProfiles.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}</select></label>
          {asset.kind !== "profile" && <button type="button" onClick={() => {
            const target = targetProfile(asset.target);
            const profile = newAsset("profile", target.name + " · " + label("duplicate"), {
              target: target.id, body: target.guidance, budget: asset.budget,
            });
            patch({ profile: profile.id });
            add(profile);
          }}>{t("product.kind.profile")} · {label("duplicate")}</button>}
          <label>{label("folder")}<input value={asset.folder} onChange={(event) => patch({ folder: event.target.value })} /></label>
          <label>{label("tags")}<input value={asset.tags.join(",")} onChange={(event) => patch({ tags: event.target.value.split(",") })} /></label>
          <label>{label("budget")}<input type="number" min="128" value={asset.budget} onChange={(event) => patch({ budget: event.target.valueAsNumber || 128 })} /></label>
          <label>{t("product.ai.temperature")}<input type="number" min="0" max="1" step="0.1" value={temperature} onChange={(event) => setTemperature(event.target.valueAsNumber || 0)} /></label>
          <label>{t("product.ai.maxTokens")}<input type="number" min="128" max="4096" value={limit} onChange={(event) => setLimit(event.target.valueAsNumber || 128)} /></label>
        </>}
        {inspector === "context" && <>
          {asset.kind === "project" ? <details className="product-fields">
            <summary>{t("product.kind.project")}</summary>
            <div className="product-fields">{projectFields.map(([key, message]) => {
              const field = t(message);
              const current = asset.sections.find((section) => section.id === "project:" + key);
              return <label key={key}>{field}<textarea rows={2} value={current?.body ?? ""}
                onChange={(event) => patch(updateProjectField(asset, key, field, event.target.value))} /></label>;
            })}</div>
          </details> : link("project")}
          <label>{t("product.inspector.context")}<select value={asset.contextMode} onChange={(event) => {
            const contextMode = event.target.value as StudioAsset["contextMode"];
            patch({ contextMode, contextAttachments: contextMode === "selected" ? asset.contextAttachments ?? [] : asset.contextAttachments });
          }}>
            {["none", "brief", "full", "selected"].map((id) => <option value={id} key={id}>{t("product.context." + id)}</option>)}</select></label>
          {asset.contextMode === "selected" && project?.sections.map((item) => <label key={item.id}>
            <input type="checkbox" checked={asset.contextFields.includes(item.id)} onChange={(event) => patch({ contextFields: event.target.checked
              ? [...asset.contextFields, item.id] : asset.contextFields.filter((id) => id !== item.id) })} />{item.title}</label>)}
          {asset.contextMode === "selected" && project?.attachments.filter((item) => item.include).map((item) => <label key={item.id}>
            <input type="checkbox" checked={asset.contextAttachments?.includes(item.id) ?? true} onChange={(event) => {
              const current = asset.contextAttachments ?? project.attachments.filter((entry) => entry.include).map((entry) => entry.id);
              patch({ contextAttachments: event.target.checked ? [...current, item.id] : current.filter((id) => id !== item.id) });
            }} />{item.name}</label>)}
          <label>{label("contextBudget")}<input type="number" min={0} step={1} value={asset.contextLimit ?? ""}
            onChange={(event) => patch({ contextLimit: Math.max(0, Math.trunc(event.target.valueAsNumber || 0)) || undefined })} /></label>
          <div className="product-actions"
            onDragOver={(event) => { if (event.dataTransfer.types.includes("Files")) event.preventDefault(); }}
            onDrop={(event) => {
              if (!event.dataTransfer.files.length) return;
              event.preventDefault();
              for (const file of event.dataTransfer.files) void attach(file);
            }}>
            <button type="button" onClick={() => { reloadAttachment.current = ""; attachmentFile.current?.click(); }}>{label("attachment")}</button>
            <button type="button" onClick={() => saveAttachment(label("textAttachment"), "", asset.id, "")}>{label("textAttachment")}</button>
          </div>
          <input type="file" hidden ref={attachmentFile} onChange={(event) => {
            const files = Array.from(event.target.files ?? []);
            if (reloadAttachment.current && files[0]) void attach(files[0], reloadAttachment.current);
            else for (const file of files) void attach(file);
            reloadAttachment.current = "";
            event.target.value = "";
          }} />
          {asset.attachments.map((item) => <AttachmentEditor key={item.id} item={item} t={t} count={count}
            budget={asset.contextLimit || asset.budget} available={available && !running} change={(value) => updateAttachment(item.id, value)}
            reload={() => { reloadAttachment.current = item.id; attachmentFile.current?.click(); }}
            remove={() => patch({ attachments: asset.attachments.filter((entry) => item.id !== entry.id) })}
            summarize={() => summarizeAttachment(item)} />)}
          {rendered?.context && <pre className="product-preview">{rendered.context}</pre>}
          {rendered?.references.length ? <details><summary>{t("product.metric.attachments")}</summary>
            <pre className="product-preview">{rendered.references.join("\n\n")}</pre></details> : null}
        </>}
        {inspector === "variables" && <>
          {asset.kind !== "template" && link("template")}
          <label>{t("product.variables.scope")}<select value={bindingScope}
            onChange={(event) => setBindingScope(event.target.value as BindingScope)}>
            {scopeOrder.map((id) => <option key={id} value={id}
              disabled={id !== "global" && id !== "task" && !asset[id]}>{t("product.variables.scope." + id)}</option>)}
          </select></label>
          <label>{t("product.variables.loadValues")}<select value="" onChange={(event) => {
            const item = store.assets.find((entry) => entry.id === event.target.value);
            if (item) patch({ values: { ...asset.values, ...item.values } });
          }}><option value="" />{store.assets.filter((item) => item.kind === "test" && item.id !== asset.id).map((item) =>
            <option key={item.id} value={item.id}>{item.title}</option>)}</select></label>
          <VariablesEditor variables={asset.variables} values={boundValues} change={(variables) => patch({ variables })}
            bind={(name, value) => {
              if (!name) return;
              if (bindingScope === "global") setStore((current) => ({ ...current, globals: { ...current.globals, [name]: value } }));
              else if (bindingAssetId) edit((item) => ({ ...item, values: { ...item.values, [name]: value } }), bindingAssetId);
            }} t={t} />
        </>}
        {inspector === "policy" && <>{link("profile")}{link("policy")}
          <label>{t("product.policy.preset")}<select value={asset.values.policyPreset ?? ""} onChange={(event) =>
            patch({ values: { ...asset.values, policyPreset: event.target.value } })}>
            <option value="">{t("product.editor.default")}</option>
            {policyPresets.map((id) => <option key={id} value={id}>{t("product.policy." + id)}</option>)}</select></label>
          <details className="product-fields">
            <summary>{t("product.editor.advanced")}</summary>
            <div className="product-fields">{policyFields.map((id) =>
              <label key={id}>{t("product.policy." + id)}<input value={asset.values[id] ?? ""} onChange={(event) =>
                patch({ values: { ...asset.values, [id]: event.target.value } })} /></label>)}</div>
          </details>
          {asset.kind !== "policy" && <button type="button" onClick={() => add(newAsset("policy", asset.title, {
            values: Object.fromEntries(["policyPreset", ...policyFields].map((id) => [id, asset.values[id] ?? ""])), body: asset.task,
          }))}>{t("product.policy.save")}</button>}
          <label>{label("objective")}<textarea value={asset.task} onChange={(event) => patch({ task: event.target.value })} /></label>
          <div className="product-actions">{["compress", "adapt"].map((item) => <button type="button" key={item} disabled={running || !available}
            onClick={() => void run(item, true)}>{t("product.op." + item)} · AI</button>)}</div>
        </>}
        {inspector === "analysis" && <>
          {localTokenizer && <button type="button" disabled={running || measuring} onClick={() => void measureTokens()}>
            {measuring ? t("product.loading") : t("product.metric.measure")}</button>}
          {currentMeasurement && <dl>
            {tokenRows.map((row, index) => <div key={row.key}><dt>{t("product.metric." + row.key)}</dt>
              <dd>{currentMeasurement[index]} {t("product.metric.raw")}</dd></div>)}
          </dl>}
          <label>{t("product.ai.estimatedTokens")}<select value={method} onChange={(event) => setMethod(event.target.value)}>
            <option value="bytes">UTF-8 ÷ 4</option><option value="words">Words × 1.4</option></select></label>
          <dl>{tokenRows.map(({ key, text }) => <div key={key}><dt>{t("product.metric." + key)}</dt><dd>{count(text)}</dd></div>)}</dl>
          {asset.sections.some((section) => section.active) && <details>
            <summary>{label("section")} · {t("product.ai.estimatedTokens")}</summary>
            <dl>{asset.sections.filter((section) => section.active).map((section) =>
              <div key={section.id}><dt>{section.title}</dt><dd>{count(section.body)}</dd></div>)}</dl>
          </details>}
          <label>{label("validateFormat")}<select value={format} onChange={(event) => setFormat(event.target.value as typeof format)}><option>json</option><option>yaml</option></select></label>
          <button type="button" onClick={() => {
            try { if (format === "json") JSON.parse(source); else if (parseDocument(source, { uniqueKeys: true }).errors.length) throw new Error("YAML"); setNotice("product.prompt.valid"); }
            catch { setNotice("product.export.invalid"); }
          }}>{label("validateFormat")}</button>
        </>}
        {width("inspector")}
      </aside>}
    </div>
    <p className="product-status" role="status">{storageFailed ? t("product.storage.failed") : notice ? t(notice) : running ? t("product.ai.running") :
      asset ? label("localSaved") + " · " + count(selectedText) + " " + t("product.ai.estimatedTokens") : ""}</p>
  </section>;
}
