import { Channel, invoke } from "@tauri-apps/api/core";
import type { ModelDescriptor } from "../intelligence-contract";

export interface NativeModel extends ModelDescriptor {
  license?: string;
  source?: string;
  revision?: string;
  recommended?: boolean;
}

export interface Catalog {
  models: NativeModel[];
  network: boolean;
  backends?: string[];
  runtime: { state: string | null; backend: string | null; version: string | null };
}

export interface EngineEvent {
  event: "delta" | "progress";
  text?: string;
  phase?: string;
  percent?: number;
  completedBytes?: number;
  totalBytes?: number;
}

export interface InferenceResult {
  text: string;
  modelId: string;
  usage?: Record<string, number>;
}

export interface InferenceOptions {
  segment?: boolean;
  temperature?: number;
  maxTokens?: number;
}

export async function nativeIntelligence<T>(
  operation: string,
  payload: object = {},
  signal?: AbortSignal,
  onEvent?: (event: EngineEvent) => void,
): Promise<T> {
  signal?.throwIfAborted();
  const id = crypto.randomUUID();
  const progress = new Channel<EngineEvent>((event) => {
    if (!signal?.aborted) onEvent?.(event);
  });
  const cancel = () => { void invoke("cancel_request", { cancellationId: id }).catch(() => undefined); };
  signal?.addEventListener("abort", cancel, { once: true });
  try {
    const result = await invoke<T>("engine_request", {
      request: { protocolVersion: 1, requestId: id, cancellationId: id, operation: "intelligence." + operation, payload },
      progress,
    });
    signal?.throwIfAborted();
    return result;
  } finally {
    signal?.removeEventListener("abort", cancel);
  }
}

export function generate(modelId: string, system: string, text: string, options: InferenceOptions,
  signal: AbortSignal, onEvent?: (event: EngineEvent) => void): Promise<InferenceResult> {
  return nativeIntelligence("generate", { modelId, system, text, ...options }, signal, onEvent);
}

export function errorKey(value: unknown): string {
  const message = typeof value === "string" ? value : value instanceof Error ? value.message : "";
  const code = message.split(":")[0];
  const known = ["authentication", "cancelled", "context_limit", "credential_missing", "network_disabled",
    "download_failed", "engine_timeout", "model_not_found", "model_not_loaded", "offline", "provider_unavailable",
    "rate_limited", "resource_limit", "invalid_provider", "checksum_mismatch"];
  return known.includes(code) ? "product.error." + code : "product.error.engine_failure";
}
