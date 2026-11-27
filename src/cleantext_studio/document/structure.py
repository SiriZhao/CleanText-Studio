"""Conservative, explainable structure feature scoring."""

from __future__ import annotations

import re
from dataclasses import dataclass

from .scripts import is_sentence_complete

_DIGIT = r"0-9\u0660-\u0669\u06f0-\u06f9\u0966-\u096f"
_NUMBERING = re.compile(rf"^\s*(?P<number>[{_DIGIT}]+(?:\.[{_DIGIT}]+){{0,4}}|[IVXLCDM]+)[.)、．]?\s+", re.IGNORECASE)
_PAREN_NUMBERING = re.compile(rf"^\s*[（(][{_DIGIT}一二三四五六七八九十]+[）)]\s*")
_IDEOGRAPHIC_NUMBERING = re.compile(r"^\s*[一二三四五六七八九十百千]+[、．.]\s*")
_CHAPTER_FORM = re.compile(
    r"^\s*(?:第[一二三四五六七八九十百千万\d]+[章节篇部]|Chapter\s+[\dIVXLCDM]+|"
    r"Section\s+\d+|Глава\s+\d+|الفصل\s+[\d\u0660-\u0669]+|अध्याय\s+[\d\u0966-\u096f]+)",
    re.IGNORECASE,
)


@dataclass(frozen=True, slots=True)
class HeadingAssessment:
    is_heading: bool
    level: int
    confidence: float
    reasons: tuple[str, ...]


class HeadingDetector:
    """Score structural evidence; uncertain short prose remains a paragraph."""

    def assess(
        self,
        text: str,
        *,
        markdown_level: int | None = None,
        previous_blank: bool = False,
        next_is_content: bool = False,
        source_style: str = "",
    ) -> HeadingAssessment:
        stripped = text.strip()
        if not stripped:
            return HeadingAssessment(False, 1, 0.0, ())
        score = 0.0
        level = 1
        reasons: list[str] = []
        if markdown_level is not None:
            score += 1.0
            level = min(6, max(1, markdown_level))
            reasons.append("markdown_heading")
        style_match = re.search(r"heading\s*([1-6])", source_style, re.IGNORECASE)
        if style_match:
            score += 1.0
            level = int(style_match.group(1))
            reasons.append("source_heading_style")
        number = _NUMBERING.match(stripped)
        if number:
            level = min(6, number.group("number").count(".") + 1)
            score += 0.62
            reasons.append("hierarchical_numbering")
        if _PAREN_NUMBERING.match(stripped):
            score += 0.48
            level = max(level, 2)
            reasons.append("parenthesized_numbering")
        if _IDEOGRAPHIC_NUMBERING.match(stripped):
            score += 0.62
            reasons.append("ideographic_numbering")
        if _CHAPTER_FORM.match(stripped):
            score += 0.78
            reasons.append("chapter_form")
        if previous_blank and next_is_content:
            score += 0.18
            reasons.append("isolated_before_content")
        if len(stripped) <= 72:
            score += 0.08
        if is_sentence_complete(stripped):
            score -= 0.35
            reasons.append("sentence_terminal")
        if len(stripped) > 120:
            score -= 0.3
            reasons.append("long_line")
        confidence = min(1.0, max(0.0, score))
        return HeadingAssessment(confidence >= 0.58, level, confidence, tuple(reasons))
