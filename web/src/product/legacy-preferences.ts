import { Channel, invoke } from "@tauri-apps/api/core";
import type { LocalePreference } from "../i18n-catalog";
import type { ThemePreference } from "../appearance";

export interface LegacyPreferences {
  theme?: ThemePreference;
  language?: LocalePreference;
  automaticUpdates?: boolean;
}

export function readLegacyPreferences(): Promise<LegacyPreferences> {
  return invoke("engine_request", {
    request: { protocolVersion: 1, requestId: crypto.randomUUID(), operation: "legacyPreferences", payload: {} },
    progress: new Channel(),
  });
}
