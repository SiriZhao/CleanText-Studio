import { flushSync } from "react-dom";
import { createRoot } from "react-dom/client";
import { expect, it } from "vitest";
import { ProviderSettings } from "./ModelSettings";

// Use the native input setter so React observes a real change instead of tracking a programmatic write.
function enter(input: HTMLInputElement, value: string) {
  const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value")!.set!;
  flushSync(() => {
    setter.call(input, value);
    input.dispatchEvent(new Event("input", { bubbles: true }));
  });
}

it("clears an unsaved credential on both endpoint and provider changes", () => {
  const host = document.createElement("div");
  const root = createRoot(host);
  try {
    flushSync(() => root.render(<ProviderSettings t={(key) => key} refresh={() => undefined} />));
    const secret = host.querySelector<HTMLInputElement>('input[type="password"]')!;
    const url = host.querySelector<HTMLInputElement>('input[type="url"]')!;
    const provider = host.querySelector<HTMLSelectElement>(".product-fields select")!;
    enter(secret, "local-fixture-only");
    expect(secret.value).toBe("local-fixture-only");
    enter(url, "https://second.example/v1");
    expect(secret.value).toBe("");
    enter(secret, "other-fixture-only");
    expect(secret.value).toBe("other-fixture-only");
    flushSync(() => {
      provider.value = "gemini";
      provider.dispatchEvent(new Event("change", { bubbles: true }));
    });
    expect(secret.value).toBe("");
    expect(url.value).toBe("https://generativelanguage.googleapis.com/v1beta");
  } finally {
    root.unmount();
  }
});
