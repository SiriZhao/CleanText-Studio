import { useEffect, useMemo, useRef, useState } from "react";
import { ArrowDownToLine, CheckCheck, ClipboardPaste, Copy, Ellipsis, Expand, FileText, FolderOpen,
  History, Maximize2, Minimize2, Minimize, PenLine, Redo2, SlidersHorizontal, Sparkles, Type, Undo2, Wand2, X } from "lucide-react";
import WorkspaceMenu from "./WorkspaceMenu";
import "./writing.css";
import type { PlatformAdapter } from "../platform";
import { generate, errorKey, type NativeModel } from "./native-intelligence";
import { usePersisted, type Translate } from "./persistence";
import { useWorkspaceData } from "./workspace-storage";
import ResizableSeparator from "./ResizableSeparator";
import { applyWritingSelection, defaultWritingProtections, estimateTokens, missingWritingProtection, prepareWritingRequest, proofreadingChange,
  writingDiff, writingInstructions, writingProtections, writingTools,
  type WritingDiffMode, type WritingParameters, type WritingProtection, type WritingTool } from "./writing-tools";

const initialParameters: WritingParameters = {
  instruction: "", language: "", style: "natural", intensity: "medium", audience: "", goal: "", length: "", structure: "",
};
const styles = ["natural", "professional", "business", "academic", "technical", "friendly", "direct", "accessible", "creative", "news", "social", "personal"];
const structures = {
  shorten: ["light", "deep", "summary", "keyPoints", "list"],
  expand: ["explanation", "argument", "wording", "transition", "outline", "paragraph"],
};
const commonTools = ["proofread", "polish", "shorten", "expand", "style"] as const;
const toolIcons = { proofread: CheckCheck, polish: Wand2, shorten: Minimize, expand: Expand, style: Type };
const commonToolSet = new Set<WritingTool>(commonTools);
const extraFields: Partial<Record<WritingTool, (keyof WritingParameters)[]>> = {
  style: ["audience", "goal"], shorten: ["length"], expand: ["length"], custom: ["style", "audience", "goal", "length", "structure"],
  list: ["structure"], paragraph: ["style", "audience"],
};

interface Version {
  id: string;
  original: string;
  snapshot: string;
  start: number;
  end: number;
  text: string;
  lost: number;
  model: string;
  tool: WritingTool;
  timestamp: string;
  usage?: Record<string, number>;
  protection?: { kinds: WritingProtection[]; vocabulary: string[] };
}
interface Draft {
  name?: string;
  currentId?: string;
  source: string;
  history: Version[];
  vocabulary: string;
  personalStyles: string[];
  rules: string[];
  protections?: WritingProtection[];
}
const initialDraft: Draft = { source: "", history: [], vocabulary: "", personalStyles: [], rules: [] };

interface Props {
  t: Translate;
  locale: string;
  platform: PlatformAdapter;
  models: NativeModel[];
  model: string;
  setModel: (value: string) => void;
  openModels: () => void;
  incoming?: { text: string; name: string; id: string };
  consumeIncoming: () => void;
  transfer: (text: string, name: string) => void;
  autoSave: boolean;
}

