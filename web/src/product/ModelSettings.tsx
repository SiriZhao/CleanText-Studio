import { useEffect, useRef, useState } from "react";
import { invoke } from "@tauri-apps/api/core";
import { errorKey, nativeIntelligence, type Catalog, type EngineEvent } from "./native-intelligence";
import type { Translate } from "./persistence";

export interface StorageDetails {
  path: string;
  freeBytes: number;
  storageBytes: number;
  hardware: { architecture: string; logical_cores: number; total_memory_bytes: number | null };
}

export const bytes = (value: number, locale?: string) => new Intl.NumberFormat(locale, {
  maximumFractionDigits: 1, style: "unit", unit: value >= 1e9 ? "gigabyte" : "megabyte",
}).format(value / (value >= 1e9 ? 1e9 : 1e6));

interface ModelSettingsProps {
  t: Translate;
  catalog?: Catalog;
  setCatalog: (value: Catalog) => void;
  model: string;
  select: (value: string) => void;
  catalogError: string;
  catalogLoading: boolean;
  refresh: () => void;
}

export function ModelSettings({ t, catalog, setCatalog, model, select, catalogError, catalogLoading, refresh }: ModelSettingsProps) {
  const [info, setInfo] = useState<StorageDetails>();
  const [progress, setProgress] = useState<EngineEvent>();
  const [active, setActive] = useState("");
  const [notice, setNotice] = useState("");
  const [backend, setBackend] = useState("cpu");
  const task = useRef<AbortController | null>(null);
  const getDetails = () => void nativeIntelligence<StorageDetails>("data").then(setInfo, () => undefined);

  useEffect(() => { getDetails(); return () => task.current?.abort(); }, []);

  async function perform(action: string, modelId: string) {
    if (task.current) return;
    if (action === "remove" && !window.confirm(t("product.models.confirmRemove"))) return;
    const controller = new AbortController();
    task.current = controller;
    setActive(modelId); setProgress(undefined); setNotice("");
    try {
      const result = await nativeIntelligence<Catalog>(action, { modelId, backend }, controller.signal, (event) => {
        if (event.event === "progress") setProgress(event);
      });
      setCatalog(result);
      if (action === "load") select(modelId);
      if (action === "unload" || action === "remove") {
        if (model === modelId) select("");
      }
      setNotice("product.models.done");
    } catch (error) {
      setNotice(controller.signal.aborted ? "product.error.cancelled" : errorKey(error));
    } finally {
      task.current = null;
      setActive("");
      getDetails();
    }
  }

  async function folder() {
    setNotice("");
    try {
      const result = await invoke<Catalog | null>("select_model_directory", { label: t("product.models.storage") });
      if (result) { setCatalog(result); getDetails(); }
    } catch (error) { setNotice(errorKey(error)); }
  }

  const local = catalog?.models.filter((entry) => entry.provider === "local") ?? [];
  return <div className="product-stack">
    {catalogLoading && !catalog && <p role="status">{t("product.loading")}</p>}
    {catalogError && <p role="alert">{t(catalogError)} <button type="button" onClick={refresh}>{t("product.retry")}</button></p>}
    {catalog && <div className="product-actions">
      <label>{t("product.models.default")} <select value={model} onChange={(event) => select(event.target.value)}>
        <option value="">{t("product.ai.select")}</option>
        {catalog.models.map((entry) => <option key={entry.id} value={entry.id}>{entry.name}</option>)}
      </select></label>
      <label>{t("product.models.backend")} <select value={backend} onChange={(event) => setBackend(event.target.value)}>
        <option value="cpu">CPU</option>{catalog.backends?.filter((entry) => entry !== "cpu").map((entry) => <option key={entry}>{entry}</option>)}
      </select></label>
    </div>}
    {local.map((entry) => <section className="model-row" key={entry.id}>
      <div><h3>{entry.name}</h3>
      <div className="product-meta">{[entry.quantization, entry.sizeBytes ? bytes(entry.sizeBytes) : "", entry.license].filter(Boolean).join(" · ")}</div>
      <p>{t(entry.parameterCount === "2B" ? "product.models.small" : "product.models.large")}</p>
      <p className="product-meta">{entry.recommended && t("product.models.recommended") + " · "}{t(entry.lifecycle === "ready"
        ? "product.models.loaded" : entry.installed ? "product.models.installed" : "product.models.available")}</p></div>
      <div className="product-actions">
        {!entry.installed && <button type="button" disabled={!!active || !catalog?.network} onClick={() => void perform("download", entry.id)}>{t("product.models.download")}</button>}
        {entry.installed && <>
          <button type="button" disabled={!!active} onClick={() => void perform(entry.lifecycle === "ready" ? "unload" : "load", entry.id)}>
            {t(entry.lifecycle === "ready" ? "product.models.unload" : "product.models.load")}
          </button>
          <button type="button" disabled={!!active} onClick={() => void perform("verify", entry.id)}>{t("product.models.verify")}</button>
          <button type="button" disabled={!!active} onClick={() => void perform("remove", entry.id)}>{t("product.remove")}</button>
        </>}
        {entry.source && <a href={entry.source} rel="noreferrer" target="_blank">{t("product.models.source")}</a>}
      </div>
      {active === entry.id && <div className="product-actions full-row" role="status">
        <progress aria-label={t("product.models.progress")} max={100} value={progress?.phase === "started" ? undefined : progress?.percent} />
        <span>{progress?.completedBytes !== undefined ? bytes(progress.completedBytes) + (progress.totalBytes ? " / " + bytes(progress.totalBytes) : "") : t("product.loading")}</span>
        <button type="button" onClick={() => task.current?.abort()}>{t("product.cancel")}</button>
      </div>}
    </section>)}
    {info && <div className="model-storage"><strong>{t("product.models.storage")}</strong><span dir="auto">{info.path}</span>
      <span>{t("product.models.disk", { used: bytes(info.storageBytes), free: bytes(info.freeBytes) })}</span>
      <span>{[info.hardware.architecture, info.hardware.total_memory_bytes ? bytes(info.hardware.total_memory_bytes) + " RAM" : "",
        catalog?.runtime.version, catalog?.runtime.backend].filter(Boolean).join(" · ")}</span>
      <button type="button" disabled={!!active} onClick={() => void folder()}>{t("product.models.chooseFolder")}</button></div>}
    {notice && <p role="status">{t(notice)}</p>}
  </div>;
}

