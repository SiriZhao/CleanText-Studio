# Phase 1 Frontend Integration Contract

**Status** Proposed UI boundary for joint review

**Protocol baseline** JSON Lines version 1 for text and document operations

**Owner** Product Experience worktree

## Scope

The React shell and workspaces are implemented without assuming that Phase 1 internal APIs exist. AI Writing, model management, and Prompt Studio show the real integration state. Prompt templates may be edited locally, while model downloads and AI generation remain unavailable until an agreed provider adapter is connected.

The UI contract below describes the data and events the front end needs. It is not a claim that the Phase 1 worktree already implements these types or operations.

## Frontend adapter shape

Keep provider details behind the optional `PlatformAdapter.intelligence` capability. The checked TypeScript definitions are in `web/src/intelligence-contract.ts`. The preview ships without a provider. An adapter can return a generation result for inspection and regeneration while the UI owns applying an accepted result to the active document.

```ts
type ModelLifecycle =
  | "available"
  | "queued"
  | "downloading"
  | "verifying"
  | "loading"
  | "ready"
  | "unloading"
  | "failed";

interface ModelDescriptor {
  id: string;
  provider: "local" | "openai" | "anthropic" | "custom";
  name: string;
  version?: string;
  parameterCount?: string;
  quantization?: string;
  sizeBytes?: number;
  installed: boolean;
  lifecycle: ModelLifecycle;
}

interface TaskProgress {
  requestId: string;
  phase: "queued" | "downloading" | "verifying" | "loading" | "generating" | "completed";
  completedBytes?: number;
  totalBytes?: number;
  completedTokens?: number;
  totalTokens?: number;
  percent?: number;
}

interface TextGenerationRequest {
  requestId: string;
  modelId: string;
  operation: "rewrite" | "expand" | "shorten" | "custom";
  text: string;
  instruction?: string;
  promptId?: string;
  temperature?: number;
  maxTokens?: number;
}

interface TextGenerationResult {
  requestId: string;
  text: string;
  modelId: string;
  provider: string;
  usage?: { inputTokens?: number; outputTokens?: number };
}

interface IntelligenceAdapter {
  listModels(signal?: AbortSignal): Promise<ModelDescriptor[]>;
  downloadModel(modelId: string, progress: (event: TaskProgress) => void, signal?: AbortSignal): Promise<void>;
  loadModel(modelId: string, signal?: AbortSignal): Promise<ModelDescriptor>;
  unloadModel(modelId: string, signal?: AbortSignal): Promise<void>;
  generate(request: TextGenerationRequest, progress: (event: TaskProgress) => void, signal?: AbortSignal): Promise<TextGenerationResult>;
  saveCredential(provider: string, secret: string): Promise<void>;
  removeCredential(provider: string): Promise<void>;
}
```

The implementation should adapt field names and provider values when the Phase 1 owner presents the real backend types. Do not force the backend to mirror UI naming when an adapter can preserve both boundaries.

## Task behavior

- Each operation receives a unique `requestId` before work starts.
- Progress events carry that ID, a stable phase, and only the counters that apply to the phase.
- Cancellation is idempotent. A cancelled task resolves as a typed `cancelled` result or rejects with a stable cancellation code.
- A UI may keep the prior accepted text while a new generation runs. New output does not replace user text until the user accepts it.
- Progress can be unknown. The UI shows an indeterminate state instead of invented percentages.
- Model download completion is reported only after checksum and metadata validation finish.
- Credentials are stored through the desktop credential adapter and never persisted in browser local storage, prompts, logs, or UI state snapshots.

## Error categories

The adapter maps backend details into these stable categories while preserving a safe localized message for the user.

| Code | Meaning |
|---|---|
| `unsupported_protocol` | The caller and engine use incompatible protocol versions |
| `unsupported_operation` | The selected backend does not implement the requested capability |
| `invalid_request` | Required request fields are missing or invalid |
| `model_not_found` | The selected model is not installed or available |
| `model_load_failed` | A model could not be initialized |
| `download_failed` | A model download or integrity check failed |
| `provider_unavailable` | A configured provider cannot be reached |
| `credential_missing` | A required key is not configured |
| `rate_limited` | The provider rejected the request due to rate limits |
| `resource_limit` | Input, output, memory, or frame limits were exceeded |
| `cancelled` | The user cancelled the operation |
| `engine_exit` | The sidecar stopped before completing the request |
| `engine_failure` | An unexpected local engine error occurred |

Never put provider response bodies, credentials, model files, or source text in diagnostic logs.

## JSON Lines transport

The current sidecar protocol uses one UTF-8 JSON frame per line. Requests and responses carry `protocolVersion: 1` and a `requestId`. The current Python bridge supports `health`, `clean`, `convert`, `import`, and `export`, plus `progress` frames and bounded frame sizes. The native shell accepts `health`, `clean`, and `convert` from the WebView. Native import and export go through file dialogs.

Phase 1 operations are future additions. Do not send `model.*`, `ai.*`, credential values, or `prompt.*` messages to the current production sidecar until request schemas and cancellation behavior have been reviewed together.

Proposed extension frames may use the same envelope.

```json
{"protocolVersion":1,"requestId":"request-uuid","operation":"ai.generate","payload":{"modelId":"provider/model","mode":"rewrite","text":"..."}}
{"protocolVersion":1,"event":"progress","requestId":"request-uuid","phase":"generating","completedTokens":24}
{"protocolVersion":1,"requestId":"request-uuid","ok":true,"result":{"text":"...","modelId":"provider/model"}}
```

The Python cancel operation targets an active request ID. Tauri forwards request-scoped progress through an IPC channel and sends a cooperative cancellation frame for the active cleanup or conversion request. Core operations stop at their cancellation checkpoints. Before adopting concurrent model tasks or token streaming, agree on scheduling, stream backpressure and cancellation latency.

## Prompt Studio boundary

Prompt templates expose a stable ID, localized or user-authored title, instruction text, and optional operation category. The UI passes the chosen template ID and rendered instruction into a generation request. Rendering variables and sanitization remain the backend's responsibility when it owns provider payload creation.

Phase 1 should specify whether templates are bundled defaults, user records, or both, plus migration behavior for local drafts already stored by the React preview.

## Acceptance before enabling AI controls

1. The Phase 1 owner confirms model metadata, operation names, prompt payloads, credential ownership, and error mapping.
2. Tauri relays progress for the matching request without exposing arbitrary process access.
3. Cancellation stops only the selected task and returns a stable cancelled outcome.
4. A real local model returns output through the shared desktop workspace.
5. BYOK secrets stay outside persistent frontend state and logs.
6. Web capability checks hide local inference controls and keep the desktop download link.
7. Contract tests use deterministic adapter fixtures. They do not make a fake model look available in the production interface.
