from __future__ import annotations

import json
from collections.abc import Iterator

import httpx

from .base import LLMProvider
from .exceptions import (
    AuthenticationError,
    ModelNotFoundError,
    NetworkError,
    PermissionDeniedError,
    ProviderServerError,
    RateLimitError,
    RequestTimeoutError,
    UserCancelledError,
)
from .models import OptimizationMode, ProviderConfig
from .prompts import build_messages
from .response_parser import parse_response
from .schemas import OptimizationResponse


class GeminiProvider(LLMProvider):
    """Direct Google Generative Language API adapter for optional BYOK use."""

    def __init__(self, config: ProviderConfig, api_key: str) -> None:
        super().__init__(config, api_key)
        self.client = httpx.Client(
            base_url=config.base_url,
            headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
            timeout=config.timeout,
        )

    def test_connection(self) -> None:
        self.list_models()

    def list_models(self) -> list[str]:
        try:
            response = self.client.get("models")
            self._raise_for_status(response)
            payload = response.json()
            models = payload.get("models", [])
            return [
                str(item["name"]).removeprefix("models/")
                for item in models
                if isinstance(item, dict)
                and isinstance(item.get("name"), str)
                and "generateContent" in item.get("supportedGenerationMethods", [])
            ]
        except Exception as exc:
            raise self._translate(exc) from exc

    def optimize_document(
        self, text: str, mode: OptimizationMode, custom_task: str = ""
    ) -> OptimizationResponse:
        if self._cancelled.is_set():
            raise UserCancelledError("Operation cancelled")
        system, user = build_messages(text, mode, custom_task)
        payload = self._request_payload(system, user, structured=True)
        try:
            response = self.client.post(self._model_path(), json=payload)
            self._raise_for_status(response)
            return parse_response(_response_text(response.json()))
        except UserCancelledError:
            raise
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
        payload = self._request_payload(
            system,
            user,
            max_tokens=max_tokens,
            temperature=temperature,
        )
        try:
            with self.client.stream(
                "POST", self._model_path(stream=True), json=payload
            ) as response:
                self._raise_for_status(response)
                for line in response.iter_lines():
                    if self._cancelled.is_set():
                        raise UserCancelledError("Operation cancelled")
                    if not line or not line.startswith("data:"):
                        continue
                    data = line.removeprefix("data:").strip()
                    if not data:
                        continue
                    try:
                        payload = json.loads(data)
                    except json.JSONDecodeError:
                        continue
                    text = _response_text(payload)
                    if text:
                        yield text
        except UserCancelledError:
            raise
        except Exception as exc:
            raise self._translate(exc) from exc

    def _request_payload(
        self,
        system: str,
        user: str,
        *,
        structured: bool = False,
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> dict[str, object]:
        generation_config: dict[str, object] = {
            "temperature": self.config.temperature if temperature is None else temperature,
            "maxOutputTokens": max_tokens or self.config.max_output_tokens,
        }
        if structured:
            generation_config["responseMimeType"] = "application/json"
        return {
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": user}]}],
            "generationConfig": generation_config,
        }

    def _model_path(self, *, stream: bool = False) -> str:
        action = "streamGenerateContent?alt=sse" if stream else "generateContent"
        return f"models/{self.config.model}:{action}"

    @staticmethod
    def _raise_for_status(response: httpx.Response) -> None:
        if response.is_error:
            response.raise_for_status()

    @staticmethod
    def _translate(exc: Exception) -> Exception:
        if isinstance(exc, (AuthenticationError, PermissionDeniedError, ModelNotFoundError)):
            return exc
        if isinstance(exc, httpx.TimeoutException):
            return RequestTimeoutError("Gemini request timed out.")
        if isinstance(exc, httpx.ConnectError):
            return NetworkError("Gemini network connection failed.")
        if isinstance(exc, httpx.HTTPStatusError):
            status = exc.response.status_code
            if status in {401, 403}:
                return AuthenticationError("Gemini API authentication failed.")
            if status == 404:
                return ModelNotFoundError("Gemini model or endpoint was not found.")
            if status == 429:
                return RateLimitError("Gemini rate limit reached.")
            return ProviderServerError(f"Gemini request failed with HTTP {status}.")
        if isinstance(exc, (httpx.HTTPError, ValueError, KeyError, TypeError)):
            return ProviderServerError("Gemini returned an invalid response.")
        return ProviderServerError("Gemini request failed.")


def _response_text(payload: object) -> str:
    if not isinstance(payload, dict):
        return ""
    candidates = payload.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        return ""
    candidate = candidates[0]
    if not isinstance(candidate, dict):
        return ""
    content = candidate.get("content")
    if not isinstance(content, dict):
        return ""
    parts = content.get("parts")
    if not isinstance(parts, list):
        return ""
    return "".join(
        str(part.get("text", ""))
        for part in parts
        if isinstance(part, dict) and isinstance(part.get("text"), str)
    )
