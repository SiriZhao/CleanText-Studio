export type ModelLifecycle =
  | "available" | "queued" | "downloading" | "verifying"
  | "loading" | "ready" | "unloading" | "failed";

export interface ModelDescriptor {
  id: string;
  provider: string;
  name: string;
  version?: string;
  parameterCount?: string;
  quantization?: string;
  sizeBytes?: number;
  installed: boolean;
  lifecycle: ModelLifecycle;
}

export interface IntelligenceProgress {
  requestId: string;
  phase: "queued" | "downloading" | "verifying" | "loading" | "generating" | "completed";
  completedBytes?: number;
  totalBytes?: number;
  completedTokens?: number;
  totalTokens?: number;
  percent?: number;
}

export interface IntelligenceTask {
  requestId: string;
  signal?: AbortSignal;
  onProgress?: (event: IntelligenceProgress) => void;
}

export interface PromptDefinition {
  id: string;
  title: string;
  instruction: string;
}

export interface GenerationRequest {
  modelId: string;
  operation: "rewrite" | "expand" | "shorten" | "custom" | "optimizePrompt";
  text: string;
  instruction?: string;
  promptId?: string;
}

export interface GenerationResult {
  requestId: string;
  text: string;
  modelId: string;
  provider: string;
  usage?: { inputTokens?: number; outputTokens?: number };
}

export type IntelligenceErrorCode =
  | "unsupported_protocol" | "unsupported_operation" | "invalid_request" | "model_not_found"
  | "model_load_failed" | "download_failed" | "provider_unavailable" | "credential_missing"
  | "rate_limited" | "resource_limit" | "cancelled" | "engine_exit" | "engine_failure";

export interface IntelligenceFailure {
  code: IntelligenceErrorCode;
}

export interface IntelligenceAdapter {
  listModels(signal?: AbortSignal): Promise<ModelDescriptor[]>;
  listTemplates(signal?: AbortSignal): Promise<PromptDefinition[]>;
  downloadModel(id: string, task: IntelligenceTask): Promise<ModelDescriptor>;
  loadModel(id: string, task: IntelligenceTask): Promise<ModelDescriptor>;
  unloadModel(id: string, signal?: AbortSignal): Promise<void>;
  generate(request: GenerationRequest, task: IntelligenceTask): Promise<GenerationResult>;
  saveCredential(provider: string, secret: string): Promise<void>;
  removeCredential(provider: string): Promise<void>;
}
