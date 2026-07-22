from __future__ import annotations

import hashlib
import re
from collections.abc import Callable
from dataclasses import dataclass

from cleantext_studio.models import MathBlockData, MathDisplayMode, MathFormat, MathOutputMode

from .delimiters import strip_formula_delimiters
from .detector import MathDetector
from .normalizer import MathNormalizer
from .parser import FormulaParseError, FormulaParser
from .validator import FormulaValidator


@dataclass(slots=True)
class ProtectedMath:
    token: str
    data: MathBlockData


class MathProtector:
    """Replace math with inert tokens before Markdown and whitespace cleaners run."""

    def __init__(
        self, normalize: bool = True, output_mode: MathOutputMode = MathOutputMode.PRESERVE
    ) -> None:
        self.detector = MathDetector()
        self.normalizer = MathNormalizer()
        self.validator = FormulaValidator()
        self.normalize = normalize
        self.output_mode = output_mode

    def protect_inline(self, text: str, offset: int = 0) -> tuple[str, list[ProtectedMath]]:
        regions = self.detector.detect_inline(text, offset=offset)
        protected: list[ProtectedMath] = []
        output: list[str] = []
        cursor = 0
        occupied = {item.token for item in protected}
        for index, region in enumerate(regions):
            digest = hashlib.sha256(
                f"{offset + region.start}:{region.source}".encode()
            ).hexdigest()[:16].upper()
            token = f"CTSMATH{offset + region.start}X{digest}TOKEN"
            suffix = index
            while token in text or token in occupied:
                suffix += 1
                token = f"CTSMATH{offset + region.start}X{digest}X{suffix}TOKEN"
            occupied.add(token)
            normalized = (
                self.normalizer.normalize(region.content) if self.normalize else region.content
            )
            delimited = strip_formula_delimiters(region.source)
            validation = self.validator.validate(region.source)
            try:
                ast = FormulaParser().parse(delimited.expression_source) if validation.valid else None
            except FormulaParseError:
                ast = None
            data = MathBlockData(
                region.source,
                normalized,
                region.math_format,
                region.display_mode,
                region.equation_number,
                offset + region.start,
                offset + region.end,
                region.confidence,
                warnings=list(validation.errors),
                metadata={
                    "ast": ast,
                    "validation": validation,
                    "math_node_id": region.node_id,
                    "parse_status": "native_ast" if ast is not None else "safe_fallback",
                },
                raw_source=region.source,
                expression_source=delimited.expression_source,
                delimiter_type=delimited.delimiter_type,
                normalized_latex=normalized,
            )
            output.extend((text[cursor : region.start], token))
            cursor = region.end
            protected.append(ProtectedMath(token, data))
        output.append(text[cursor:])
        return "".join(output), protected

    @staticmethod
    def restore_inline(text: str, protected: list[ProtectedMath]) -> str:
        return MathProtector._restore_tokens(
            text, protected, lambda item: item.data.source_text
        )

    def rendered_inline(self, data: MathBlockData) -> str:
        if self.output_mode == MathOutputMode.LATEX:
            return f"${self.normalizer.to_latex(data.normalized_text)}$"
        if self.output_mode == MathOutputMode.UNICODE:
            return self.normalizer.to_unicode(data.normalized_text)
        return data.source_text

    def restore(self, text: str, protected: list[ProtectedMath]) -> str:
        return self._restore_tokens(text, protected, lambda item: self.rendered_inline(item.data))

    @staticmethod
    def _restore_tokens(
        text: str,
        protected: list[ProtectedMath],
        value: Callable[[ProtectedMath], str],
    ) -> str:
        if not protected:
            return text
        mapping = {item.token: item for item in protected}
        if len(mapping) != len(protected):
            raise ValueError("duplicate protected formula token")
        missing = [token for token in mapping if text.count(token) != 1]
        if missing:
            raise ValueError("protected formula token was altered during cleaning")
        pattern = re.compile("|".join(re.escape(token) for token in mapping))
        return pattern.sub(lambda match: value(mapping[match.group(0)]), text)

    def display_data(
        self, source: str, content: str, start: int, end: int, equation_number: str | None = None
    ) -> MathBlockData:
        tag = re.search(r"\\tag\{([^{}]+)\}", content)
        if tag and equation_number is None:
            equation_number = f"({tag.group(1)})"
        expression = re.sub(r"\\tag\{[^{}]+\}", "", content).strip()
        normalized = self.normalizer.normalize(expression) if self.normalize else expression
        delimited = strip_formula_delimiters(source)
        # Validation must target the equation expression, not the display
        # delimiters or the separately represented equation number.
        validation = self.validator.validate(expression)
        try:
            ast = FormulaParser().parse(expression) if validation.valid else None
        except FormulaParseError:
            ast = None
        return MathBlockData(
            source,
            normalized,
            MathFormat.LATEX,
            MathDisplayMode.BLOCK,
            equation_number,
            start,
            end,
            1.0,
            warnings=list(validation.errors),
            metadata={
                "ast": ast,
                "validation": validation,
                "parse_status": "native_ast" if ast is not None else "safe_fallback",
            },
            raw_source=source,
            expression_source=expression,
            delimiter_type=delimited.delimiter_type,
            normalized_latex=normalized,
        )


class FormulaShield(MathProtector):
    """Explicit v1.5.3 name for the existing pre-cleaning math shield.

    Keeping ``MathProtector`` as the implementation preserves integrations while
    documenting that display and inline formulae are tokenized before ordinary
    presentation cleanup runs.
    """

    pass