export default function WritingWorkspace({ t, locale, platform, models, model, setModel, openModels, incoming, consumeIncoming, transfer, autoSave }: Props) {
  const [draft, setDraft, storageError, storageReady] = useWorkspaceData("cleantext-writing-v1", initialDraft, autoSave);
  const [tool, setTool] = useState<WritingTool>("proofread");
  const [parameters, setParameters] = useState<Partial<Record<WritingTool, WritingParameters>>>({});
  const options = parameters[tool] ?? initialParameters;
  const web = platform.kind === "web";
  const [selectedOnly, setSelectedOnly] = useState(false);
  const [hasSelection, setHasSelection] = useState(false);
  const [stream, setStream] = useState("");
  const [edited, setEdited] = useState<string | undefined>();
  const [focusPane, setFocusPane] = useState<"source" | "result">("source");
  const [mode, setMode] = useState<"result" | "compare" | "diff">("result");
  const [granularity, setGranularity] = useState<WritingDiffMode>("words");
  const [accepted, setAccepted] = useState<Record<number, boolean>>({});
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [advanced, setAdvanced] = useState(false);
  const [focus, setFocus] = useState(false);
  const [split, setSplit, splitStorageError] = usePersisted("cleantext-writing-split", 50);
  const [maxTokens, setMaxTokens] = useState(2048);
  const [temperature, setTemperature] = useState(0.3);
  const lastTyping = useRef(0);
  const [past, setPast] = useState<string[]>([]);
  const [future, setFuture] = useState<string[]>([]);
  const source = useRef<HTMLTextAreaElement>(null);
  const file = useRef<HTMLInputElement>(null);
  const request = useRef<AbortController | null>(null);
  const transferId = useRef("");
  const version = draft.currentId === undefined ? draft.history[0] : draft.history.find((item) => item.id === draft.currentId);
  const stale = !!version && version.snapshot !== draft.source;
  const selectionMissing = selectedOnly && !hasSelection;
  const protections = draft.protections ?? defaultWritingProtections;
  const output = busy ? stream : edited ?? version?.text ?? "";
  const parts = useMemo(() => version && (mode === "diff" || Object.keys(accepted).length > 0) && !busy
    ? writingDiff(version.original, edited ?? version.text, granularity) : [], [version, mode, busy, edited, granularity]);
  const selectedOutput = parts.length
    ? parts.map((part, index) => accepted[index] === false ? part.original : part.replacement).join("") : output;
  const prevented = useMemo(() => {
    if (!version || busy) return false;
    if (selectedOutput === version.text) return version.lost > 0;
    if (!version.protection) return version.lost > 0;
    return missingWritingProtection(version.original, selectedOutput, version.protection.vocabulary, version.protection.kinds).length > 0;
  }, [busy, selectedOutput, version]);
  const available = models.some((item) => item.id === model && item.lifecycle === "ready");
  const showsParameters = tool === "polish" || !!extraFields[tool] || ["translate", "language"].includes(tool);
  const label = (key: string) => t("product.writing." + key);

  const updateSource = (value: string) => {
    lastTyping.current = 0;
    setNotice("");
    setHasSelection(false);
    setDraft((current) => ({ ...current, source: value }));
  };
  const rememberSource = (value: string) => {
    setPast((items) => [...items.slice(-29), draft.source]);
    setFuture([]);
    setSelectedOnly(false);
    updateSource(value);
  };
  function typeSource(value: string) {
    const now = Date.now();
    if (now - lastTyping.current > 900) setPast((items) => [...items.slice(-29), draft.source]);
    setFuture([]);
    updateSource(value);
    lastTyping.current = now;
  }
  const setting = (key: keyof WritingParameters, value: string) =>
    setParameters((values) => ({ ...values, [tool]: { ...options, [key]: value } }));
  function resetResult() {
    setEdited(undefined); setAccepted({}); setMode("result"); setNotice("");
  }
  function choose(id: string) {
    setDraft((current) => ({ ...current, currentId: id }));
    resetResult();
    setFocusPane("result");
  }
  function record(item: Version) {
    setDraft((current) => ({ ...current, currentId: item.id, history: [item, ...current.history].slice(0, 20) }));
    resetResult();
    setFocusPane("result");
  }
  useEffect(() => () => request.current?.abort(), []);
  useEffect(() => {
    const input = source.current;
    if (!input) return;
    const syncSelection = () => setHasSelection(input.selectionStart !== input.selectionEnd);
    input.addEventListener("select", syncSelection);
    input.addEventListener("selectionchange", syncSelection);
    return () => {
      input.removeEventListener("select", syncSelection);
      input.removeEventListener("selectionchange", syncSelection);
    };
  }, [storageReady]);
  useEffect(() => {
    if (storageReady && incoming && incoming.id !== transferId.current) {
      transferId.current = incoming.id;
      setDraft((current) => ({ ...current, source: incoming.text, name: incoming.name, currentId: "" }));
      consumeIncoming();
    }
  }, [incoming, setDraft, storageReady, consumeIncoming]);

  function passage() {
    if (!source.current || busy) return;
    const snapshot = draft.source;
    const start = selectedOnly ? source.current.selectionStart : 0;
    const end = selectedOnly ? source.current.selectionEnd : snapshot.length;
    const original = snapshot.slice(start, end);
    if (!original.trim()) { setNotice("product.writing.empty"); return; }
    return { original, snapshot, start, end };
  }

  function revise(value?: string) {
    const target = passage();
    if (!target) return;
    record({ ...target, id: crypto.randomUUID(), text: value ?? target.original, lost: 0,
      model: "", tool, timestamp: new Date().toISOString() });
  }

  function editResult(value: string) {
    if (!version) { revise(value); return; }
    if (version.model) setEdited(value);
    else setDraft((current) => ({ ...current,
      history: current.history.map((item) => item.id === version.id ? { ...item, text: value } : item) }));
    setAccepted({});
    setNotice("");
  }

  async function copyInstructions() {
    try {
      const instructions = writingInstructions(tool, options, protections, "clipboard");
      await platform.writeClipboardText(instructions);
      setNotice("status.copy_ok");
    } catch { setNotice("clipboardFailed"); }
  }

  async function run() {
    if (!available || request.current) return;
    const target = passage();
    if (!target) return;
    const { original, snapshot, start, end } = target;
    const vocabulary = draft.vocabulary.split(/\r?\n/).map((token) => token.trim()).filter(Boolean);
    const provider = models.find((item) => item.id === model)?.provider;
    const prepared = prepareWritingRequest(provider, original, tool, options, protections, vocabulary);
    if (!prepared) { setNotice("product.problem.sensitive"); return; }
    if (prepared.cloud && !window.confirm(t("product.ai.cloudConfirm"))) return;
    const controller = new AbortController();
    request.current = controller;
    setBusy(true); setNotice(""); setStream(""); setMode("result"); setFocusPane("result");
    try {
      const result = await generate(model, prepared.system, prepared.text,
        { segment: original.length > 5000, maxTokens, temperature }, controller.signal,
        (event) => { if (event.event === "delta" && event.text) setStream((value) => value + event.text); });
      const clean = prepared.restore(result.text);
      const item: Version = { id: crypto.randomUUID(), original, snapshot, start, end, text: clean.text,
        lost: clean.lost.length, model: result.modelId, tool, timestamp: new Date().toISOString(), usage: result.usage,
        protection: { kinds: protections, vocabulary } };
      record(item);
      setNotice(clean.lost.length ? "product.writing.protectionFailed" : "product.writing.generated");
    } catch (error) {
      setNotice(controller.signal.aborted ? "product.error.cancelled" : errorKey(error));
    } finally {
      request.current = null;
      setBusy(false);
    }
  }

  function apply() {
    if (!version || prevented) return;
    const revised = selectedOutput;
    const value = applyWritingSelection(draft.source, version.snapshot, version.start, version.end, revised);
    if (value === null) { setNotice("product.writing.stale"); return; }
    rememberSource(value);
    setFocusPane("source");
    setNotice("product.writing.applied");
  }

  async function importDocument(selection?: File) {
    try {
      const selected = selection ? { id: crypto.randomUUID(), name: selection.name, file: selection } :
        (await platform.pickDocuments?.(false, t("conversion.open")))?.[0];
      if (!selected) return;
      try {
        rememberSource((await platform.importDocument(selected)).text);
        setDraft((current) => ({ ...current, name: selected.name, currentId: "" }));
        resetResult();
      }
      finally { platform.releaseDocument?.(selected.id); }
    } catch { setNotice("status.file_open_failed"); }
  }

  async function clipboard(read: boolean, text = selectedOutput) {
    try {
      if (read) rememberSource(await platform.readClipboardText());
      else await platform.writeClipboardText(text);
      setNotice(read ? "" : "status.copy_ok");
    } catch { setNotice("clipboardFailed"); }
  }

  async function save(text: string, format: "txt" | "md" | "docx") {
    try {
      if (await platform.saveDocument(text, format)) setNotice("workspace.exported");
    } catch { setNotice("workspace.export_failed"); }
  }

  function step(backward: boolean) {
    const stack = backward ? past : future;
    const value = stack.at(-1);
    if (value === undefined) return;
    if (backward) {
      setPast(stack.slice(0, -1)); setFuture((items) => [...items, draft.source]);
    } else {
      setFuture(stack.slice(0, -1)); setPast((items) => [...items, draft.source]);
    }
    updateSource(value);
  }

  const field = (name: keyof WritingParameters) => <label key={name}>
    {t("product.writing." + name)}
    <input value={options[name]} onChange={(event) => setting(name, event.target.value)} />
  </label>;
  const segmenter = useMemo(() => typeof Intl.Segmenter === "function"
    ? new Intl.Segmenter(locale.replace("_", "-"), { granularity: "word" }) : undefined, [locale]);
  const stats = (value: string) => {
    let characters = 0;
    for (const _character of value) characters += 1;
    let words = 0;
    if (segmenter) {
      for (const word of segmenter.segment(value)) if (word.isWordLike) words += 1;
    } else words = value.match(/\S+/gu)?.length ?? 0;
    return t("product.editor.metrics", { characters, words, tokens: estimateTokens(value) });
  };
  const sourceStats = useMemo(() => stats(draft.source), [draft.source, segmenter, t]);
  const outputStats = useMemo(() => stats(selectedOutput), [selectedOutput, segmenter, t]);

  if (!storageReady) return <p className="product-loading" role="status">{t("product.loading")}</p>;
  const canRevise = !!draft.source.trim() && !selectionMissing && !busy;
  const canUseResult = !!selectedOutput && !busy && !prevented;
  const focusButton = <button type="button" className="quiet-button writing-focus" onClick={() => {
    setFocusPane("source"); setFocus(!focus);
  }} aria-pressed={focus} title={t("product.editor.focus")} aria-label={t("product.editor.focus")}>
    {focus ? <Minimize2 size={16} /> : <Maximize2 size={16} />}<span>{t("product.editor.focus")}</span>
  </button>;
  const downloads = (text: string) => (["txt", "md", "docx"] as const).map((format) =>
    <button key={format} type="button" disabled={!text} onClick={() => void save(text, format)}>
      <ArrowDownToLine size={15} />{t("workspace.export")} {format.toUpperCase()}</button>);
  const changed = parts.filter((part) => part.changed).length;
  const applied = stale && draft.source === applyWritingSelection(version.snapshot, version.snapshot, version.start, version.end, selectedOutput);
  const status = storageError || splitStorageError ? "product.storage.failed" : prevented ? "product.writing.protectionFailed"
    : busy ? "product.ai.running" : notice && notice !== "product.writing.protectionFailed" ? notice
    : applied ? "product.writing.applied" : stale ? "product.writing.stale" : selectionMissing ? "product.writing.selectionHint" : "";
  return <div className="product-page writing-page">
    <header className="product-bar writing-header">
      <h1>{label("title")}</h1>
      {focus && <div className="product-tabs segmented">
        {(["source", "result"] as const).map((pane) => <button key={pane} type="button" aria-pressed={pane === focusPane}
          onClick={() => setFocusPane(pane)}>{t("workspace." + pane)}</button>)}
      </div>}
      <div className="writing-model-controls">
        {!web && <>
          <select aria-label={t("product.ai.inference")} value={model} disabled={busy} onChange={(event) => setModel(event.target.value)}>
            <option value="">{t("product.ai.select")}</option>
            {models.map((item) => <option key={item.id} value={item.id} disabled={item.lifecycle !== "ready"}>{item.name}</option>)}
          </select>
          <button type="button" className="quiet-button" onClick={openModels} disabled={busy}>{t("product.ai.configure")}</button>
        </>}
        {focusButton}
        <button type="button" className="quiet-button" aria-expanded={advanced} aria-controls="writing-settings"
          aria-label={t("product.editor.advanced")} title={t("product.editor.advanced")} onClick={() => setAdvanced(!advanced)}>
          <SlidersHorizontal size={16} /><span>{t("product.editor.advanced")}</span>
        </button>
      </div>
    </header>
    {advanced && <div className="writing-advanced" id="writing-settings">
      <fieldset className="product-protections">
        <legend>{t("product.writing.protection.title")}</legend>
        <div className="product-protection-options">
          {writingProtections.map((kind) => <label key={kind}>
            <input type="checkbox" checked={protections.includes(kind)} onChange={(event) => {
              const enabled = event.target.checked;
              setDraft((current) => {
                const previous = current.protections ?? defaultWritingProtections;
                return { ...current, protections: enabled ? [...previous, kind] : previous.filter((item) => item !== kind) };
              });
            }} />{t("product.writing.protection." + kind)}
          </label>)}
        </div>
        <small>{t("product.writing.protection.guidance")}</small>
        {protections.includes("vocabulary") && <label>{t("product.writing.vocabulary")}
          <textarea rows={2} value={draft.vocabulary} onChange={(event) => {
            const vocabulary = event.target.value; setDraft((current) => ({ ...current, vocabulary }));
          }} />
        </label>}
      </fieldset>
      <div className="product-params">
        {!web && <>
          <label>{t("product.ai.temperature")}<input type="number" min="0" max="1" step="0.1" value={temperature}
            onChange={(event) => setTemperature(event.target.valueAsNumber || 0)} /></label>
          <label>{t("product.ai.maxTokens")}<input type="number" min="128" max="4096" value={maxTokens}
            onChange={(event) => setMaxTokens(event.target.valueAsNumber || 128)} /></label>
        </>}
        {field("instruction")}
        {draft.rules.length > 0 && <select aria-label={label("rules")} value="" onChange={(event) => setting("instruction", event.target.value)}>
          <option value="" disabled>{label("rules")}</option>{draft.rules.map((rule) => <option key={rule}>{rule}</option>)}
        </select>}
        <div className="product-actions">
          <button type="button" disabled={!options.instruction.trim()} onClick={() => setDraft((current) =>
            ({ ...current, rules: [...new Set([...current.rules, options.instruction.trim()])] }))}>{label("saveRule")}</button>
          <button type="button" disabled={!options.instruction.trim()} onClick={() => setDraft((current) =>
            ({ ...current, personalStyles: [...new Set([...current.personalStyles, options.instruction.trim()])] }))}>{label("saveStyle")}</button>
        </div>
      </div>
    </div>}
    <div className="writing-tools">
      <div className="writing-taskbar">
        <div className="product-tabs" role="group" aria-label={label("tools")}>
          {commonTools.map((id) => {
            const Icon = toolIcons[id];
            return <button type="button" key={id} aria-pressed={id === tool} disabled={busy}
              onClick={() => { setTool(id); setNotice(""); }}><Icon size={16} />{t("product.tool." + id)}</button>;
          })}
          <select aria-label={label("more")} value={commonToolSet.has(tool) ? "" : tool} disabled={busy}
            data-active={!commonToolSet.has(tool)} onChange={(event) => {
              if (event.target.value) { setTool(event.target.value as WritingTool); setNotice(""); }
            }}>
            <option value="" disabled>{label("more")}</option>
            {writingTools.filter((id) => !commonToolSet.has(id)).map((id) => <option value={id} key={id}>{t("product.tool." + id)}</option>)}
          </select>
        </div>
        {web ? <button type="button" className="product-primary" title={label("taskHint")} onClick={() => void copyInstructions()}>
          <Copy size={16} />{label("copyInstruction")}</button> :
          busy ? <button type="button" onClick={() => request.current?.abort()}><X size={16} />{t("dialog.cancel")}</button> :
          <button className="product-primary" type="button" disabled={!available || !canRevise} onClick={() => void run()}>
            <Sparkles size={16} />{t(version?.model && !stale && version.tool === tool ? "product.writing.regenerate" : "product.ai.generate")}</button>}
      </div>
      {(showsParameters || options.instruction) && <div className="product-params writing-parameters">
        {tool === "style" && <label>{label("style")}<select value={options.style} onChange={(event) => setting("style", event.target.value)}>
          {styles.map((name) => <option value={name} key={name}>{t("product.style." + name)}</option>)}
          {draft.personalStyles.map((name) => <option value={name} key={name}>{name}</option>)}
        </select></label>}
        {tool === "polish" && <label>{label("intensity")}<select value={options.intensity} onChange={(event) => setting("intensity", event.target.value)}>
          {["light", "medium", "deep"].map((name) => <option value={name} key={name}>{t("product.intensity." + name)}</option>)}
        </select></label>}
        {(tool === "shorten" || tool === "expand") && <label>{label("structure")}<select value={options.structure}
          onChange={(event) => setting("structure", event.target.value)}>
          <option value="">{t("product.editor.default")}</option>{structures[tool].map((name) => <option value={name} key={name}>
            {t("product.structure." + name)}</option>)}
        </select></label>}
        {(extraFields[tool] ?? []).map(field)}
        {["translate", "language", "style", "custom"].includes(tool) && field("language")}
        {!advanced && (options.instruction || tool === "custom" || tool === "style" && options.style === "personal") && field("instruction")}
      </div>}
    </div>
    <div className={"product-split" + (focus ? " product-focus" : "")} style={{ "--product-split": split + "%" } as React.CSSProperties}>
      <section className="product-pane writing-source" hidden={focus && focusPane !== "source"}>
        <header><h2><FileText size={17} />{t("workspace.source")}</h2><div className="product-actions">
          <button type="button" className="quiet-button" disabled={busy}
            onClick={() => web ? file.current?.click() : void importDocument()}><FolderOpen size={16} />{t("conversion.open")}</button>
          <button type="button" className="quiet-button" disabled={busy} onClick={() => void clipboard(true)}>
            <ClipboardPaste size={16} />{t("action.paste")}</button>
          <WorkspaceMenu label={label("more")} icon={<Ellipsis size={18} />}>
            <button type="button" disabled={!draft.source} onClick={() => void clipboard(false, draft.source)}>{t("action.copy")}</button>
            <button type="button" disabled={!canRevise} onClick={() => revise()}>{label("revise")}</button>
            {downloads(draft.source)}
            <button type="button" disabled={busy || !draft.source} onClick={() => rememberSource("")}>{t("action.clear")}</button>
            <button type="button" disabled={!version || busy} onClick={() => version && rememberSource(version.snapshot)}>{label("restore")}</button>
          </WorkspaceMenu>
        </div></header>
        <input ref={file} type="file" hidden accept=".md,.txt,.docx" onChange={(event) => {
          if (event.target.files?.[0]) void importDocument(event.target.files[0]); event.target.value = "";
        }} />
        <textarea ref={source} aria-label={t("workspace.source")} value={draft.source} dir="auto" spellCheck={false}
          placeholder={t("conversion.placeholder")}
          onChange={(event) => typeSource(event.target.value)}
          onBlur={() => { lastTyping.current = 0; }}
          onKeyDown={(event) => {
            if (busy || !(event.ctrlKey || event.metaKey) || event.nativeEvent.isComposing) return;
            const key = event.key.toLowerCase();
            if (key === "z" || key === "y") {
              event.preventDefault();
              step(key === "z" && !event.shiftKey);
            }
          }} />
        <footer>
          <span>{sourceStats}</span>
          <div className="product-actions">
            {(hasSelection || selectedOnly) && <label className="writing-selection"><input type="checkbox" checked={selectedOnly}
              disabled={busy} onChange={(event) => setSelectedOnly(event.target.checked)} />{label("selection")}</label>}
            {([true, false] as const).map((back) => {
              const name = t(back ? "product.editor.undo" : "product.editor.redo");
              return <button key={name} type="button" className="quiet-button" title={name} aria-label={name}
                disabled={!(back ? past : future).length || busy} onClick={() => step(back)}>
                {back ? <Undo2 size={16} /> : <Redo2 size={16} />}</button>;
            })}
          </div>
        </footer>
      </section>
      {!focus && <ResizableSeparator label={t("workspace.resize_panes")} value={split} onChange={setSplit} />}
      <section className="product-pane writing-result" hidden={focus && focusPane !== "result"}>
        <header>
          {version && !busy ? <div className="product-tabs segmented" role="group" aria-label={t("workspace.result")}>
            {(["result", "compare", "diff"] as const).map((name) => <button key={name} type="button" aria-pressed={name === mode}
              onClick={() => setMode(name)}>{t(name === "result" ? "workspace.result" : "product.editor." + name)}</button>)}
          </div> : <h2><PenLine size={17} />{t("workspace.result")}</h2>}
          {!!draft.history.length && <label className="writing-history" title={t("product.editor.history")}>
            <History size={17} /><select aria-label={t("product.editor.history")} disabled={busy} value={version?.id ?? ""}
              onChange={(event) => choose(event.target.value)}>
              <option value="">{label("manual")}</option>
              {draft.history.map((item) => <option value={item.id} key={item.id}>
                {item.model ? t("product.tool." + item.tool) : label("manual")} · {new Date(item.timestamp).toLocaleString(locale.replace("_", "-"))}
              </option>)}
            </select>
          </label>}
        </header>
        {mode === "result" || !version || busy ? <div className="writing-output">
          <textarea aria-label={t("workspace.result")} dir="auto" value={selectedOutput} readOnly={busy || (!version && !canRevise)}
            placeholder={busy ? t("product.ai.running") : ""} onChange={(event) => editResult(event.target.value)} />
          {!version && !busy && <div className="writing-empty">
            <div className="writing-mark"><PenLine size={24} /></div>
            <h3>{t("workspace.empty_result")}</h3>
            <p>{label("resultHint")}</p>
            {canRevise && <button type="button" onClick={() => revise()}>{label("revise")}</button>}
          </div>}
        </div> : mode === "compare" ? <div className="product-compare">
          <h3>{t("workspace.source")}</h3><pre dir="auto">{version.original}</pre>
          <h3>{t("workspace.result")}</h3><pre dir="auto">{selectedOutput}</pre>
        </div> :
          <div className="product-diff">
            <div className="writing-review">
              <select aria-label={t("product.editor.diff")} value={granularity} onChange={(event) => {
                if (selectedOutput !== output) editResult(selectedOutput);
                setGranularity(event.target.value as WritingDiffMode);
                setAccepted({});
              }}>
                <option value="characters">{t("product.editor.characters")}</option><option value="words">{t("product.editor.words")}</option>
                <option value="paragraphs">{t("product.editor.lines")}</option>
              </select>
              <span>{t("product.editor.accept")} · {changed - Object.values(accepted).filter((value) => !value).length}/{changed}</span>
            </div>
            <div className="writing-changes" dir="auto">
              {parts.map((part, index) => {
                if (!part.changed) return part.original;
                const description = version.tool === "proofread" && version.model
                  ? label("change." + proofreadingChange(part.original, part.replacement)) : t("product.editor.accept");
                return <label key={index} className="writing-change" title={description} data-accepted={accepted[index] !== false}>
                  <input type="checkbox" checked={accepted[index] !== false} aria-label={t("product.editor.accept")}
                    aria-description={description + " · " + part.original + " → " + part.replacement} onChange={(event) => {
                      const value = event.target.checked; setAccepted((items) => ({ ...items, [index]: value }));
                    }} />
                  {part.original && <del>{part.original}</del>}{part.original && part.replacement && <span>→</span>}
                  {part.replacement && <ins>{part.replacement}</ins>}
                </label>;
              })}
            </div>
          </div>}
        {(version || busy) && <footer>
          <span>{outputStats}{!busy && version?.usage?.completion_tokens != null ? " · " + t("product.ai.actualTokens", { count: version.usage.completion_tokens }) : ""}</span>
          <div className="product-actions writing-result-actions">
            <button type="button" className="quiet-button" disabled={!canUseResult} onClick={() => void clipboard(false)}>
              <Copy size={15} />{t("action.copy")}</button>
            <button className="product-primary" type="button" disabled={!canUseResult || stale || selectedOutput === version?.original}
              onClick={apply}>{t("product.editor.apply")}</button>
            <WorkspaceMenu className="menu-up" label={t("workspace.export")} icon={<ArrowDownToLine size={17} />}>
              {downloads(canUseResult ? selectedOutput : "")}
              <button type="button" disabled={!canUseResult} onClick={() => transfer(selectedOutput, draft.name ?? "")}>{label("toConverter")}</button>
            </WorkspaceMenu>
          </div>
        </footer>}
      </section>
    </div>
    <div className="writing-status">
      {!available && <span className="writing-model-state">{t(web ? "product.ai.web" : "product.ai.unavailable")}</span>}
      <p role="status" className="product-status">{status ? t(status) : ""}</p>
    </div>
  </div>;
}
