import { flushSync } from "react-dom";
import { createRoot } from "react-dom/client";
import { expect, it } from "vitest";
import MarkdownPreview from "./MarkdownPreview";

it("keeps rejected grids inert, then renders a valid document in the same mounted preview", () => {
  const host = document.createElement("div");
  const root = createRoot(host);
  const show = (text: string) => flushSync(() => root.render(
    <MarkdownPreview text={text} limitMessage="too long" resourceMessage="grid limit" failureMessage="failed" />,
  ));
  try {
    const source = "|a".repeat(1025) + '<img src="https://example.org" onerror="alert(1)">';
    show(source);
    expect(host.querySelector('[role="status"]')?.textContent).toBe("grid limit");
    expect(host.querySelector("pre")?.textContent).toBe(source);
    expect(host.querySelector("img")).toBeNull();
    show("# Recovered\n\n| Title | Formula |\n|---|---|\n| N | $x_i$ |");
    expect(host.querySelector('[role="status"]')).toBeNull();
    expect(host.querySelector("h1")?.textContent).toBe("Recovered");
    expect(host.querySelectorAll("td math")).toHaveLength(1);
    show("a".repeat(500_001));
    expect(host.querySelector('[role="status"]')?.textContent).toBe("too long");
    expect(host.querySelector("pre")).toBeNull();
  } finally {
    root.unmount();
  }
});
