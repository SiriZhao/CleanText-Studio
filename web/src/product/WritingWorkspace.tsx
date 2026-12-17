import { useEffect, useMemo, useRef, useState } from "react";
import type { PlatformAdapter } from "../platform";
import { generate, errorKey, type NativeModel } from "./native-intelligence";
import { usePersisted, type Translate } from "./persistence";
import { useWorkspaceData } from "./workspace-storage";
import ResizableSeparator from "./ResizableSeparator";
import { applyWritingSelection, defaultWritingProtections, estimateTokens, missingWritingProtection, prepareWritingRequest, proofreadingChange,
  writingDiff, writingProtections, writingTools,
  type WritingDiffMode, type WritingParameters, type WritingProtection, type WritingTool } from "./writing-tools";

const initialParameters: WritingParameters = {
  instruction: "", language: "", style: "natural", intensity: "medium", audience: "", goal: "", length: "", structure: "",
};
const styles = ["natural", "professional", "business", "academic", "technical", "friendly", "direct", "accessible", "creative", "news", "social", "personal"];
const structures = {
  shorten: ["light", "deep", "summary", "keyPoints", "list"],
  expand: ["explanation", "argument", "wording", "transition", "outline", "paragraph"],
};
const commonTools: WritingTool[] = ["proofread", "polish", "shorten", "expand", "style"];
const commonToolSet = new Set(commonTools);
const extraFields: Partial<Record<WritingTool, (keyof WritingParameters)[]>> = {
  style: ["audience", "goal"], shorten: ["length"], expand: ["length"], custom: ["style", "audience", "goal", "length", "structure"],
  list: ["structure"], paragraph: ["style"],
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
  transfer: (text: string) => void;
  autoSave: boolean;
}

