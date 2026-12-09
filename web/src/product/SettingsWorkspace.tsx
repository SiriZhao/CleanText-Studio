import { useMemo, useRef, useState } from "react";
import { Coffee, RefreshCw } from "lucide-react";
import appIcon from "../../../assets/icon.svg";
import { localeNames, type LocalePreference } from "../i18n-catalog";
import { sponsorConfiguration } from "../sponsors";
import type { UpdateChannel } from "../updates";
import type { PlatformAdapter, ProductSection } from "../platform";
import { bytes, ModelSettings, ProviderSettings, type StorageDetails } from "./ModelSettings";
import { nativeIntelligence, errorKey, type Catalog } from "./native-intelligence";
import { editorDefaults, type EditorSettings } from "./editor-settings";
import { downloadFile, sensitiveText, type Translate } from "./persistence";
import { readWorkspaceData, writeWorkspaceData, workspaceKeys, type WorkspaceKey } from "./workspace-storage";

type Theme = "light" | "dark" | "system";
const repository = sponsorConfiguration.repository;
const site = "https://sirizhao.github.io/CleanText-Studio/";
const pages = [
  { id: "appearance", group: "general", key: "settings.appearance", fields: ["settings.theme", "settings.interface_language"] },
  { id: "workspace", group: "general", key: "settings.workspace", fields: ["font", "fontSize", "lineHeight", "wrap", "lineNumbers", "preview", "ratio", "defaultFormat", "startup", "autoSave", "restoreDraft", "shortcuts", "layout"] },
  { id: "ai", group: "intelligence", key: "settings.ai_models", fields: ["product.models.download", "product.models.storage", "product.models.default"] },
  { id: "providers", group: "intelligence", key: "product.settings.providers", fields: ["product.provider.key", "product.provider.endpoint", "product.provider.model", "BYOK"] },
  { id: "privacy", group: "data", key: "product.settings.privacy", fields: ["product.privacy.network", "product.privacy.cloud"] },
  { id: "storage", group: "data", key: "product.settings.storage", fields: ["product.storage.backup", "product.storage.restore", "product.storage.clearCache"] },
  { id: "updates", group: "software", key: "update.settings", fields: ["update.auto_check", "update.channel", "update.check"] },
  { id: "about", group: "software", key: "product.settings.about", fields: ["about.license", "about.developer", "sponsor.open", "product.about.diagnostics"] },
];
const sections: ProductSection[] = ["clean", "convert", "ai", "prompts"];
const titles: Record<ProductSection, string> = {
  clean: "workspace.cleanup", convert: "workspace.conversion", ai: "product.writing.title", prompts: "product.prompt.title",
  settings: "product.settings.title",
};

interface Props {
  t: Translate;
  platform: PlatformAdapter;
  tab: string;
  setTab: (value: string) => void;
  theme: Theme;
  setTheme: (value: Theme) => void;
  language: LocalePreference;
  setLanguage: (value: LocalePreference) => void;
  editor: EditorSettings;
  setEditor: (value: EditorSettings) => void;
  version: string;
  channel: UpdateChannel;
  setChannel: (value: UpdateChannel) => void;
  autoUpdates: boolean;
  setAutoUpdates: (value: boolean) => void;
  lastChecked: string | null;
  checkUpdates: () => void;
  onSponsor: () => void;
  openExternal: (url: string) => void;
  catalog?: Catalog;
  setCatalog: (value: Catalog) => void;
  model: string;
  selectModel: (value: string) => void;
  catalogError: string;
  catalogLoading: boolean;
  refresh: () => void;
}

function Setting({ title, detail, children }: React.PropsWithChildren<{ title: string; detail?: string }>) {
  return <div className="product-setting"><div><strong>{title}</strong>{detail && <p>{detail}</p>}</div><div>{children}</div></div>;
}

