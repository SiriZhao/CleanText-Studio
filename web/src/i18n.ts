import webCopy from "./web-locales.json";

const catalogs = import.meta.glob<Record<string, string>>(
  "../../src/cleantext_studio/i18n/translations/*.json",
  { eager: true, import: "default" },
);
const desktop = Object.fromEntries(
  Object.entries(catalogs).map(([path, catalog]) => [path.split("/").pop()!.slice(0, -5), catalog]),
);

export const languages = {
  zh_CN: "简体中文", zh_TW: "繁體中文", en_US: "English", ja_JP: "日本語",
  ko_KR: "한국어", es_ES: "Español", fr_FR: "Français", de_DE: "Deutsch",
  pt_BR: "Português (Brasil)", ru_RU: "Русский", ar: "العربية", hi_IN: "हिन्दी",
} as const;
export type Locale = keyof typeof languages;
export type LanguagePreference = Locale | "system";

export function languagePreference(value: string | null): LanguagePreference {
  return value && Object.hasOwn(languages, value) ? value as Locale : "system";
}

export function matchLocale(preferences: readonly string[]): Locale {
  const supported = Object.keys(languages) as Locale[];
  for (const preference of preferences) {
    const normalized = preference.replaceAll("-", "_").toLowerCase();
    const exact = supported.find((code) => code.toLowerCase() === normalized);
    if (exact) return exact;
    const [language, ...parts] = normalized.split("_");
    if (language === "zh") {
      return parts.includes("hant") || (!parts.includes("hans") && parts.some((part) => ["hk", "mo", "tw"].includes(part)))
        ? "zh_TW" : "zh_CN";
    }
    const basic = supported.find((code) => code.toLowerCase().split("_")[0] === language);
    if (basic) return basic;
  }
  return "en_US";
}

const shared = {
  workspace: "workspace.title", cleanMode: "workspace.cleanup", convertMode: "workspace.conversion",
  sample: "workspace.example", editable: "workspace.editable", paste: "action.paste",
  target: "conversion.target", preset: "conversion.preset", faithful: "conversion.faithful",
  agent: "conversion.agent", smart: "conversion.smart", cleanButton: "workspace.clean_text",
  convertButton: "conversion.convert", source: "workspace.source", result: "workspace.result",
  untitled: "file.untitled", preview: "workspace.document_preview", copy: "action.copy",
  rendered: "workspace.preview", markdownSource: "workspace.text", about: "workspace.about",
  settings: "settings.title", language: "settings.interface_language", theme: "settings.theme",
  themeSystem: "settings.follow_system", themeLight: "theme.light", themeDark: "theme.dark",
  expand: "workspace.expand", collapse: "workspace.collapse", close: "dialog.close",
  characters: "workspace.characters", copied: "status.copy_ok", developer: "about.developer",
  license: "about.license", plainText: "workspace.plain_text",
} as const;

const unique = [
  "dropTitle", "ready", "empty", "security", "sourcePlaceholder", "loading", "docxReady",
  "emptyInput", "tooLarge", "quickStartTitle", "quickStart", "subtitle", "webLimits",
  "docxOnly", "downloadDesktop", "download", "downloaded", "exportFailed", "clipboardFailed",
  "readFailed", "encodingWarning", "importWarning", "conversionWarning", "stats", "warnings",
] as const;

export function translate(locale: Locale, key: string, values: Record<string, string> = {}): string {
  const mapped = shared[key as keyof typeof shared];
  const copy = mapped ? desktop[locale][mapped] : webCopy[locale][unique.indexOf(key as typeof unique[number])];
  if (copy === undefined) throw new Error(`Missing localization: ${locale}/${key}`);
  return copy.replace(/\{(\w+)\}/g, (match, name: string) => values[name] ?? match);
}

export function getPreference(key: string): string | null {
  try { return localStorage.getItem(key); } catch { return null; }
}

export function savePreference(key: string, value: string): void {
  try { localStorage.setItem(key, value); } catch { /* Storage can be disabled. */ }
}
