// Measure the production TypeScript binding (including JSON transfer) in Chromium.
// Run after npm run build. A single JSON request is supplied on stdin.
import { chromium } from "@playwright/test";
import { build } from "vite";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { createHash } from "node:crypto";

const { runs, cases } = JSON.parse(readFileSync(0, "utf8"));
const entry = fileURLToPath(new URL("../src/structure.ts", import.meta.url));
const bytes = readFileSync(new URL("../../engine/target/wasm32-unknown-unknown/release/cts_structure.wasm", import.meta.url));
const [bundle] = await build({
  configFile: false, logLevel: "silent",
  build: { lib: { entry, formats: ["iife"], name: "cts" }, write: false },
});
const script = bundle.output[0].code;
if (!script.includes(bytes.toString("base64"))) throw new Error("Build the current WASM binary first");
const browser = await chromium.launch({ headless: true });
try {
  const page = await browser.newPage();
  await page.addScriptTag({ content: script });
  const results = await page.evaluate(({ runs, cases }) => {
    const tests = {};
    for (const [key, text] of Object.entries(cases)) {
      const samples = [];
      let regions;
      for (let i = 0; i <= runs; i++) {
        const start = performance.now();
        regions = window.cts.scanTables(text);
        samples.push(Number((performance.now() - start).toFixed(3)));
      }
      const first_ms = samples.shift();
      const sorted = [...samples].sort((a, b) => a - b);
      tests[key] = {
        first_ms, samples, p50_ms: sorted[Math.floor(runs / 2)],
        p95_ms: sorted[Math.ceil(runs * 0.95) - 1],
        ranges: regions.map(r => [r.start, r.end]),
      };
    }
    return tests;
  }, { runs, cases });
  console.log(JSON.stringify({
    chromium: browser.version(), bytes: bytes.length,
    wasm_sha256: createHash("sha256").update(bytes).digest("hex"), tests: results,
  }));
} finally {
  await browser.close();
}
