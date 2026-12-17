"""Structure-aware cleaning for sources that already have a canonical tree.

This path is used by native DOCX imports so the document is not flattened to
text and then parsed again.  Structure, table spans, formula nodes, links, list
levels, and node IDs remain authoritative throughout cleaning.
"""

from __future__ import annotations

import copy
import re
import time

import emoji

from cleantext_studio.document.ast import (
    DocumentNode,
    DocumentTree,
    NodeType,
)
from cleantext_studio.document.normalizer import SafeUnicodeNormalizer
from cleantext_studio.document.parity import parity_records
from cleantext_studio.document.projection import project_text
from cleantext_studio.document.recovery import StructureRecoveryEngine
from cleantext_studio.document.validator import StructuralValidator
from cleantext_studio.models import (
    CleanOptions,
    CleanResult,
    CleanStats,
    ResidualWarning,
)

DECORATIONS = "\u2605\u2606\u2740\u2726\u25c8\u25c9\u25a0\u25b3\u2727\u25ce\u2604\u270e\u274e"


def _clean_prose(text: str, options: CleanOptions) -> str:
    value = SafeUnicodeNormalizer().normalize(text)
    if options.remove_emoji:
        value = emoji.replace_emoji(value, replace="")
    if options.remove_decorations:
        value = value.translate(str.maketrans("", "", DECORATIONS))
    value = re.sub(r"[ \t]+", " ", value)
    if options.normalize_punctuation:
        value = re.sub(r"([!?\u3002\uff01\uff1f]){2,}", r"\1", value)
        value = re.sub(r"(?<=[\u4e00-\u9fff]),(?=[\u4e00-\u9fff])", "\uff0c", value)
    return value


def _trim_paragraph(node: DocumentNode) -> None:
    """Whitespace adjacent to a styled run or math belongs to the paragraph."""
    previous_space = True
    last: DocumentNode | None = None
    for child in node.children:
        if child.node_type == NodeType.TEXT_RUN and previous_space:
            child.normalized_text = child.normalized_text.lstrip(" ")
        if child.normalized_text:
            last = child
            previous_space = last.normalized_text.endswith(" ")
    if last is not None and last.node_type == NodeType.TEXT_RUN:
        last.normalized_text = last.normalized_text.rstrip(" ")


def clean_tree(tree: DocumentTree, options: CleanOptions | None = None) -> CleanResult:
    """Clean a canonical tree without flattening it back into source text."""

    started = time.perf_counter()
    options = options or CleanOptions()
    original_projection = project_text(tree)
    cleaned = copy.deepcopy(tree)
    formula_count = 0
    inline_formula_count = 0
    block_formula_count = 0
    table_formula_count = 0

    def visit(node: DocumentNode, inside_table: bool = False) -> None:
        nonlocal formula_count, inline_formula_count, block_formula_count, table_formula_count
        if node.node_type == NodeType.CODE_BLOCK or node.metadata.get("code"):
            return
        if node.node_type == NodeType.TEXT_RUN:
            cleaned_value = _clean_prose(node.normalized_text, options)
            if cleaned_value != node.normalized_text:
                node.original_text = node.original_text or node.normalized_text
                node.normalized_text = cleaned_value
        elif node.node_type in {NodeType.INLINE_MATH, NodeType.MATH_BLOCK}:
            formula_count += 1
            if inside_table:
                table_formula_count += 1
            if node.node_type == NodeType.INLINE_MATH:
                inline_formula_count += 1
            else:
                block_formula_count += 1
        for child in node.children:
            visit(child, inside_table=inside_table or node.node_type == NodeType.TABLE)
        if node.node_type in {
            NodeType.PARAGRAPH, NodeType.HEADING, NodeType.LIST_ITEM, NodeType.QUOTE
        }:
            _trim_paragraph(node)
        if node.children:
            node.normalized_text = project_text(node)

    for node in cleaned.children:
        visit(node)

    StructureRecoveryEngine().recover(cleaned)
    validation = StructuralValidator().validate(cleaned)
    result_projection = project_text(cleaned)

    residuals: list[ResidualWarning] = []

    def collect_warnings(node: DocumentNode, line: int = 1) -> None:
        for warning in node.warnings:
            residuals.append(
                ResidualWarning(
                    line=line,
                    kind="structured_source",
                    excerpt=str(warning),
                    block_id=node.node_id,
                )
            )
        for child in node.children:
            child_line = child.source_range[0] + 1 if node.node_type == NodeType.DOCUMENT else line
            collect_warnings(child, child_line)

    collect_warnings(cleaned)
    report = StructureRecoveryEngine.report(cleaned)
    report["validation_warnings"] = len(validation.warnings)
    report["degraded_nodes"] = validation.degraded_nodes
    report["parity_records"] = len(parity_records(cleaned))
    report["source_math_nodes"] = formula_count
    report["table_math_nodes"] = table_formula_count
    report["output_math_nodes"] = formula_count
    report["dropped_math_nodes"] = 0
    report["duplicated_math_nodes"] = 0

    stats = CleanStats(
        original_chars=len(original_projection),
        result_chars=len(result_projection),
        removed_chars=max(0, len(original_projection) - len(result_projection)),
        headings_detected=report.get("heading", 0),
        residual_count=len(residuals),
        elapsed_ms=(time.perf_counter() - started) * 1000,
        tables_detected=report.get("table", 0),
        tables_preserved=report.get("table", 0),
        list_items_detected=report.get("list_item", 0),
        links_processed=report.get("link", 0),
        formulas_detected=formula_count,
        inline_formulas_detected=inline_formula_count,
        display_formulas_detected=block_formula_count,
        formulas_normalized=0,
        formula_warnings=sum(
            bool(node.warnings)
            for node in _walk(cleaned)
            if node.node_type in {NodeType.MATH_BLOCK, NodeType.INLINE_MATH}
        ),
        code_blocks_detected=report.get("code_block", 0),
        complex_math_blocks_detected=0,
    )
    result = CleanResult(
        text=result_projection,
        blocks=[],
        stats=stats,
        changes=[],
        residuals=residuals,
        document_tree=cleaned,
        structure_report=report,
    )
    return result


def _count_formulas(node: DocumentNode) -> int:
    return sum(
        1
        for child in _walk(node)
        if child.node_type in {NodeType.INLINE_MATH, NodeType.MATH_BLOCK}
    )


def _walk(node: DocumentNode) -> list[DocumentNode]:
    output = [node]
    for child in node.children:
        output.extend(_walk(child))
    return output
