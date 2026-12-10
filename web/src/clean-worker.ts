import { cleanBrowserText } from "./browser-clean";
import type { CleanOptions } from "./platform";

self.onmessage = (event: MessageEvent<{ text: string; options: CleanOptions }>): void => {
  self.postMessage(cleanBrowserText(event.data.text, event.data.options));
};