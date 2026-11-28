"""Unified, deterministic document conversion APIs.

Conversion deliberately lives beside the established cleaning pipeline.  The
``clean`` operation removes presentation residue, while this package preserves
document semantics and reports any lossy fallback explicitly.
"""

from .engine import (
    ConversionError,
    ConversionFormat,
    ConversionMode,
    ConversionResult,
    DocumentConverter,
    LegacyDocUnavailableError,
    detect_format,
)

__all__ = [
    "ConversionError",
    "ConversionFormat",
    "ConversionMode",
    "ConversionResult",
    "DocumentConverter",
    "LegacyDocUnavailableError",
    "detect_format",
]
