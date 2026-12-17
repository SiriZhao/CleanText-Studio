"""Unicode-safe pre-normalization with protected-region isolation."""

from __future__ import annotations

import html
import re
import unicodedata
from dataclasses import dataclass

import ftfy

from cleantext_studio.math.span_scanner import MathSpanScanner


@dataclass(frozen=True, slots=True)
class ProtectedRange:
    start: int
    end: int
    kind: str


class ProtectedRegionScanner:
    """Find regions whose spelling carries semantics before text normalization."""

    _url = re.compile(r"(?i)\b(?:https?|ftp)://[^\s<>]+")
    _inline_code = re.compile(r"(?<!`)`[^`\n]+`(?!`)")
    _fenced_code = re.compile(r"(?ms)^```[^\n]*\n.*?^```[ \t]*$")

    def scan(self, text: str) -> list[ProtectedRange]:
        candidates = [
            *(ProtectedRange(start, end, "math") for start, end in MathSpanScanner().ranges(text)),
            *(ProtectedRange(match.start(), match.end(), "code") for match in self._fenced_code.finditer(text)),
            *(ProtectedRange(match.start(), match.end(), "code") for match in self._inline_code.finditer(text)),
            *(ProtectedRange(match.start(), match.end(), "url") for match in self._url.finditer(text)),
        ]
        output: list[ProtectedRange] = []
        for region in sorted(candidates, key=lambda item: (item.start, -(item.end - item.start))):
            if output and region.start < output[-1].end:
                if region.end > output[-1].end:
                    previous = output[-1]
                    output[-1] = ProtectedRange(previous.start, region.end, previous.kind)
                continue
            output.append(region)
        return output


class SafeUnicodeNormalizer:
    """Normalize prose conservatively while preserving math, code, and URLs."""

    _spaces = re.compile(r"[\u00a0\u2000-\u200b\u202f\u205f\u3000]")

    def __init__(self) -> None:
        self.scanner = ProtectedRegionScanner()

    def normalize(self, text: str) -> str:
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        ranges = self.scanner.scan(text)
        output: list[str] = []
        cursor = 0
        # Reuse repeated short prose segments only within this document.
        # Nothing from a document survives in global caches.
        seen: dict[str, str] = {}
        for region in ranges:
            chunk = text[cursor : region.start]
            if chunk in seen:
                output.append(seen[chunk])
            else:
                value = self._normalize_prose(chunk)
                if len(chunk) <= 1024 and len(seen) < 512:
                    seen[chunk] = value
                output.append(value)
            output.append(text[region.start : region.end])
            cursor = region.end
        output.append(self._normalize_prose(text[cursor:]))
        return "".join(output)

    def _normalize_prose(self, text: str) -> str:
        value = html.unescape(text)
        if value.isascii():
            return value
        # Keep intentional width distinctions.  ftfy's width folding would
        # otherwise turn CJK punctuation such as U+FF0C into ASCII.
        value = ftfy.fix_text(value, normalization="NFC", fix_character_width=False)
        value = unicodedata.normalize("NFC", value)
        value = "".join(self._fold_safe_width(character) for character in value)
        return self._spaces.sub(" ", value)

    @staticmethod
    def _fold_safe_width(character: str) -> str:
        """Fold compatibility width only where meaning is deterministic.

        Full-width Latin letters/digits are presentation variants, and ASCII
        parentheses/colon are part of the application's long-standing plain
        text contract.  Other CJK punctuation remains untouched.
        """
        if not "\uff01" <= character <= "\uff5e":
            return character
        folded = unicodedata.normalize("NFKC", character)
        if unicodedata.category(folded).startswith(("L", "N")):
            return folded
        if character in {"\uff08", "\uff09", "\uff1a"}:
            return folded
        return character


class PreNormalizer:
    def normalize(self, text: str) -> str:
        return SafeUnicodeNormalizer().normalize(text)
