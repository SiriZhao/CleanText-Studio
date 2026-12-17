"""Deterministic Unicode script, boundary, and plural helpers."""

from __future__ import annotations

import string
import unicodedata
from collections import Counter
from dataclasses import dataclass
from enum import StrEnum
from functools import lru_cache


class Script(StrEnum):
    HAN = "han"
    HIRAGANA = "hiragana"
    KATAKANA = "katakana"
    HANGUL = "hangul"
    LATIN = "latin"
    CYRILLIC = "cyrillic"
    ARABIC = "arabic"
    DEVANAGARI = "devanagari"
    COMMON = "common"
    UNKNOWN = "unknown"


def _between(value: int, *ranges: tuple[int, int]) -> bool:
    return any(start <= value <= end for start, end in ranges)


@lru_cache(maxsize=4096)
def classify_script(character: str) -> Script:
    if not character:
        return Script.UNKNOWN
    value = ord(character[0])
    if _between(value, (0x3400, 0x4DBF), (0x4E00, 0x9FFF), (0xF900, 0xFAFF)):
        return Script.HAN
    if _between(value, (0x3040, 0x309F)):
        return Script.HIRAGANA
    if _between(value, (0x30A0, 0x30FF), (0x31F0, 0x31FF), (0xFF65, 0xFF9F)):
        return Script.KATAKANA
    if _between(value, (0x1100, 0x11FF), (0x3130, 0x318F), (0xAC00, 0xD7AF)):
        return Script.HANGUL
    if _between(value, (0x0400, 0x052F), (0x2DE0, 0x2DFF), (0xA640, 0xA69F)):
        return Script.CYRILLIC
    if _between(value, (0x0600, 0x06FF), (0x0750, 0x077F), (0x08A0, 0x08FF), (0xFB50, 0xFDFF), (0xFE70, 0xFEFF)):
        return Script.ARABIC
    if _between(value, (0x0900, 0x097F), (0xA8E0, 0xA8FF)):
        return Script.DEVANAGARI
    category = unicodedata.category(character[0])
    if category[0] in {"P", "S", "N", "Z", "M", "C"}:
        return Script.COMMON
    if "LATIN" in unicodedata.name(character[0], ""):
        return Script.LATIN
    return Script.UNKNOWN


SPACE_DELIMITED = {Script.LATIN, Script.CYRILLIC, Script.ARABIC, Script.DEVANAGARI, Script.HANGUL}
CJK_CONTINUOUS = {Script.HAN, Script.HIRAGANA, Script.KATAKANA}
SENTENCE_TERMINATORS = frozenset("。！？；.!?;؟؛।॥…")
CLOSING_PUNCTUATION = frozenset("'\"’”»›」』】）》〉〕］}）)")
OPENING_PUNCTUATION = frozenset("'\"‘“«‹「『【（《〈〔［{(")
NO_SPACE_AROUND = frozenset("-/‐‑‒–—'’\\")


_ASCII_LETTERS = string.ascii_letters.encode("ascii")


def script_counts(text: str) -> Counter[Script]:
    if text.isascii():
        count = len(text) - len(text.encode("ascii").translate(None, _ASCII_LETTERS))
        return Counter({Script.LATIN: count}) if count else Counter()
    return Counter(
        script
        for character in text
        if (script := classify_script(character)) not in {Script.COMMON, Script.UNKNOWN}
    )


@dataclass(frozen=True, slots=True)
class ScriptContext:
    dominant_scripts: tuple[Script, ...]
    mixed_script_ratio: float
    rtl_required: bool
    sentence_terminators: frozenset[str] = SENTENCE_TERMINATORS

    @classmethod
    def analyze(cls, text: str) -> ScriptContext:
        return cls.from_counts(script_counts(text))

    @classmethod
    def from_counts(cls, counts: Counter[Script]) -> ScriptContext:
        total = sum(counts.values())
        if not total:
            return cls((), 0.0, False)
        largest = max(counts.values())
        dominant = tuple(script for script, count in counts.most_common() if count >= max(1, largest // 3))
        return cls(dominant, 1.0 - largest / total, counts[Script.ARABIC] / total >= 0.2)


def is_sentence_complete(text: str) -> bool:
    value = text.rstrip()
    while value and value[-1] in CLOSING_PUNCTUATION:
        value = value[:-1].rstrip()
    return bool(value and value[-1] in SENTENCE_TERMINATORS)


def needs_joining_space(left: str, right: str) -> bool:
    if not left or not right or left[-1].isspace() or right[0].isspace():
        return False
    a, b = left[-1], right[0]
    if b in CLOSING_PUNCTUATION or a in OPENING_PUNCTUATION:
        return False
    if a in NO_SPACE_AROUND or b in NO_SPACE_AROUND:
        return False
    left_script, right_script = classify_script(a), classify_script(b)
    if left_script in CJK_CONTINUOUS and right_script in CJK_CONTINUOUS:
        return False
    if left_script in SPACE_DELIMITED and right_script in SPACE_DELIMITED:
        return True
    if a.isdigit() and (b.isalpha() or right_script in SPACE_DELIMITED):
        return True
    if b.isdigit() and left_script in SPACE_DELIMITED:
        return True
    return left_script == right_script == Script.UNKNOWN and a.isalpha() and b.isalpha()


def join_text(left: str, right: str) -> str:
    return left + (" " if needs_joining_space(left, right) else "") + right


def plural_category(locale: str, count: int | float) -> str:
    """Small CLDR-compatible subset for the twelve shipped locales."""
    language = locale.split("_", 1)[0].lower()
    number = abs(count)
    integer = int(number)
    if language == "ar":
        if number == 0:
            return "zero"
        if number == 1:
            return "one"
        if number == 2:
            return "two"
        modulo = integer % 100
        if 3 <= modulo <= 10:
            return "few"
        if 11 <= modulo <= 99:
            return "many"
        return "other"
    if language == "ru":
        if number != integer:
            return "other"
        if integer % 10 == 1 and integer % 100 != 11:
            return "one"
        if 2 <= integer % 10 <= 4 and not 12 <= integer % 100 <= 14:
            return "few"
        if integer % 10 == 0 or 5 <= integer % 10 <= 9 or 11 <= integer % 100 <= 14:
            return "many"
        return "other"
    if language == "fr":
        return "one" if number in {0, 1} else "other"
    return "one" if number == 1 else "other"