export default function SettingsWorkspace(p: Props) {
  const { t, tab, setTab, platform, editor, setEditor } = p;
  const [query, setQuery] = useState("");
  const [notice, setNotice] = useState("");
  const [networkBusy, setNetworkBusy] = useState(false);
  const shownPages = useMemo(() => pages.filter((page) => [t(page.key), t("product.settings.group." + page.group),
    ...page.fields.map((key) => t(key.includes(".") || key === "BYOK" ? key : "product.settings." + key))]
    .join(" ").toLocaleLowerCase().includes(query.trim().toLocaleLowerCase())), [t, query]);
  const page = shownPages.find((item) => item.id === tab) ?? shownPages[0];
  const isDesktop = platform.kind === "desktop";
  const name = (id: string) => t("product.settings." + id);
  const preferences = <a href={repository + "/releases"} rel="noreferrer" target="_blank">{t("downloadDesktop")}</a>;
  const lastCheck = p.lastChecked ? new Date(p.lastChecked).toLocaleString(document.documentElement.lang) : t("update.never_checked");

  function field<K extends keyof EditorSettings>(key: K, value: EditorSettings[K]) {
    setEditor({ ...editor, [key]: value });
  }
  const toggle = (key: "wrap" | "lineNumbers" | "preview" | "autoSave" | "restoreDraft" | "shortcuts") =>
    <Setting key={key} title={name(key)}><input type="checkbox" aria-label={name(key)} checked={editor[key]}
      onChange={(event) => field(key, event.target.checked)} /></Setting>;
  const numeric = (key: "size" | "lineHeight" | "split", label: string, min: number, max: number, step = 1) =>
    <Setting title={name(label)}><input type="range" min={min} max={max} step={step} value={editor[key]} aria-label={name(label)}
      onChange={(event) => field(key, event.target.valueAsNumber)} /><output>{editor[key]}</output></Setting>;

  async function network(enabled: boolean) {
    setNetworkBusy(true); setNotice("");
    try { p.setCatalog(await nativeIntelligence<Catalog>("network", { enabled })); }
    catch (cause) { setNotice(errorKey(cause)); }
    finally { setNetworkBusy(false); }
  }

  return <section className="product-page settings-product">
    <header className="product-bar"><h1>{name("title")}</h1><input type="search" aria-label={name("search")} value={query}
      onChange={(event) => setQuery(event.target.value)} placeholder={name("search")} /></header>
    <div className="product-settings-layout">
      <nav aria-label={name("title")} className="product-settings-nav">
        {["general", "intelligence", "data", "software"].map((group) => {
          const local = shownPages.filter((item) => item.group === group);
          if (!local.length) return null;
          return <div key={group}><h2>{name("group." + group)}</h2>{local.map((item) =>
            <button key={item.id} type="button" aria-current={item.id === page?.id ? "page" : undefined}
              onClick={() => { setTab(item.id); setNotice(""); }}>{t(item.key)}</button>)}</div>;
        })}
      </nav>
      <section className="product-settings-content">
        {page ? <h2>{t(page.key)}</h2> : <p role="status">{name("noResults")}</p>}
        {page?.id === "appearance" && <>
          <Setting title={t("settings.theme")}>
            <select aria-label={t("settings.theme")} value={p.theme} onChange={(event) => p.setTheme(event.target.value as Theme)}>
              {(["system", "light", "dark"] as const).map((id) => <option value={id} key={id}>{t("theme." + id)}</option>)}
            </select>
          </Setting>
          <Setting title={t("settings.interface_language")}>
            <select aria-label={t("settings.interface_language")} value={p.language} onChange={(event) => p.setLanguage(event.target.value as LocalePreference)}>
              {Object.entries(localeNames).map(([id, label]) => <option value={id} key={id}>{id === "system" ? t("settings.follow_system") : label}</option>)}
            </select>
          </Setting>
        </>}
        {page?.id === "workspace" && <>
          <Setting title={name("font")}><select aria-label={name("font")} value={editor.font} onChange={(event) => field("font", event.target.value as EditorSettings["font"])}>
            <option value="system">{name("systemFont")}</option><option value="mono">{name("mono")}</option></select></Setting>
          {numeric("size", "fontSize", 12, 24)}{numeric("lineHeight", "lineHeight", 1.2, 2.4, 0.1)}
          {numeric("split", "ratio", 30, 70)}
          {(["wrap", "lineNumbers", "preview", "autoSave", "restoreDraft", "shortcuts"] as const).map(toggle)}
          <Setting title={name("layout")}><select aria-label={name("layout")} value={editor.layout} onChange={(event) => field("layout", event.target.value as EditorSettings["layout"])}>
            <option value="split">{name("split")}</option><option value="focus">{name("focus")}</option></select></Setting>
          <Setting title={name("defaultFormat")}><select aria-label={name("defaultFormat")} value={editor.exportFormat} onChange={(event) => field("exportFormat", event.target.value as EditorSettings["exportFormat"])}>
            <option value="md">Markdown</option><option value="txt">TXT</option><option value="docx">DOCX</option></select></Setting>
          <Setting title={name("startup")}><select aria-label={name("startup")} value={editor.startup} onChange={(event) => field("startup", event.target.value as ProductSection)}>
            {sections.map((id) => <option key={id} value={id}>{t(titles[id])}</option>)}</select></Setting>
        </>}
        {page?.id === "ai" && (isDesktop
          ? <ModelSettings t={t} catalog={p.catalog} setCatalog={p.setCatalog} model={p.model} select={p.selectModel}
            catalogError={p.catalogError} catalogLoading={p.catalogLoading} refresh={p.refresh} />
          : <><p>{t("ai.desktop_required")}</p>{preferences}</>)}
        {page?.id === "providers" && (isDesktop ? <ProviderSettings t={t} refresh={p.refresh} />
          : <><p>{t("ai.desktop_required")}</p>{preferences}</>)}
        {page?.id === "privacy" && <>
          <p>{t("product.privacy.onDevice")}</p><p>{t("product.privacy.cloud")}</p><p>{t("settings.privacy_updates")}</p>
          {isDesktop && <Setting title={t("product.privacy.network")} detail={t("product.privacy.networkDetail")}>
            <input type="checkbox" aria-label={t("product.privacy.network")} disabled={!p.catalog || networkBusy}
              checked={p.catalog?.network ?? false} onChange={(event) => void network(event.target.checked)} /></Setting>}
          {notice && <p role="status">{t(notice)}</p>}
        </>}
        {page?.id === "storage" && <StoragePanel t={t} desktop={isDesktop} reset={() => {
          setEditor(editorDefaults); p.setTheme("system"); p.setLanguage("system"); p.setAutoUpdates(true); p.setChannel("stable");
        }} />}
        {page?.id === "updates" && <>
          <Setting title={t("update.current_version")}><output>{p.version}</output></Setting>
          {isDesktop && <>
            <Setting title={t("update.auto_check")} detail={t("update.privacy")}>
              <input aria-label={t("update.auto_check")} type="checkbox" checked={p.autoUpdates} onChange={(event) => p.setAutoUpdates(event.target.checked)} /></Setting>
            <Setting title={t("update.channel")} detail={t("update.channel_help")}>
              <select aria-label={t("update.channel")} value={p.channel} onChange={(event) => p.setChannel(event.target.value as UpdateChannel)}>
                <option value="stable">{t("update.channel.stable")}</option><option value="beta">{t("update.channel.beta")}</option></select></Setting>
          </>}
          <Setting title={t("update.last_checked", { date: lastCheck })}><button type="button" onClick={p.checkUpdates}>
            <RefreshCw aria-hidden="true" size={15} />{t("update.check")}</button></Setting>
        </>}
        {page?.id === "about" && <About p={p} />}
      </section>
    </div>
  </section>;
}

