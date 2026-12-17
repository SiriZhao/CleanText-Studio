"""Markdown code boundaries shared by prose masking and document IR construction."""

import re

CODE_SPAN = re.compile(r"(?<![`\\])(`+)(?!`)[^\n]*?(?<!`)\1(?!`)")
INLINE_LITERAL = re.compile(CODE_SPAN.pattern + r"|https?://[^\s<>)]+")
