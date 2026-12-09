import { createHash } from "node:crypto";
import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { expect } from "@playwright/test";

const cases = process.env.CLEANTEXT_GUI_SIZES?.split(",").map(Number) ?? [1024, 10240, 102400, 1048576];
const median = (values) => (values[Math.floor((values.length - 1) / 2)] + values[Math.floor(values.length / 2)]) / 2;

export async function measureProductGui(page, directory, output, startupMs) {
  if (process.env.CLEANTEXT_GUI_STARTUP_ONLY === "1") {
    await writeFile(path.join(output, "candidate-native-startup.json"),
      JSON.stringify({ runtime: "Windows WebView2 and packaged Python", startup_ms: startupMs }, null, 2) + "\n");
    return;
  }
  const ui = (name) => page.getByRole("button", { name, exact: true });
  const source = page.getByTestId("source-editor");
  const preview = page.getByTestId("result-preview");
  const inputs = new Map(await Promise.all(cases.map(async (size) => [
    size, await readFile(path.join(directory, "inputs", size + ".txt"), "utf8"),
  ])));
  const results = [];
  const saveProgress = (phase) => writeFile(path.join(output, "candidate-native-progress.json"),
    JSON.stringify({ phase, at: new Date().toISOString() }, null, 2) + "\n");

  async function selectSourceContents() {
    await source.click();
    await source.press("Control+A");
  }

  async function pasteSourceText(text) {
    return source.evaluate((editor, input) => new Promise((resolve) => {
      const started = performance.now();
      const clipboard = new DataTransfer();
      clipboard.setData("text/plain", input);
      editor.dispatchEvent(new ClipboardEvent("paste", {
        bubbles: true,
        cancelable: true,
        clipboardData: clipboard,
      }));
      requestAnimationFrame(() => requestAnimationFrame(() => resolve(performance.now() - started)));
    }), text);
  }

  async function measureDetachedTextareaFrame(text, wrap) {
    return page.evaluate(({ input, wrapMode }) => new Promise((resolve) => {
      const editor = document.createElement("textarea");
      editor.wrap = wrapMode;
      editor.style.cssText = "position:fixed;left:0;top:0;width:800px;height:500px;visibility:hidden;";
      document.body.append(editor);
      const started = performance.now();
      const setter = Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, "value").set;
      setter.call(editor, input);
      editor.dispatchEvent(new InputEvent("input", { bubbles: true }));
      requestAnimationFrame(() => requestAnimationFrame(() => {
        const elapsed = performance.now() - started;
        editor.remove();
        resolve(elapsed);
      }));
    }), { input: text, wrapMode: wrap });
  }

  async function sample(size, activity) {
    const text = inputs.get(size);
    await saveProgress("measure_detached_textareas");
    const detachedWrapFrameMs = await measureDetachedTextareaFrame(text, "soft");
    const detachedNoWrapFrameMs = await measureDetachedTextareaFrame(text, "off");
    await saveProgress("clear_editor");
    await selectSourceContents();
    await page.keyboard.press("Backspace");
    await expect(preview).toHaveCount(0);
    await selectSourceContents();
    const profiler = process.env.CLEANTEXT_GUI_PROFILE_INPUT === "1"
      ? await page.context().newCDPSession(page)
      : undefined;
    if (profiler) {
      await profiler.send("Profiler.enable");
      await profiler.send("Profiler.setSamplingInterval", { interval: 1000 });
      await profiler.send("Profiler.start");
    }
    await saveProgress("insert_text");
    const began = performance.now();
    const inputEventToFrameMs = await pasteSourceText(text);
    let inputCpuProfile;
    const inputAutomationRoundTripMs = performance.now() - began;
    if (profiler) {
      const { profile } = await profiler.send("Profiler.stop");
      const sampledMicros = new Map();
      profile.samples?.forEach((nodeId, index) => {
        sampledMicros.set(nodeId, (sampledMicros.get(nodeId) ?? 0) + (profile.timeDeltas?.[index] ?? 0));
      });
      const frames = new Map(profile.nodes.map((node) => [node.id, node.callFrame]));
      inputCpuProfile = {
        sampled_ms: [...sampledMicros.values()].reduce((total, elapsed) => total + elapsed, 0) / 1000,
        top_functions: [...sampledMicros.entries()]
          .sort((left, right) => right[1] - left[1])
          .slice(0, 30)
          .map(([nodeId, elapsed]) => ({
            function: frames.get(nodeId)?.functionName || "(anonymous)",
            url: frames.get(nodeId)?.url ?? "",
            line: frames.get(nodeId)?.lineNumber ?? 0,
            self_ms: elapsed / 1000,
          })),
      };
      await profiler.detach();
    }
    await saveProgress("wait_for_clean_ready");
    await expect(ui("Clean text")).toBeEnabled();
    const inputReadyMs = performance.now() - began;
    const view = await ui("Clean text").evaluate((button) => new Promise((resolve, reject) => {
      const beganAt = performance.now();
      const initialDeltas = window.cleantextBenchmark?.deltas ?? 0;
      const rendered = () => document.querySelector("[data-testid=result-preview] :is(.markdown-preview,.document-source,.preview-limit)");
      const timeout = setTimeout(() => {
        observer.disconnect();
        reject(new Error("Cleanup never produced a rendered preview."));
      }, 120_000);
      const observer = new MutationObserver(() => {
        if (!rendered()) return;
        observer.disconnect();
        clearTimeout(timeout);
        requestAnimationFrame(() => resolve({
          latency: performance.now() - beganAt,
          deltas: (window.cleantextBenchmark?.deltas ?? 0) - initialDeltas,
        }));
      });
      observer.observe(document.body, { childList: true, subtree: true });
      button.click();
    }));
    const tab = ui("Source text");
    if (await tab.isVisible()) await tab.evaluate((button) => button.click());
    const cleaned = await preview.locator(".document-source").textContent();
    const back = ui("Rendered preview");
    if (await back.isVisible()) await back.evaluate((button) => button.click());
    return { activity, size, input_bytes: Buffer.byteLength(text), input_ms: inputReadyMs,
      input_automation_round_trip_ms: inputAutomationRoundTripMs,
      input_event_to_frame_ms: inputEventToFrameMs,
      ...(inputCpuProfile ? { input_cpu_profile: inputCpuProfile } : {}),
      detached_wrap_frame_ms: detachedWrapFrameMs,
      detached_no_wrap_frame_ms: detachedNoWrapFrameMs,
      clean_and_render_ms: view.latency, streamed_deltas_during_cleanup: view.deltas,
      sha256: createHash("sha256").update(cleaned).digest("hex") };
  }

  async function series(activity, sizes, repeat) {
    for (const size of sizes) {
      const runs = [];
      for (let index = 0; index < repeat; index += 1) runs.push(await sample(size, activity));
      const times = runs.map((item) => item.clean_and_render_ms).sort((left, right) => left - right);
      results.push({ activity, size, runs, p50_ms: median(times), p95_ms: times[Math.ceil(times.length * .95) - 1] });
      await save();
    }
  }

  async function save() {
    await writeFile(path.join(output, "candidate-native-application.json"),
      JSON.stringify({ runtime: "Windows WebView2 and packaged Python", startup_ms: startupMs, results }, null, 2) + "\n");
  }

  const repeats = Number(process.env.CLEANTEXT_GUI_REPEATS ?? 5);
  await series("without model loaded", cases, repeats);
  await save();
  if (process.env.CLEANTEXT_GUI_CLEANING_ONLY === "1") return;
  await ui("Settings & About").evaluate((button) => button.click());
  await ui("AI and models").evaluate((button) => button.click());
  const model = page.locator(".model-row").filter({ hasText: "Qwen3.5-2B" });
  await expect(model.getByRole("button", { name: "Load", exact: true })).toBeVisible({ timeout: 30_000 });
  await model.getByRole("button", { name: "Load", exact: true }).evaluate((button) => button.click());
  await expect(model.getByRole("button", { name: "Unload", exact: true })).toBeVisible({ timeout: 90_000 });
  await ui("Text cleanup").evaluate((button) => button.click());
  const demanding = cases.filter((size) => size >= 102400);
  await series("model loaded and idle", demanding.length ? demanding : [cases.at(-1)], 5);
  await save();

  // The UI changes workspaces by cancelling its writing request. Use the same
  // Tauri IPC contract directly to keep real inference running during cleaning.
  await page.evaluate(() => {
    const bridge = window.__TAURI_INTERNALS__;
    const cancellationId = crypto.randomUUID();
    const state = { deltas: 0, cancellationId, ended: false, error: "" };
    window.cleantextBenchmark = state;
    const callback = bridge.transformCallback((message) => {
      if (message?.message?.event === "delta") state.deltas += 1;
    });
    void bridge.invoke("engine_request", {
      request: { protocolVersion: 1, requestId: cancellationId, cancellationId, operation: "intelligence.generate",
        payload: { modelId: "qwen3.5-2b-q4km", system: "Write the requested original prose.",
          text: "Write a detailed 1200-word fictional travel journal covering each day of a week. Use full paragraphs and concrete observations.",
          maxTokens: 2048, temperature: 0.4 } },
      progress: "__CHANNEL__:" + callback,
    }).catch((error) => { state.error = String(error); }).finally(() => { state.ended = true; });
  });
  try {
    await page.waitForFunction(() => window.cleantextBenchmark.deltas > 0 || window.cleantextBenchmark.ended, undefined, { timeout: 90_000 });
    const start = await page.evaluate(() => window.cleantextBenchmark);
    if (start.ended) throw new Error("The concurrent inference finished early: " + start.error);
    await series("during real model inference", demanding.length ? demanding : [cases.at(-1)], 3);
    await save();
    const concurrent = results.filter((item) => item.activity === "during real model inference");
    if (concurrent.some((item) => item.runs.every((run) => run.streamed_deltas_during_cleanup === 0))) {
      throw new Error("A concurrent series had no streaming deltas during cleanup.");
    }
  } finally {
    await page.evaluate(() => window.__TAURI_INTERNALS__.invoke("cancel_request", {
      cancellationId: window.cleantextBenchmark.cancellationId,
    }));
  }
}
