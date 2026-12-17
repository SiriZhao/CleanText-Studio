import hashlib
import json
from enum import StrEnum
from typing import Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, Field, field_validator


class ProviderType(StrEnum):
    OPENAI = "openai"
    DEEPSEEK = "deepseek"
    ANTHROPIC = "anthropic"
    GEMINI = "gemini"
    OPENAI_COMPATIBLE = "openai_compatible"
    LOCAL = "local"


class OptimizationMode(StrEnum):
    STRUCTURE = "structure"
    LINE_BREAKS = "line_breaks"
    LIGHT_CLEANUP = "light_cleanup"
    LIST_NATURALIZATION = "list_naturalization"
    ACADEMIC_STRUCTURE = "academic_structure"
    CUSTOM = "custom"


class ProviderConfig(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    provider_type: ProviderType
    base_url: str = Field(max_length=500)
    model: str = Field(min_length=1, max_length=200)
    timeout: float = Field(60, ge=5, le=600)
    max_output_tokens: int = Field(4096, ge=128, le=100_000)
    temperature: float = Field(0.1, ge=0, le=2)
    structured_output: bool = True
    custom_headers: dict[str, str] = Field(default_factory=dict)
    # Older provider files used the display name as the keyring account.
    credential_scope: Literal["endpoint"] | None = None

    @property
    def credential_name(self) -> str:
        if self.credential_scope is None:
            return self.name
        identity = json.dumps([self.name, self.provider_type.value, self.base_url])
        # Longer than any valid legacy profile name, avoiding account collisions.
        return "cleantext:endpoint:v1:" + hashlib.sha256(identity.encode()).hexdigest()

    @field_validator("base_url")
    @classmethod
    def validate_url(cls, value: str, info: object) -> str:
        if any(c.isspace() or ord(c) < 32 or ord(c) == 127 or c in "\\?#" for c in value):
            raise ValueError("Invalid provider endpoint")
        target = urlsplit(value)
        if not target.hostname or target.username is not None or target.port == 0:
            raise ValueError("Invalid provider endpoint")
        if target.scheme != "https" and not (
            target.scheme == "http" and target.hostname in {"localhost", "127.0.0.1", "::1"}
        ):
            raise ValueError("Only HTTPS or local HTTP endpoints are allowed")
        return value.rstrip("/")

    @field_validator("custom_headers")
    @classmethod
    def validate_headers(cls, value: dict[str, str]) -> dict[str, str]:
        if any("\r" in k + v or "\n" in k + v for k, v in value.items()):
            raise ValueError("Header newline injection rejected")
        forbidden = {"authorization", "cookie", "proxy-authorization"}
        if any(k.lower() in forbidden for k in value):
            raise ValueError("Authentication headers must use the credential store")
        return value
