import en from "../../src/cleantext_studio/i18n/translations/en_US.json";

export type Locale =
  | "ar"
  | "de_DE"
  | "en_US"
  | "es_ES"
  | "fr_FR"
  | "hi_IN"
  | "ja_JP"
  | "ko_KR"
  | "pt_BR"
  | "ru_RU"
  | "zh_CN"
  | "zh_TW";
export type LocalePreference = Locale | "system";
export type TranslationCatalog = Record<string, string>;

export const englishCatalog = en as TranslationCatalog;

export const localeNames: Record<LocalePreference, string> = {
  system: "Follow system",
  zh_CN: "简体中文",
  zh_TW: "繁體中文",
  en_US: "English",
  ja_JP: "日本語",
  ko_KR: "한국어",
  es_ES: "Español",
  fr_FR: "Français",
  de_DE: "Deutsch",
  pt_BR: "Português (Brasil)",
  ru_RU: "Русский",
  ar: "العربية",
  hi_IN: "हिन्दी",
};

const supportedLocales = Object.keys(localeNames).filter((locale): locale is Locale => locale !== "system");

const localeLoaders: Record<Locale, () => Promise<{ default: TranslationCatalog }>> = {
  ar: async () => ({ default: (await import("../../src/cleantext_studio/i18n/translations/ar.json")).default }),
  de_DE: async () => ({ default: (await import("../../src/cleantext_studio/i18n/translations/de_DE.json")).default }),
  en_US: async () => ({ default: englishCatalog }),
  es_ES: async () => ({ default: (await import("../../src/cleantext_studio/i18n/translations/es_ES.json")).default }),
  fr_FR: async () => ({ default: (await import("../../src/cleantext_studio/i18n/translations/fr_FR.json")).default }),
  hi_IN: async () => ({ default: (await import("../../src/cleantext_studio/i18n/translations/hi_IN.json")).default }),
  ja_JP: async () => ({ default: (await import("../../src/cleantext_studio/i18n/translations/ja_JP.json")).default }),
  ko_KR: async () => ({ default: (await import("../../src/cleantext_studio/i18n/translations/ko_KR.json")).default }),
  pt_BR: async () => ({ default: (await import("../../src/cleantext_studio/i18n/translations/pt_BR.json")).default }),
  ru_RU: async () => ({ default: (await import("../../src/cleantext_studio/i18n/translations/ru_RU.json")).default }),
  zh_CN: async () => ({ default: (await import("../../src/cleantext_studio/i18n/translations/zh_CN.json")).default }),
  zh_TW: async () => ({ default: (await import("../../src/cleantext_studio/i18n/translations/zh_TW.json")).default }),
};

export async function loadLocale(locale: Locale): Promise<TranslationCatalog> {
  return (await localeLoaders[locale]()).default;
}

export function matchLocale(preferences: readonly string[]): Locale {
  for (const preference of preferences) {
    const normalized = preference.replaceAll("-", "_").toLowerCase();
    const exact = supportedLocales.find((locale) => locale.toLowerCase() === normalized);
    if (exact) return exact;
    const [language, ...region] = normalized.split("_");
    if (language === "zh") {
      return region.some((part) => ["hant", "hk", "mo", "tw"].includes(part))
        ? "zh_TW"
        : "zh_CN";
    }
    const languageMatch = supportedLocales.find((locale) => locale.split("_")[0] === language);
    if (languageMatch) return languageMatch;
  }
  return "en_US";
}

export function resolveLocale(preference: LocalePreference): Locale {
  if (preference !== "system") return preference;
  return matchLocale(navigator.languages.length ? navigator.languages : [navigator.language]);
}

export function translate(
  key: string,
  values: Record<string, string | number> = {},
  localizedMessages: TranslationCatalog = englishCatalog,
): string {
  const copy = localizedMessages[key] ?? englishCatalog[key] ?? key;
  return copy.replace(/\{(\w+)\}/g, (match, name: string) => String(values[name] ?? match));
}
