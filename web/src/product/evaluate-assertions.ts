import type { checkAssertions } from "./assertion-rules";

export function evaluateAssertions(text: string, rules: string, signal: AbortSignal): Promise<ReturnType<typeof checkAssertions>> {
  if (signal.aborted) return Promise.reject(signal.reason);
  if (!rules.trim()) return Promise.resolve([]);
  return new Promise((resolve, reject) => {
    const worker = new Worker(new URL("./assertions-worker.ts", import.meta.url), { type: "module" });
    const dispose = () => {
      window.clearTimeout(timeout);
      worker.terminate();
      signal.removeEventListener("abort", abort);
    };
    const abort = () => { dispose(); reject(signal.reason); };
    const timeout = window.setTimeout(() => { dispose(); reject(new Error("resource_limit")); }, 3000);
    signal.addEventListener("abort", abort, { once: true });
    worker.onmessage = (event: MessageEvent<ReturnType<typeof checkAssertions>>) => { dispose(); resolve(event.data); };
    worker.onerror = () => { dispose(); reject(new Error("engine_failure")); };
    worker.postMessage({ text, rules });
  });
}
