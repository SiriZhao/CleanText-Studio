"""Fail fast when a formal UI catalog is unreadable or incomplete.

The product must never rely on a per-key English fallback: that is precisely
what creates a mixed-language window at runtime.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).parents[1]
CATALOGS = ROOT / "src" / "cleantext_studio" / "i18n" / "translations"
REQUIRED = {"zh_CN", "zh_TW", "en_US", "ja_JP", "ko_KR", "es_ES", "fr_FR", "de_DE", "pt_BR", "ru_RU", "ar", "hi_IN"}
CONVERSION_LABELS = {"conversion.title", "conversion.send_to_ai"}


def reject_duplicate_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    catalog: dict[str, object] = {}
    for key, value in pairs:
        if key in catalog:
            raise ValueError(f"duplicate translation key: {key}")
        catalog[key] = value
    return catalog


def load_catalog(path: Path) -> dict[str, str]:
    try:
        catalog = json.loads(
            path.read_text(encoding="utf-8"), object_pairs_hook=reject_duplicate_keys
        )
    except (OSError, ValueError) as error:
        raise SystemExit(f"{path.name}: {error}") from error
    if not isinstance(catalog, dict) or any(
        not isinstance(value, str) or not value.strip() for value in catalog.values()
    ):
        raise SystemExit(f"{path.name}: expected a catalog of non-empty strings")
    return catalog


def main() -> int:
    catalogs = {path.stem: load_catalog(path) for path in sorted(CATALOGS.glob("*.json"))}
    missing = REQUIRED - catalogs.keys()
    if missing:
        raise SystemExit(f"missing translation catalogs: {sorted(missing)}")
    english = catalogs["en_US"]
    keys = set(english)
    if missing_labels := CONVERSION_LABELS - keys:
        raise SystemExit(f"missing conversion labels: {sorted(missing_labels)}")
    for code, catalog in catalogs.items():
        damaged = [key for key, value in catalog.items() if re.search(r"\?{3,}|\ufffd", value)]
        if damaged:
            raise SystemExit(f"damaged translations in {code}: {sorted(damaged)}")
        if leaked := sorted(key for key, value in catalog.items() if value.strip() in keys):
            raise SystemExit(f"raw translation keys in {code}: {leaked}")
        missing_keys = keys - set(catalog)
        unknown = set(catalog) - keys
        if missing_keys or unknown:
            details: list[str] = []
            if missing_keys:
                details.append(f"missing={sorted(missing_keys)}")
            if unknown:
                details.append(f"unknown={sorted(unknown)}")
            raise SystemExit(f"catalog key mismatch in {code}: {'; '.join(details)}")
        if code != "en_US":
            untranslated = sorted(key for key in CONVERSION_LABELS if catalog[key] == english[key])
            if untranslated:
                raise SystemExit(f"untranslated conversion labels in {code}: {untranslated}")
    print(f"translation catalogs OK: {len(catalogs)} catalogs, {len(keys)} base keys")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
