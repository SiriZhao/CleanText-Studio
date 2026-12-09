from __future__ import annotations

from dataclasses import dataclass

LLAMA_CPP_RELEASE = "b12864"


@dataclass(slots=True, frozen=True)
class ModelDescriptor:
    id: str
    name: str
    tier: str
    parameters: str
    source_model: str
    gguf_repository: str
    gguf_filename: str
    quantization: str
    license: str
    gguf_revision: str
    gguf_size_bytes: int
    gguf_sha256: str
    model_url: str
    gguf_url: str
    use_cases: tuple[str, ...]
    min_runtime_release: str = "b12864"


SUPPORTED_MODELS: tuple[ModelDescriptor, ...] = (
    ModelDescriptor(
        id="qwen3.5-2b-q4km",
        name="Qwen3.5-2B",
        tier="Lite",
        parameters="2B",
        source_model="Qwen/Qwen3.5-2B",
        gguf_repository="bartowski/Qwen_Qwen3.5-2B-GGUF",
        gguf_filename="Qwen_Qwen3.5-2B-Q4_K_M.gguf",
        quantization="Q4_K_M",
        license="Apache-2.0",
        gguf_revision="7d26695454df6de5fbcce2e58681e62dae06ce43",
        gguf_size_bytes=1_396_198_496,
        gguf_sha256="57a1085840f497d764a7fc5d346922dbde961efb54cc792ea81d694fd846a1d8",
        model_url="https://huggingface.co/Qwen/Qwen3.5-2B",
        gguf_url="https://huggingface.co/bartowski/Qwen_Qwen3.5-2B-GGUF",
        use_cases=("fast editing", "proofreading", "summaries", "prompt cleanup"),
    ),
    ModelDescriptor(
        id="qwen3.5-4b-q4km",
        name="Qwen3.5-4B",
        tier="Standard",
        parameters="4B",
        source_model="Qwen/Qwen3.5-4B",
        gguf_repository="ggml-org/Qwen3.5-4B-GGUF",
        gguf_filename="Qwen3.5-4B-Q4_K_M.gguf",
        quantization="Q4_K_M",
        license="Apache-2.0",
        gguf_revision="8d43d974efc48399cb58957ad49c8b26bf5a109c",
        gguf_size_bytes=3_032_091_584,
        gguf_sha256="217002fa8008ef4fc6d548353a3aebef055a96e6ff8e0e2c0953ef8254a89c14",
        model_url="https://huggingface.co/Qwen/Qwen3.5-4B",
        gguf_url="https://huggingface.co/ggml-org/Qwen3.5-4B-GGUF",
        use_cases=("complex rewrites", "longer documents", "research prompts", "structured editing"),
    ),
)

MODEL_BY_ID = {model.id: model for model in SUPPORTED_MODELS}


def get_model(model_id: str) -> ModelDescriptor:
    try:
        return MODEL_BY_ID[model_id]
    except KeyError as exc:
        raise ValueError(f"Unsupported built-in model: {model_id}") from exc