const dataKeys = ["cleantext-settings-v1", "cleantext-editor-draft", "cleantext-prompts", "cleantext-language", "cleantext-theme",
  "cleantext-editor-split", "cleantext-sidebar-collapsed", "cleantext-inspector-open", "cleantext-preferred-model",
  "cleantext-auto-updates", "cleantext-update-channel"] as const;

function StoragePanel({ t, desktop, reset }: { t: Translate; desktop: boolean; reset: () => void }) {
  const [notice, setNotice] = useState("");
  const [details, setDetails] = useState<StorageDetails>();
  const [footprint, setFootprint] = useState(0);
  const file = useRef<HTMLInputElement>(null);
  const data = async () => ({ ...Object.fromEntries(dataKeys.flatMap((key) => {
    const value = localStorage.getItem(key);
    return value === null ? [] : [[key, value]];
  })), ...Object.fromEntries(Object.entries(await readWorkspaceData()).map(([key, record]) => [key, JSON.stringify(record)])) });
  async function measure() {
    try { setFootprint(new Blob(Object.values(await data())).size); }
    catch { setNotice("product.storage.failed"); }
    if (desktop) void nativeIntelligence<StorageDetails>("data").then(setDetails, (cause) => setNotice(errorKey(cause)));
  }
  async function backup() {
    try {
      const content = JSON.stringify({ schemaVersion: 1, data: await data() }, null, 2);
      if (sensitiveText(content)) { setNotice("product.problem.sensitive"); return; }
      downloadFile("cleantext-backup.json", content, "application/json");
      setNotice("product.storage.backedUp");
    } catch { setNotice("product.storage.failed"); }
  }
  async function restore(selected: File) {
    try {
      if (selected.size > 10_000_000) throw new Error();
      const raw = await selected.text();
      const backup = JSON.parse(raw);
      if (backup?.schemaVersion !== 1 || !backup.data || sensitiveText(raw)) throw new Error();
      const updated = Object.entries(backup.data);
      if (updated.some(([key, value]) => ![...dataKeys, ...workspaceKeys].some((id) => id === key) || typeof value !== "string")) throw new Error();
      const entries = updated as [string, string][];
      const { parseStore, mergeStores, emptyStore } = await import("./studio-domain");
      const assets = entries.findIndex(([key]) => key === "cleantext-prompt-studio-v1");
      if (assets !== -1) {
        const initial = (await readWorkspaceData())[entries[assets][0]];
        const imported = parseStore(entries[assets][1]);
        entries[assets][1] = JSON.stringify(mergeStores(initial ? parseStore(JSON.stringify(initial)) : emptyStore, imported));
      }
      if (!window.confirm(t("product.storage.confirmRestore"))) return;
      const workspace = Object.fromEntries(entries.filter(([key]) => workspaceKeys.includes(key as WorkspaceKey))
        .map(([key, value]) => [key, JSON.parse(value)]));
      const settings = entries.filter(([key]) => dataKeys.some((allowed) => allowed === key));
      const originals = settings.map(([key]) => [key, localStorage.getItem(key)] as const);
      try {
        for (const [key, value] of settings) localStorage.setItem(key, value);
        await writeWorkspaceData(workspace);
      }
      catch (cause) {
        for (const [key, original] of originals) {
          if (original === null) localStorage.removeItem(key); else localStorage.setItem(key, original);
        }
        throw cause;
      }
      window.location.reload();
    } catch { setNotice("product.storage.invalid"); }
  }
  function clearCache() {
    for (const key of Object.keys(localStorage)) {
      if (/^cleantext-update-(?:cache|etag|failures|retry|failure-status)/.test(key)) localStorage.removeItem(key);
    }
    setNotice("product.storage.cacheCleared");
  }
  return <div className="product-stack">
    <p>{t("product.storage.location")}</p>
    <div className="product-actions"><button type="button" onClick={() => void measure()}>{t("product.storage.measure")}</button>
      {!!footprint && <span>{bytes(footprint)}</span>}</div>
    {details && <p dir="auto">{details.path} · {bytes(details.storageBytes)}</p>}
    <div className="product-actions"><button type="button" onClick={() => void backup()}>{t("product.storage.backup")}</button>
      <button type="button" onClick={() => file.current?.click()}>{t("product.storage.restore")}</button>
      <button type="button" onClick={clearCache}>{t("product.storage.clearCache")}</button>
      <button type="button" onClick={() => { reset(); setNotice("product.storage.resetDone"); }}>{t("product.storage.reset")}</button></div>
    <input ref={file} type="file" accept=".json" hidden onChange={(event) => {
      if (event.target.files?.[0]) void restore(event.target.files[0]); event.target.value = "";
    }} />
    {notice && <p role="status">{t(notice)}</p>}
  </div>;
}

