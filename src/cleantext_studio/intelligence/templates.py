from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any

_ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9._-]{1,79}$")
_VARIABLE_PATTERN = re.compile(r"\{\{([a-zA-Z_][a-zA-Z0-9_]*)\}\}")
_FORBIDDEN_KEYS = {"command", "execute", "executable", "script", "python", "shell"}


@dataclass(slots=True, frozen=True)
class PromptTemplate:
    id: str
    name: str
    version: str
    author: str
    scenario: str
    language: str
    structure: str
    description: str = ""
    variables: tuple[str, ...] = ()
    license: str = "MIT"
    examples: tuple[str, ...] = ()
    official: bool = False
    favorite: bool = False

    def __post_init__(self) -> None:
        if not _ID_PATTERN.fullmatch(self.id):
            raise ValueError("Template id must use lowercase letters, digits, dots, _ or -.")
        for name, value, limit in (
            ("name", self.name, 160),
            ("version", self.version, 40),
            ("author", self.author, 160),
            ("scenario", self.scenario, 80),
            ("language", self.language, 40),
            ("structure", self.structure, 50_000),
            ("license", self.license, 120),
        ):
            if not value.strip() or len(value) > limit:
                raise ValueError(f"Invalid template {name}.")
        if len(self.description) > 2_000:
            raise ValueError("Invalid template description.")
        if len(self.variables) > 100 or len(self.examples) > 20:
            raise ValueError("Template contains too many variables or examples.")
        if any(not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", item) for item in self.variables):
            raise ValueError("Template variable names must be simple identifiers.")
        used = set(_VARIABLE_PATTERN.findall(self.structure))
        if used - set(self.variables):
            raise ValueError(f"Undeclared template variables: {sorted(used - set(self.variables))}")

    def render(self, values: dict[str, str]) -> str:
        missing = [name for name in self.variables if name not in values]
        if missing:
            raise ValueError(f"Missing template values: {', '.join(missing)}")
        return _VARIABLE_PATTERN.sub(
            lambda match: values[match.group(1)], self.structure
        )

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result.pop("official", None)
        result["variables"] = list(self.variables)
        result["examples"] = list(self.examples)
        return result

    @classmethod
    def from_dict(cls, value: dict[str, Any], *, official: bool = False) -> PromptTemplate:
        if _contains_executable_field(value):
            raise ValueError("Templates are data only; executable fields are not allowed.")
        allowed = {
            "id", "name", "version", "author", "scenario", "language", "structure",
            "description", "variables", "license", "examples", "favorite",
        }
        unknown = set(value) - allowed
        if unknown:
            raise ValueError(f"Unsupported template fields: {sorted(unknown)}")
        normalized = dict(value)
        normalized["variables"] = tuple(normalized.get("variables", ()))
        normalized["examples"] = tuple(normalized.get("examples", ()))
        normalized["official"] = official
        return cls(**normalized)


def _contains_executable_field(value: Any) -> bool:
    if isinstance(value, dict):
        return any(
            key.lower() in _FORBIDDEN_KEYS or _contains_executable_field(item)
            for key, item in value.items()
        )
    if isinstance(value, list):
        return any(_contains_executable_field(item) for item in value)
    return False


class PromptTemplateStore:
    """Keep bundled templates read-only and user templates in an isolated data file."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def load_official(self) -> list[PromptTemplate]:
        source = Path(__file__).with_name("prompt_templates") / "official.json"
        if not source.is_file():
            return []
        payload = json.loads(source.read_text(encoding="utf-8"))
        if payload.get("schema_version") != 1 or not isinstance(
            payload.get("templates"), list
        ):
            raise ValueError("Unsupported bundled template collection.")
        templates = [
            PromptTemplate.from_dict(item, official=True)
            for item in payload["templates"]
        ]
        identifiers = [template.id for template in templates]
        if len(identifiers) != len(set(identifiers)):
            raise ValueError("Duplicate bundled template id.")
        return templates

    def load(self) -> list[PromptTemplate]:
        if not self.path.exists():
            return []
        payload = json.loads(self.path.read_text(encoding="utf-8"))
        if payload.get("schema_version") != 1 or not isinstance(payload.get("templates"), list):
            raise ValueError("Unsupported template collection format.")
        templates = [PromptTemplate.from_dict(item) for item in payload["templates"]]
        identifiers = [template.id for template in templates]
        if len(identifiers) != len(set(identifiers)):
            raise ValueError("Duplicate template id.")
        return templates

    def save(self, templates: list[PromptTemplate]) -> None:
        if any(template.official for template in templates):
            raise ValueError("Official templates cannot be written to the user collection.")
        identifiers = [template.id for template in templates]
        if len(identifiers) != len(set(identifiers)):
            raise ValueError("Duplicate template id.")
        official_ids = {template.id for template in self.load_official()}
        if official_ids & set(identifiers):
            raise ValueError("User templates cannot replace official templates.")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(self.path.suffix + ".tmp")
        temporary.write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "templates": [template.to_dict() for template in templates],
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        temporary.replace(self.path)

    def export(self, destination: Path, template_ids: set[str] | None = None) -> None:
        templates = self.load()
        if template_ids is not None:
            templates = [item for item in templates if item.id in template_ids]
            missing = template_ids - {item.id for item in templates}
            if missing:
                raise ValueError(f"Unknown user templates: {sorted(missing)}")
        destination.write_text(
            json.dumps(
                {"schema_version": 1, "templates": [item.to_dict() for item in templates]},
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

    def import_file(self, source: Path) -> list[PromptTemplate]:
        payload = json.loads(source.read_text(encoding="utf-8"))
        if payload.get("schema_version") != 1 or not isinstance(payload.get("templates"), list):
            raise ValueError("Unsupported template import format.")
        imported = [PromptTemplate.from_dict(item) for item in payload["templates"]]
        official_ids = {template.id for template in self.load_official()}
        if official_ids & {template.id for template in imported}:
            raise ValueError("Imported templates cannot replace official templates.")
        existing = {item.id: item for item in self.load()}
        for template in imported:
            existing[template.id] = template
        self.save(list(existing.values()))
        return imported

    def search(self, query: str, scenario: str | None = None) -> list[PromptTemplate]:
        terms = query.casefold().split()
        templates = [*self.load_official(), *self.load()]
        return [
            template
            for template in templates
            if (scenario is None or template.scenario == scenario)
            and all(
                term in " ".join(
                    (template.name, template.description, template.structure)
                ).casefold()
                for term in terms
            )
        ]

    def set_favorite(self, template_id: str, favorite: bool) -> PromptTemplate:
        templates = self.load()
        for index, template in enumerate(templates):
            if template.id == template_id:
                updated = replace(template, favorite=favorite)
                templates[index] = updated
                self.save(templates)
                return updated
        raise ValueError("Only saved user templates can be favorited.")
