"""Desktop Document Conversion workbench."""

from __future__ import annotations

import tempfile
from collections.abc import Callable
from pathlib import Path

from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QSplitter,
    QStackedWidget,
    QTextBrowser,
    QWidget,
)

from cleantext_studio.converters import (
    ConversionFormat,
    ConversionMode,
    ConversionResult,
    DocumentConverter,
)
from cleantext_studio.document.ast import DocumentTree
from cleantext_studio.document.renderers import PreviewRenderer
from cleantext_studio.exporters import export_docx_tree
from cleantext_studio.ui.workspace import DocumentCard, box, label, row


class ConversionDialog(QDialog):
    """A focused conversion surface that does not alter Text Cleaning state."""

    def __init__(self, parent: object | None = None, translate: Callable[[str], str] | None = None) -> None:
        super().__init__(parent)  # type: ignore[arg-type]
        self._translate = translate or (lambda key: key)
        self.setWindowTitle(self._translate("conversion.title"))
        self.resize(1180, 760)
        self.converter = DocumentConverter()
        self.source_format = ConversionFormat.TEXT
        self.source_path: Path | None = None
        self.conversion_result: ConversionResult | None = None

        root = box(self, (12, 12, 12, 0), 9)
        heading = label("pageTitle")
        heading.setText(self._translate("workspace.conversion"))
        root.addWidget(heading)
        toolbar = QFrame()
        toolbar.setObjectName("workspaceToolbar")
        toolbar_layout = box(toolbar, (8, 8, 8, 8), 6)
        controls = QHBoxLayout()
        controls.setSpacing(8)
        self.open_button = QPushButton(self._translate("conversion.open"))
        self.open_button.clicked.connect(self.open_file)
        self.target = QComboBox()
        self.target.addItem(self._translate("conversion.markdown"), ConversionFormat.MARKDOWN)
        self.target.addItem(self._translate("conversion.txt"), ConversionFormat.TEXT)
        self.target.addItem(self._translate("conversion.docx"), ConversionFormat.DOCX)
        self.mode = QComboBox()
        self.mode.addItem(self._translate("conversion.faithful"), ConversionMode.FAITHFUL)
        self.mode.addItem(self._translate("conversion.agent"), ConversionMode.AGENT_READY)
        self.mode.addItem(self._translate("conversion.smart"), ConversionMode.SMART)
        self.convert_button = QPushButton(self._translate("conversion.convert"))
        self.convert_button.setObjectName("primary")
        self.convert_button.clicked.connect(self.convert)
        self.save_button = QPushButton(self._translate("conversion.save"))
        self.save_button.clicked.connect(self.save_result)
        target_label = QLabel(self._translate("conversion.target"))
        target_label.setBuddy(self.target)
        preset_label = QLabel(self._translate("conversion.preset"))
        preset_label.setBuddy(self.mode)
        for widget in (self.open_button, target_label, self.target, preset_label, self.mode):
            controls.addWidget(widget)
        toolbar_layout.addLayout(controls)
        actions = QWidget()
        action_row = row(actions, (0, 0, 0, 0), 8)
        action_row.addStretch()
        action_row.addWidget(self.save_button)
        action_row.addWidget(self.convert_button)
        toolbar_layout.addWidget(actions)
        root.addWidget(toolbar)

        panes = QSplitter()
        panes.setObjectName("mainSplitter")
        panes.setHandleWidth(9)
        panes.setChildrenCollapsible(False)
        source_card, result_card = DocumentCard(), DocumentCard()
        source_card.eyebrow.setText(self._translate("workspace.source"))
        self.source_title = source_card.heading
        self.source_title.setText(self._translate("file.untitled"))
        result_card.eyebrow.setText(self._translate("workspace.result"))
        result_card.heading.setText(self._translate("workspace.document_preview"))
        self.source = QPlainTextEdit()
        self.source.setObjectName("documentEditor")
        self.source.setPlaceholderText(self._translate("conversion.placeholder"))
        self.result_view = QPlainTextEdit()
        self.result_view.setObjectName("documentEditor")
        self.result_view.setReadOnly(True)
        self.preview = QTextBrowser()
        self.preview.setObjectName("documentEditor")
        self.preview.setOpenLinks(False)
        self.preview.setOpenExternalLinks(False)
        self.result_stack = QStackedWidget()
        self.result_stack.addWidget(self.result_view)
        self.result_stack.addWidget(self.preview)
        source_card.content.addWidget(self.source, 1)
        result_card.content.addWidget(self.result_stack, 1)
        panes.addWidget(source_card)
        panes.addWidget(result_card)
        panes.setSizes([560, 560])
        root.addWidget(panes, 1)
        self.notice = QLabel(self._translate("conversion.local"))
        self.notice.setObjectName("statusMeta")
        self.notice.setWordWrap(True)
        root.addWidget(self.notice)
        self.source.textChanged.connect(self._invalidate_result)
        self.target.currentIndexChanged.connect(self._invalidate_result)
        self.mode.currentIndexChanged.connect(self._invalidate_result)

    def _invalidate_result(self, *_: object) -> None:
        self.conversion_result = None
        self.preview.clear()
        self.result_view.clear()
        self.result_stack.setCurrentWidget(self.result_view)

    def open_file(self) -> None:
        name, _ = QFileDialog.getOpenFileName(self, self._translate("conversion.open"), "", "Documents (*.md *.markdown *.txt *.docx *.doc)")
        if not name:
            return
        path = Path(name)
        self.source_path = path
        self.source_title.setText(path.name)
        self.conversion_result = None
        suffix = path.suffix.casefold()
        if suffix in {".md", ".markdown"}:
            self.source_format = ConversionFormat.MARKDOWN
            self.source.setPlainText(path.read_text(encoding="utf-8-sig"))
        elif suffix == ".txt":
            self.source_format = ConversionFormat.TEXT
            self.source.setPlainText(path.read_text(encoding="utf-8-sig"))
        elif suffix == ".docx":
            try:
                temp_root = Path.cwd() / ".tmp"
                temp_root.mkdir(parents=True, exist_ok=True)
                with tempfile.TemporaryDirectory(prefix="cleantext-docx-", dir=str(temp_root)) as temp:
                    target = Path(temp) / f"{path.stem}.md"
                    imported = self.converter.convert_file(path, target)
                self.source_format = ConversionFormat.MARKDOWN
                self.source.setPlainText(imported.content or "")
                self.notice.setText(self._translate("conversion.docx_loaded").format(name=path.name))
            except Exception as error:
                self.source.clear()
                self.notice.setText(str(error))
        else:
            try:
                temp_root = Path.cwd() / ".tmp"
                temp_root.mkdir(parents=True, exist_ok=True)
                with tempfile.TemporaryDirectory(prefix="cleantext-doc-", dir=str(temp_root)) as temp:
                    target = Path(temp) / f"{path.stem}.md"
                    result = self.converter.convert_file(path, target)
                    self.source_format = ConversionFormat.MARKDOWN
                    self.source.setPlainText(result.content or target.read_text(encoding="utf-8"))
                    self.notice.setText(self._translate("conversion.doc_loaded"))
            except Exception as error:
                self.source.clear()
                self.notice.setText(str(error))

    def convert(self) -> None:
        target = self.target.currentData()
        mode = self.mode.currentData()
        try:
            converted = self.converter.convert_text(
                self.source.toPlainText(), self.source_format, target, mode
            )
        except ValueError as error:
            self.conversion_result = None
            self.notice.setText(str(error))
            return
        self.conversion_result = converted
        if target == ConversionFormat.DOCX and converted.tree is not None:
            self.preview.setHtml(PreviewRenderer().render(converted.tree))
            self.result_stack.setCurrentWidget(self.preview)
        else:
            self.result_view.setPlainText(converted.content or "")
            self.result_stack.setCurrentWidget(self.result_view)
        warning = (
            " Warnings: " + "; ".join(converted.warnings)
            if converted.warnings
            else ""
        )
        self.notice.setText(self._translate("conversion.converted") + warning)

    def save_result(self) -> None:
        result = self.conversion_result
        if result is None:
            self.convert()
            result = self.conversion_result
        if result is None:
            return
        target = result.target_format
        suffix = ".md" if target == ConversionFormat.MARKDOWN else ".txt" if target == ConversionFormat.TEXT else ".docx"
        name, _ = QFileDialog.getSaveFileName(self, self._translate("conversion.save"), f"converted{suffix}", f"{suffix[1:].upper()} (*{suffix})")
        if not name:
            return
        path = Path(name)
        if target == ConversionFormat.DOCX:
            tree = result.tree
            if isinstance(tree, DocumentTree):
                export_docx_tree(tree, path)
            else:
                raise ValueError("DOCX conversion tree is unavailable")
        else:
            path.write_text(result.content or "", encoding="utf-8", newline="\n")
        self.notice.setText(f"Saved {path}")
