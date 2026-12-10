from __future__ import annotations

from collections.abc import Iterable, Iterator
from typing import Any

import httpx
import openai

from cleantext_studio.intelligence.runtime import LlamaRuntime

from .base import LLMProvider
from .exceptions import (
    NetworkError,
    ProviderServerError,
    RequestTimeoutError,
    UserCancelledError,
)
from .models import OptimizationMode, ProviderConfig
from .prompts import build_messages
from .response_parser import parse_response
from .schemas import OptimizationResponse


class LocalLlamaProvider(LLMProvider):
    """OpenAI-compatible adapter for a CleanText-managed llama.cpp process."""

    def __init__(
        self,
        config: ProviderConfig,
        runtime: LlamaRuntime,
    ) -> None:
        api_key = runtime.session_api_key
        if api_key is None:
            raise ValueError("Load a managed local inference runtime before creating its provider.")
        super().__init__(config, api_key=api_key)
        self.runtime = runtime
        self.last_usage: dict[str, int] = {}
        self.client = openai.OpenAI(
            api_key=api_key,
            base_url=config.base_url,
            timeout=config.timeout,
            max_retries=0,
            http_client=openai.DefaultHttpxClient(trust_env=False),
        )

    def count_tokens(self, texts: list[str]) -> list[int]:
        """Count raw text with the loaded model's tokenizer, excluding chat framing."""
        endpoint = self.config.base_url.removesuffix("/v1") + "/tokenize"
        key = self.runtime.session_api_key
        if not key:
            raise NetworkError("Load the local model before counting tokens.")
        try:
            with httpx.Client(trust_env=False, timeout=20) as client:
                counts = []
                for text in texts:
                    response = client.post(endpoint, json={"content": text, "add_special": False},
                                           headers={"Authorization": f"Bearer {key}"})
                    response.raise_for_status()
                    tokens = response.json().get("tokens")
                    if not isinstance(tokens, list):
                        raise ProviderServerError("The local tokenizer returned an invalid result.")
                    counts.append(len(tokens))
                return counts
        except (httpx.HTTPError, ValueError) as exc:
            raise NetworkError("The local tokenizer did not respond.") from exc

    def test_connection(self) -> None:
        try:
            self.client.models.list()
        except Exception as exc:
            raise self._translate(exc) from exc

    def list_models(self) -> list[str]:
        try:
            return [item.id for item in self.client.models.list().data]
        except Exception as exc:
            raise self._translate(exc) from exc

    def generate_text(
        self,
        system: str,
        user: str,
        *,
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> Iterator[str]:
        if self._cancelled.is_set():
            raise UserCancelledError("Operation cancelled")
        self.last_usage = {}
        try:
            stream = self.client.chat.completions.create(
                model=self.config.model,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
                max_tokens=max_tokens or self.config.max_output_tokens,
                temperature=self.config.temperature if temperature is None else temperature,
                stream=True,
                stream_options={"include_usage": True},
            )
            try:
                yield from _filter_reasoning_chunks(self._response_text_chunks(stream))
            finally:
                stream.close()
        except UserCancelledError:
            raise
        except Exception as exc:
            raise self._translate(exc) from exc

    def _response_text_chunks(self, stream: object) -> Iterator[str]:
        if not isinstance(stream, Iterable):
            raise ProviderServerError("Local inference returned a non-streaming response.")
        for raw_chunk in stream:
            chunk: Any = raw_chunk
            if self._cancelled.is_set():
                raise UserCancelledError("Operation cancelled")
            if chunk.usage is not None:
                self.last_usage = {
                    name: int(value)
                    for name, value in (
                        ("prompt_tokens", chunk.usage.prompt_tokens),
                        ("completion_tokens", chunk.usage.completion_tokens),
                        ("total_tokens", chunk.usage.total_tokens),
                    )
                    if value is not None
                }
            if chunk.choices and chunk.choices[0].delta.content:
                self.runtime.touch()
                yield str(chunk.choices[0].delta.content)

    def optimize_document(
        self, text: str, mode: OptimizationMode, custom_task: str = ""
    ) -> OptimizationResponse:
        if self._cancelled.is_set():
            raise UserCancelledError("Operation cancelled")
        system, user = build_messages(text, mode, custom_task)
        try:
            response = self.client.chat.completions.create(
                model=self.config.model,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
                max_tokens=self.config.max_output_tokens,
                temperature=self.config.temperature,
                response_format={"type": "json_object"},
            )
            content = response.choices[0].message.content or ""
            self.runtime.touch()
            return parse_response(content)
        except Exception as exc:
            if isinstance(exc, UserCancelledError):
                raise
            raise self._translate(exc) from exc

    @staticmethod
    def _translate(exc: Exception) -> Exception:
        if isinstance(exc, openai.APITimeoutError):
            return RequestTimeoutError("Local inference did not complete before the timeout.")
        if isinstance(exc, openai.APIConnectionError):
            return NetworkError("The managed local inference process is not responding.")
        return ProviderServerError("Local inference request failed.")


def _filter_reasoning_chunks(chunks: Iterable[str]) -> Iterator[str]:
    """Suppress Qwen reasoning blocks, including markers split across chunks."""
    opening = "<think>"
    closing = "</think>"
    buffered = ""
    in_reasoning = False
    for chunk in chunks:
        buffered += chunk
        while buffered:
            if in_reasoning:
                end = buffered.find(closing)
                if end >= 0:
                    buffered = buffered[end + len(closing) :]
                    in_reasoning = False
                    continue
                buffered = buffered[-(len(closing) - 1) :]
                break
            start = buffered.find(opening)
            if start >= 0:
                if start:
                    yield buffered[:start]
                buffered = buffered[start + len(opening) :]
                in_reasoning = True
                continue
            safe_length = max(0, len(buffered) - len(opening) + 1)
            if safe_length:
                yield buffered[:safe_length]
                buffered = buffered[safe_length:]
            break
    if not in_reasoning and buffered:
        yield buffered