export default function WritingWorkspace({ t, locale, platform, models, model, setModel, openModels, incoming, transfer, autoSave }: Props) {
  const [draft, setDraft, storageError, storageReady] = useWorkspaceData("cleantext-writing-v1", initialDraft, autoSave);
  const [tool, setTool] = useState<WritingTool>("proofread");
  const [options, setOptions] = useState(initialParameters);
  const [selectedOnly, setSelectedOnly] = useState(false);
  const [active, setActive] = useState("");
  const [stream, setStream] = useState("");
  const [edited, setEdited] = useState<string | undefined>();
  const [historyView, showHistory] = useState(false);
  const [mode, setMode] = useState<"result" | "compare" | "diff">("result");
  const [granularity, setGranularity] = useState<WritingDiffMode>("words");
  const [accepted, setAccepted] = useState<Record<number, boolean>>({});
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [focus, setFocus] = useState(false);
  const [split, setSplit, splitStorageError] = usePersisted("cleantext-writing-split", 50);
  const [maxTokens, setMaxTokens] = useState(2048);
  const [temperature, setTemperature] = useState(0.3);
  const [past, setPast] = useState<string[]>([]);
  const [future, setFuture] = useState<string[]>([]);
  const source = useRef<HTMLTextAreaElement>(null);
  const file = useRef<HTMLInputElement>(null);
  const request = useRef<AbortController | null>(null);
  const transferId = useRef("");
  const version = draft.history.find((item) => item.id === active) ?? draft.history[0];
  const protections = draft.protections ?? defaultWritingProtections;
  const output = busy ? stream : edited ?? version?.text ?? "";
  const parts = useMemo(() => version && mode !== "result" && !busy
    ? writingDiff(version.original, edited ?? version.text, granularity) : [], [version, mode, busy, edited, granularity]);
  const selectedOutput = mode === "diff" && parts.length
    ? parts.map((part, index) => accepted[index] === false ? part.original : part.replacement).join("") : output;
  const prevented = useMemo(() => {
    if (!version || busy) return false;
    if (selectedOutput === version.text) return version.lost > 0;
    if (!version.protection) return version.lost > 0;
    return missingWritingProtection(version.original, selectedOutput, version.protection.vocabulary, version.protection.kinds).length > 0;
  }, [busy, selectedOutput, version]);
  const available = models.some((item) => item.id === model && item.lifecycle === "ready");
  const showsParameters = tool === "style" || tool === "polish" || tool === "shorten" || tool === "expand"
    || (extraFields[tool]?.length ?? 0) > 0 || ["translate", "language", "custom"].includes(tool) || draft.rules.length > 0;

  const updateSource = (value: string) => setDraft((current) => ({ ...current, source: value }));
  const rememberSource = (value: string) => {
    setPast((items) => [...items.slice(-29), draft.source]);
    setFuture([]);
    updateSource(value);
  };
  const setting = (key: keyof WritingParameters, value: string) => setOptions((values) => ({ ...values, [key]: value }));
  const choose = (item: Version) => { setActive(item.id); setEdited(undefined); setAccepted({}); };
  useEffect(() => () => request.current?.abort(), []);
  useEffect(() => {
    if (incoming && incoming.id !== transferId.current) {
      transferId.current = incoming.id;
      setDraft((current) => ({ ...current, source: incoming.text }));
    }
  }, [incoming, setDraft]);

  async function run() {
    if (!available || !source.current || busy) return;
    const snapshot = draft.source;
    const start = selectedOnly ? source.current.selectionStart : 0;
    const end = selectedOnly ? source.current.selectionEnd : snapshot.length;
    const original = snapshot.slice(start, end);
    if (!original.trim()) { setNotice("product.writing.empty"); return; }
    const vocabulary = draft.vocabulary.split(/\r?\n/).map((token) => token.trim()).filter(Boolean);
    const provider = models.find((item) => item.id === model)?.provider;
    const prepared = prepareWritingRequest(provider, original, tool, options, protections, vocabulary);
    if (!prepared) { setNotice("product.problem.sensitive"); return; }
    if (prepared.cloud && !window.confirm(t("product.ai.cloudConfirm"))) return;
    const controller = new AbortController();
    request.current = controller;
    setBusy(true); setNotice(""); setStream(""); setMode("result");
    try {
      const result = await generate(model, prepared.system, prepared.text,
        { segment: original.length > 5000, maxTokens, temperature }, controller.signal,
        (event) => { if (event.event === "delta" && event.text) setStream((value) => value + event.text); });
      const clean = prepared.restore(result.text);
      const item: Version = { id: crypto.randomUUID(), original, snapshot, start, end, text: clean.text,
        lost: clean.lost.length, model: result.modelId, tool, timestamp: new Date().toISOString(), usage: result.usage,
        protection: { kinds: protections, vocabulary } };
      setDraft((current) => ({ ...current, history: [item, ...current.history].slice(0, 20) }));
      choose(item);
      setNotice(clean.lost.length ? "product.writing.protectionFailed" : "product.writing.generated");
    } catch (error) {
      setNotice(controller.signal.aborted ? "product.error.cancelled" : errorKey(error));
    } finally {
      request.current = null;
      setBusy(false);
    }
  }

  function apply(partial: boolean) {
    if (!version || prevented) return;
    const revised = partial ? selectedOutput : output;
    const value = applyWritingSelection(draft.source, version.snapshot, version.start, version.end, revised);
    if (value === null) { setNotice("product.writing.stale"); return; }
    rememberSource(value);
    setNotice("product.writing.applied");
  }

  async function importDocument(selection?: File) {
    try {
      const selected = selection ? { id: crypto.randomUUID(), name: selection.name, file: selection } :
        (await platform.pickDocuments?.(false, t("conversion.open")))?.[0];
      if (!selected) return;
      try { rememberSource((await platform.importDocument(selected)).text); }
      finally { platform.releaseDocument?.(selected.id); }
    } catch { setNotice("status.file_open_failed"); }
  }

  async function clipboard(read: boolean) {
    try {
      if (read) rememberSource(await platform.readClipboardText());
      else await platform.writeClipboardText(selectedOutput);
      setNotice(read ? "" : "status.copy_ok");
    } catch { setNotice("clipboardFailed"); }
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
  const outputStats = useMemo(() => stats(output), [output, segmenter, t]);

  if (!storageReady) return <p className="product-loading" role="status">{t("product.loading")}</p>;
  return <div className="product-page writing-page">
    <header className="product-bar writing-header">
      <h1>{t("product.writing.title")}</h1>
      <div className="writing-model-controls">
        <label className="writing-model-select"><span className="writing-model-label">{t("product.ai.inference")}</span><select aria-label={t("product.ai.inference")} value={model} disabled={busy} onChange={(event) => setModel(event.target.value)}>
          <option value="">{t("product.ai.select")}</option>
          {models.map((item) => <option key={item.id} value={item.id}>{item.name}{item.lifecycle !== "ready" ? " · " + t("product.ai.unavailable") : ""}</option>)}
        </select></label>
        {!available && <span className="writing-model-state" role="status" data-ready="false">{t(platform.kind === "web" ? "product.ai.web" : "product.ai.choose")}</span>}
        <button type="button" className="writing-model-setup" onClick={openModels}>{t("product.ai.configure")}</button>
        <button type="button" className="writing-focus-desktop" onClick={() => setFocus(!focus)} aria-pressed={focus}>{t("product.editor.focus")}</button>
      </div>
    </header>
    <div className="writing-taskbar">
      <div className="product-tabs" aria-label={t("product.writing.tools")}>
      {commonTools.map((id) => <button type="button" key={id} aria-pressed={id === tool} onClick={() => {
        setTool(id);
        setting("structure", "");
      }}>
        {t("product.tool." + id)}</button>)}
      <select aria-label={t("product.writing.more")} value={commonToolSet.has(tool) ? "" : tool} onChange={(event) => {
        if (event.target.value) setTool(event.target.value as WritingTool);
      }}>
        <option value="">{t("product.writing.more")}</option>
        {writingTools.filter((id) => !commonToolSet.has(id)).map((id) => <option value={id} key={id}>{t("product.tool." + id)}</option>)}
      </select>
      </div>
      <button className="product-primary" type="button" disabled={!available || busy || !draft.source.trim()} onClick={() => void run()}>
        {t(version ? "product.writing.regenerate" : "product.ai.generate")}</button>
      {busy && <button type="button" onClick={() => request.current?.abort()}>{t("dialog.cancel")}</button>}
    </div>
    {!focus && showsParameters && <div className="product-params">
      {tool === "style" && <label>{t("product.writing.style")}<select aria-label={t("product.writing.style")} value={options.style} onChange={(event) => setting("style", event.target.value)}>
        {styles.map((name) => <option value={name} key={name}>{t("product.style." + name)}</option>)}
        {draft.personalStyles.map((name) => <option value={name} key={name}>{name}</option>)}
      </select></label>}
      {tool === "polish" && <label>{t("product.writing.intensity")}<select aria-label={t("product.writing.intensity")} value={options.intensity} onChange={(event) => setting("intensity", event.target.value)}>
        {["light", "medium", "deep"].map((name) => <option value={name} key={name}>{t("product.intensity." + name)}</option>)}
      </select></label>}
      {(tool === "shorten" || tool === "expand") && <label>{t("product.writing.structure")}<select aria-label={t("product.writing.structure")} value={options.structure} onChange={(event) => setting("structure", event.target.value)}>
        <option value="">{t("product.editor.default")}</option>{structures[tool].map((name) => <option value={name} key={name}>
          {t("product.structure." + name)}</option>)}
      </select></label>}
      {(extraFields[tool] ?? []).map(field)}
      {["translate", "language", "style", "custom"].includes(tool) && field("language")}
      {(tool === "custom" || tool === "style" && options.style === "personal") && field("instruction")}
      {draft.rules.length > 0 && <select aria-label={t("product.writing.rules")} value="" onChange={(event) => setting("instruction", event.target.value)}>
        <option value="" disabled>{t("product.writing.rules")}</option>{draft.rules.map((rule) => <option key={rule}>{rule}</option>)}
      </select>}
    </div>}
    <details className="writing-advanced">
      <summary>{t("product.editor.advanced")}</summary>
      <button type="button" className="writing-focus-mobile" onClick={() => setFocus(!focus)} aria-pressed={focus}>{t("product.editor.focus")}</button>
      <div className="product-params">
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
      <label>{t("product.ai.temperature")}<input type="number" min="0" max="1" step="0.1" value={temperature} onChange={(event) => setTemperature(event.target.valueAsNumber || 0)} /></label>
      <label>{t("product.ai.maxTokens")}<input type="number" min="128" max="4096" value={maxTokens} onChange={(event) => setMaxTokens(event.target.valueAsNumber || 128)} /></label>
      <button type="button" disabled={!options.instruction.trim()} onClick={() => setDraft((current) =>
        ({ ...current, rules: [...new Set([...current.rules, options.instruction.trim()])] }))}>{t("product.writing.saveRule")}</button>
      <button type="button" disabled={!options.instruction.trim()} onClick={() => setDraft((current) =>
        ({ ...current, personalStyles: [...new Set([...current.personalStyles, options.instruction.trim()])] }))}>{t("product.writing.saveStyle")}</button>
      </div>
    </details>
    <div className={"product-split" + (focus ? " product-focus" : "")} style={{ "--product-split": split + "%" } as React.CSSProperties}>
      <section className="product-pane">
        <header><h2>{t("workspace.source")}</h2><div className="product-actions">
          <button type="button" disabled={busy} onClick={() => platform.kind === "desktop" ? void importDocument() : file.current?.click()}>{t("conversion.open")}</button>
          <label className="writing-selection"><input type="checkbox" checked={selectedOnly} disabled={busy}
            onChange={(event) => setSelectedOnly(event.target.checked)} />{t("product.writing.selection")}</label>
          <details className="writing-pane-menu">
            <summary>{t("product.writing.more")}</summary>
            <div className="writing-menu-content">
              <button type="button" disabled={busy} onClick={() => void clipboard(true)}>{t("action.paste")}</button>
              <button type="button" disabled={busy || !draft.source} onClick={() => rememberSource("")}>{t("action.clear")}</button>
              <button type="button" disabled={!past.length || busy} onClick={() => step(true)}>{t("product.editor.undo")}</button>
              <button type="button" disabled={!future.length || busy} onClick={() => step(false)}>{t("product.editor.redo")}</button>
              <button type="button" disabled={!version || busy} onClick={() => version && rememberSource(version.snapshot)}>{t("product.writing.restore")}</button>
            </div>
          </details>
        </div></header>
        <input ref={file} type="file" hidden accept=".md,.txt,.docx" onChange={(event) => {
          if (event.target.files?.[0]) void importDocument(event.target.files[0]); event.target.value = "";
        }} />
        <textarea ref={source} aria-label={t("workspace.source")} value={draft.source} dir="auto" spellCheck={false}
          onChange={(event) => updateSource(event.target.value)} />
        <footer>{sourceStats}</footer>
      </section>
      {!focus && <ResizableSeparator label={t("workspace.resize_panes")} value={split} onChange={setSplit} />}
      <section className="product-pane">
        <header><h2>{t("workspace.result")}</h2><div className="product-tabs">
          {(["result", "compare", "diff"] as const).map((name) => <button key={name} type="button" aria-pressed={name === mode}
            onClick={() => setMode(name)}>{t(name === "result" ? "workspace.result" : "product.editor." + name)}</button>)}
        </div></header>
        {mode === "result" || !version || busy ? <textarea aria-label={t("workspace.result")} dir="auto"
          value={output} readOnly={busy} onChange={(event) => { setEdited(event.target.value); setAccepted({}); }} /> :
          mode === "compare" ? <div className="product-compare"><pre>{version.original}</pre><pre>{output}</pre></div> :
            <div className="product-diff">
              <select aria-label={t("product.editor.diff")} value={granularity} onChange={(event) => {
                setGranularity(event.target.value as typeof granularity);
                setAccepted({});
              }}>
                <option value="characters">{t("product.editor.characters")}</option><option value="words">{t("product.editor.words")}</option>
                <option value="paragraphs">{t("product.editor.lines")}</option>
              </select>
              {parts.map((part, index) => part.changed ? <span key={index} className="diff-change">
                <del>{part.original}</del><ins>{part.replacement}</ins>
                {version.tool === "proofread" && <small>{t("product.writing.change." + proofreadingChange(part.original, part.replacement))}</small>}
                <label><input type="checkbox" checked={accepted[index] !== false} onChange={(event) => {
                  const value = event.target.checked; setAccepted((items) => ({ ...items, [index]: value }));
                }} />{t("product.editor.accept")}</label>
              </span> : <span key={index}>{part.original}</span>)}
            </div>}
        <footer className="writing-result-footer">
          <span>{outputStats} {version?.usage?.completion_tokens != null ? " · " + t("product.ai.actualTokens", { count: version.usage.completion_tokens }) : ""}</span>
          <div className="writing-result-actions">
            <button type="button" disabled={!output || busy || prevented} onClick={() => void clipboard(false)}>{t("action.copy")}</button>
            <button className="product-primary" type="button" disabled={!output || busy || prevented} onClick={() => apply(mode === "diff")}>{t("product.editor.apply")}</button>
            <select aria-label={t("workspace.export")} value="" disabled={!output || busy || prevented} onChange={(event) => {
              const format = event.target.value as "txt" | "md" | "docx";
              void platform.saveDocument(selectedOutput, format).then((saved) => { if (saved) setNotice("workspace.exported"); }).catch(() => setNotice("workspace.export_failed"));
            }}><option value="" disabled>{t("workspace.export")}</option><option>txt</option><option>md</option><option>docx</option></select>
            <details className="writing-pane-menu writing-result-menu">
              <summary>{t("product.writing.more")}</summary>
              <div className="writing-menu-content">
                <button type="button" disabled={!output || busy || prevented} onClick={() => transfer(selectedOutput)}>{t("product.writing.toConverter")}</button>
                <button type="button" aria-expanded={historyView} onClick={() => showHistory(!historyView)}>{t("product.editor.history")}</button>
              </div>
            </details>
          </div>
        </footer>
        {historyView && <div className="writing-history" aria-label={t("product.editor.history")}>{draft.history.map((item) => <button type="button" key={item.id}
          onClick={() => choose(item)}>{t("product.tool." + item.tool)} · {new Date(item.timestamp).toLocaleString()}</button>)}</div>}
      </section>
    </div>
    <p role="status" className="product-status">{storageError || splitStorageError ? t("product.storage.failed") :
      prevented ? t("product.writing.protectionFailed") : notice && notice !== "product.writing.protectionFailed" ? t(notice) :
      busy ? t("product.ai.running") : ""}</p>
  </div>;
}
