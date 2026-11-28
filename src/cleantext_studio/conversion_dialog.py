"""Desktop Document Conversion workbench."""

from __future__ import annotations

import tempfile
from collections.abc import Callable
from pathlib import Path

from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QSplitter,
    QVBoxLayout,
)

from cleantext_studio.converters import (
    ConversionFormat,
    ConversionMode,
    ConversionResult,
    DocumentConverter,
)
from cleantext_studio.document.ast import DocumentTree
from cleantext_studio.exporters import export_docx_tree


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

        root = QVBoxLayout(self)
        controls = QHBoxLayout()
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
        for widget in (self.open_button, QLabel(self._translate("conversion.target")), self.target, QLabel(self._translate("conversion.preset")), self.mode, self.convert_button, self.save_button):
            controls.addWidget(widget)
        controls.addStretch()
        root.addLayout(controls)

        panes = QSplitter()
        self.source = QPlainTextEdit()
        self.source.setPlaceholderText(self._translate("conversion.placeholder"))
        self.result_view = QPlainTextEdit()
        self.result_view.setReadOnly(True)
        panes.addWidget(self.source)
        panes.addWidget(self.result_view)
        panes.setSizes([560, 560])
        root.addWidget(panes)
        self.notice = QLabel(self._translate("conversion.local"))
        self.notice.setWordWrap(True)
        root.addWidget(self.notice)

    def open_file(self) -> None:
        name, _ = QFileDialog.getOpenFileName(self, self._translate("conversion.open"), "", "Documents (*.md *.markdown *.txt *.docx *.doc)")
        if not name:
            return
        path = Path(name)
        self.source_path = path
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
        converted = self.converter.convert_text(
            self.source.toPlainText(), self.source_format, target, mode
        )
        self.conversion_result = converted
        if target == ConversionFormat.DOCX:
            self.result_view.setPlainText("DOCX is ready to save. The preview uses the shared document tree.")
        else:
            self.result_view.setPlainText(converted.content or "")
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
        target = self.target.currentData()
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