interface ProviderForm {
  name: string;
  provider_type: string;
  base_url: string;
  model: string;
  timeout: number;
  max_output_tokens: number;
  temperature: number;
  structured_output: boolean;
}
const endpoints: Record<string, string> = {
  openai: "https://api.openai.com/v1", deepseek: "https://api.deepseek.com/v1",
  anthropic: "https://api.anthropic.com", gemini: "https://generativelanguage.googleapis.com/v1beta", openai_compatible: "",
};
const brand: Record<string, string> = { openai: "OpenAI", deepseek: "DeepSeek", anthropic: "Anthropic", gemini: "Gemini" };
const empty: ProviderForm = { name: "", provider_type: "openai", base_url: endpoints.openai, model: "",
  timeout: 60, max_output_tokens: 4096, temperature: 0.2, structured_output: false };

export function ProviderSettings({ t, refresh }: { t: Translate; refresh: () => void }) {
  const [configured, setConfigured] = useState<ProviderForm[]>([]);
  const [form, setForm] = useState(empty);
  const [secret, setSecret] = useState("");
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);
  const [choices, setChoices] = useState<string[]>([]);
  const [current, setCurrent] = useState("");
  const saved = configured.find((entry) => entry.name === form.name);
  const endpointChanged = !!saved && (saved.provider_type !== form.provider_type ||
    saved.base_url !== form.base_url.replace(/\/+$/, ""));
  const reload = () => void nativeIntelligence<ProviderForm[]>("providers").then(setConfigured, (cause) => setNotice(errorKey(cause)));
  useEffect(reload, []);
  function field<K extends keyof ProviderForm>(key: K, value: ProviderForm[K]) {
    if (key === "base_url") { setSecret(""); setChoices([]); }
    setForm((draft) => ({ ...draft, [key]: value }));
  }
  function open(name: string) {
    setForm(configured.find((entry) => entry.name === name) ?? empty);
    setCurrent(name); setChoices([]); setSecret(""); setNotice("");
  }
  async function run(action: string) {
    setBusy(true); setNotice("");
    try {
      if (action === "providerSave") {
        const result = await nativeIntelligence<{ persistent: boolean | null }>(action, { config: form, secret });
        setSecret(""); setCurrent(form.name);
        setNotice(result.persistent === false ? "product.provider.temporaryKey" : "product.provider.saved");
      } else if (action === "providerTest") {
        const result = await nativeIntelligence<{ models: string[] }>(action, { modelId: "provider:" + current });
        setChoices(result.models); setNotice("product.provider.connected");
      } else {
        await nativeIntelligence(action, { modelId: "provider:" + current });
        open(""); setNotice("product.models.done");
      }
      reload(); refresh();
    } catch (error) { setNotice(errorKey(error)); }
    finally { setBusy(false); }
  }
  return <form className="product-stack provider-form" onSubmit={(event) => { event.preventDefault(); void run("providerSave"); }}>
    <p>{t("product.privacy.cloud")}</p>
    <label>{t("product.provider.configured")}<select value={current} onChange={(event) => open(event.target.value)}>
      <option value="">{t("product.provider.new")}</option>{configured.map((entry) => <option key={entry.name}>{entry.name}</option>)}
    </select></label>
    <div className="product-fields">
      <label>{t("product.provider.name")}<input required maxLength={80} value={form.name} readOnly={!!current} onChange={(event) => field("name", event.target.value)} /></label>
      <label>{t("product.provider.type")}<select value={form.provider_type} onChange={(event) => {
        const provider_type = event.target.value;
        setSecret(""); setChoices([]);
        setForm((old) => ({ ...old, provider_type, base_url: endpoints[provider_type] }));
      }}>{Object.keys(endpoints).map((id) => <option value={id} key={id}>{brand[id] ?? t("product.provider.compatible")}</option>)}</select></label>
      <label>{t("product.provider.endpoint")}<input type="url" required value={form.base_url} onChange={(event) => field("base_url", event.target.value)} dir="ltr" /></label>
      <label>{t("product.provider.model")}<input required maxLength={200} list="provider-models" value={form.model} onChange={(event) => field("model", event.target.value)} dir="ltr" />
        <datalist id="provider-models">{choices.map((choice) => <option key={choice} value={choice} />)}</datalist></label>
      <label>{t("product.provider.key")}<input type="password" required={endpointChanged} value={secret} onChange={(event) => setSecret(event.target.value)} autoComplete="new-password" /></label>
      {endpointChanged && !secret.trim() && <p role="status">{t("product.error.credential_missing")}</p>}
      <label>{t("product.provider.timeout")} <input type="number" min={5} max={600} value={form.timeout} onChange={(event) => field("timeout", event.target.valueAsNumber)} /></label>
      <label>{t("product.ai.maxOutput")} <input type="number" min={128} max={100000} value={form.max_output_tokens} onChange={(event) => field("max_output_tokens", event.target.valueAsNumber)} /></label>
      <label>{t("product.ai.temperature")} <input type="number" min={0} max={2} step={0.1} value={form.temperature} onChange={(event) => field("temperature", event.target.valueAsNumber)} /></label>
      <label className="product-checkbox"><input type="checkbox" checked={form.structured_output} onChange={(event) => field("structured_output", event.target.checked)} />{t("product.provider.structured")}</label>
    </div>
    <div className="product-actions"><button type="submit" className="product-primary" disabled={busy}>{t("product.save")}</button>
      <button type="button" disabled={!current || busy || endpointChanged || !!secret} onClick={() => void run("providerTest")}>{t("product.provider.test")}</button>
      <button type="button" disabled={!current || busy} onClick={() => { if (window.confirm(t("product.provider.confirmRemove"))) void run("providerRemove"); }}>{t("product.remove")}</button></div>
    {notice && <p role="status">{t(notice)}</p>}
  </form>;
}