function About({ p }: { p: Props }) {
  const { t, catalog, version, platform, openExternal } = p;
  const [notice, setNotice] = useState("");
  const diagnostics = [
    "CleanText Studio " + version, platform.kind === "desktop" ? "Tauri / Python" : "Web",
    navigator.userAgent.split(")")[0] + ")",
    [catalog?.runtime.state, catalog?.runtime.backend, catalog?.runtime.version].filter(Boolean).join(" / "),
    __BUILD_ID__,
  ].filter(Boolean).join("\n");
  const links = [
    ["about.developer", "https://github.com/SiriZhao"], ["about.homepage", repository], ["workspace.web", site],
    ["downloadDesktop", repository + "/releases"], ["product.about.guide", repository + "/blob/main/docs/USER_GUIDE.md"],
    ["update.release", repository + "/releases"], ["product.about.feedback", repository + "/issues"],
    ["product.about.contribute", repository + "/blob/main/CONTRIBUTING.md"], ["about.license", repository + "/blob/main/LICENSE"],
    ["product.about.notices", repository + "/blob/main/THIRD_PARTY_LICENSES.md"],
  ];
  return <div className="product-stack">
    <div className="about-brand"><img src={appIcon} alt="" width="48" height="48" /><div><h3>CleanText Studio</h3>
      <p>{version} · {t(p.channel === "stable" ? "update.channel.stable" : "update.channel.beta")}</p></div></div>
    <p>{t("product.about.description")}</p>
    <ul className="product-feature-list">{sections.map((id) => <li key={id}>{t(titles[id])}</li>)}</ul>
    <div className="product-about-links">{links.map(([id, href]) => <button key={id} type="button" onClick={() => openExternal(href)}>
      {t(id)}{id === "about.developer" && " · SiriZhao"}{id === "about.license" && " · MIT"}</button>)}</div>
    <button type="button" onClick={p.onSponsor}><Coffee size={16} aria-hidden="true" />{t("sponsor.open")}</button>
    <details><summary>{t("product.about.diagnostics")}</summary><pre dir="ltr">{diagnostics}</pre>
      <button type="button" onClick={() => void platform.writeClipboardText(diagnostics).then(() => setNotice("status.copy_ok"),
        () => setNotice("clipboardFailed"))}>{t("action.copy")}</button></details>
    {notice && <p role="status">{t(notice)}</p>}
  </div>;
}
