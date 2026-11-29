from __future__ import annotations

import html
from collections.abc import Iterable, Sequence
from contextlib import suppress
from pathlib import Path
from typing import cast

from PySide6.QtCore import QSettings, Qt, QThread, Signal
from PySide6.QtGui import QAction, QCloseEvent, QIcon, QKeySequence, QResizeEvent
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSplitter,
    QStackedWidget,
    QStyle,
    QTableWidget,
    QToolBar,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from cleantext_studio.about_dialog import AboutDialog
from cleantext_studio.ai_dialogs import AIDiffDialog, ProviderDialog, SendConfirmationDialog
from cleantext_studio.cleaners import clean_text
from cleantext_studio.conversion_dialog import ConversionDialog
from cleantext_studio.document.ast import DocumentNode, DocumentTree, NodeType
from cleantext_studio.document.engine import SmartDocumentEngine
from cleantext_studio.document.renderers import PreviewRenderer
from cleantext_studio.document.source import SourceDocument
from cleantext_studio.exporters import export_docx_blocks, export_docx_tree, export_txt
from cleantext_studio.font_manager import FontManager
from cleantext_studio.help_dialog import HelpDialog
from cleantext_studio.i18n import I18nService
from cleantext_studio.importers import import_source
from cleantext_studio.llm.base import LLMProvider
from cleantext_studio.llm.config_store import ProviderConfigStore
from cleantext_studio.llm.credentials import CredentialStore
from cleantext_studio.llm.models import OptimizationMode
from cleantext_studio.llm.registry import create_provider
from cleantext_studio.llm.retry import with_retry
from cleantext_studio.llm.schemas import OptimizationResponse
from cleantext_studio.llm.sensitive import redact_sensitive
from cleantext_studio.math import FormulaParser, PreviewFormulaRenderer
from cleantext_studio.math.ast import FormulaNode
from cleantext_studio.models import (
    CleanOptions,
    CleanResult,
    DocumentSession,
    IndependentURLMode,
    LinkMode,
    ListMode,
    MathBlockData,
    MathExportMode,
    MathOutputMode,
    MergeLevel,
    ParagraphBreakMode,
    TextBlock,
)
from cleantext_studio.platform import open_path, resource_path, shortcut_sequence
from cleantext_studio.system_theme import SystemThemeWatcher
from cleantext_studio.theme import Theme, stylesheet
from cleantext_studio.ui.card_panel import CardPanel


def _iter_nodes(node: DocumentNode) -> Iterable[DocumentNode]:
    yield node
    for child in node.children:
        yield from _iter_nodes(child)

SAMPLE = """## 一、项目背景

---

✅ 人工智能正在快速发展，
并逐渐应用于教育、
医疗和农业等领域。

- 提高效率
- 降低成本
- 改善体验"""


class CleanWorker(QThread):
    completed = Signal(object)
    failed = Signal(str)

    def __init__(
        self, source: str | SourceDocument | DocumentTree, options: CleanOptions
    ) -> None:
        super().__init__()
        self.source = source
        self.options = options

    def run(self) -> None:
        try:
            if not self.isInterruptionRequested():
                self.completed.emit(SmartDocumentEngine().process(self.source, self.options))
        except Exception as exc:
            self.failed.emit(str(exc))


class AIWorker(QThread):
    completed = Signal(object)
    failed = Signal(str)

    def __init__(self, provider: LLMProvider, text: str, mode: OptimizationMode) -> None:
        super().__init__()
        self.provider = provider
        self.text = text
        self.mode = mode

    def run(self) -> None:
        try:
            if not self.isInterruptionRequested():
                self.completed.emit(
                    with_retry(
                        lambda: self.provider.optimize_document(self.text, self.mode),
                        self.isInterruptionRequested,
                    )
                )
        except Exception as exc:
            self.failed.emit(str(exc))


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.session = DocumentSession()
        self.provider_store = ProviderConfigStore()
        self.credential_store = CredentialStore()
        self.worker: CleanWorker | None = None
        self.ai_worker: AIWorker | None = None
        self.settings_store = QSettings("CleanText Studio", "CleanText Studio")
        self.i18n = I18nService(self.settings_store)
        self.i18n.language_changed.connect(self._language_changed)
        self.theme_preference = Theme(str(self.settings_store.value("theme", Theme.SYSTEM.value)))
        self.theme_watcher = SystemThemeWatcher()
        self.theme_watcher.changed.connect(self._system_theme_changed)
        self.theme_watcher.start()
        self.setWindowTitle(self.tr("app.title"))
        self.resize(1440, 900)
        self.setMinimumSize(760, 480)
        icon = resource_path("assets", "icon.png")
        if icon.exists():
            self.setWindowIcon(QIcon(str(icon)))
        self._global_toolbar()
        self._build_ui()
        self._shortcuts()
        QApplication.instance().setLayoutDirection(self.i18n.direction())  # type: ignore[union-attr]
        QApplication.instance().setFont(FontManager(locale=self.i18n.active).application_font())  # type: ignore[union-attr]
        self.apply_theme(self.theme_preference)
        saved = self.settings_store.value("workspace_splitter_sizes")
        self.splitter.setSizes(
            [int(x) for x in saved] if isinstance(saved, list) else [520, 520, 290]
        )
        self.statusBar().showMessage(self.tr("status.ready"))

    def tr(self, key: str, /, **values: object) -> str:  # type: ignore[override]
        return self.i18n.tr(key, **values)

    def _global_toolbar(self) -> None:
        bar = QToolBar("global")
        bar.setMovable(False)
        self.addToolBar(bar)
        self.brand_label = QLabel("  " + self.tr("brand.title") + "  ")
        self.brand_label.setStyleSheet("font-size:16px;font-weight:600")
        self.file_label = QLabel(self.tr("file.untitled"))
        self.file_label.setObjectName("muted")
        self.dirty_label = QLabel("")
        logo = QLabel()
        logo.setPixmap(self.windowIcon().pixmap(28, 28))
        bar.addWidget(logo)
        bar.addWidget(self.brand_label)
        bar.addSeparator()
        bar.addWidget(self.file_label)
        bar.addWidget(self.dirty_label)
        spacer = QWidget()
        spacer.setSizePolicy(
            spacer.sizePolicy().Policy.Expanding, spacer.sizePolicy().Policy.Preferred
        )
        bar.addWidget(spacer)
        self.theme_button = QToolButton()
        self.theme_button.setText(self.tr("toolbar.theme"))
        self.theme_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        menu = QMenu(self.theme_button)
        self.theme_actions = {}
        for theme, key in (
            (Theme.SYSTEM, "theme.system"),
            (Theme.LIGHT, "theme.light"),
            (Theme.DARK, "theme.dark"),
        ):
            action = menu.addAction(self.tr(key))
            action.setData(key)
            action.setCheckable(True)
            action.triggered.connect(
                lambda checked=False, selected=theme: self.set_theme_preference(selected)
            )
            self.theme_actions[theme] = action
        self.theme_button.setMenu(menu)
        bar.addWidget(self.theme_button)
        self.collapse_action = bar.addAction(self.tr("toolbar.collapse_settings"), self.toggle_settings_panel)
        self.settings_action = QAction(self.tr("toolbar.settings"), self)
        self.settings_action.triggered.connect(self.show_settings)
        self.help_action = bar.addAction(self.tr("toolbar.help"), self.show_help)
        self.about_action = QAction(self.tr("toolbar.about"), self)
        self.about_action.triggered.connect(self.about)
        self.conversion_action = QAction(self.tr("conversion.title"), self)
        self.conversion_action.triggered.connect(self.show_conversion)

    def _panel(self, title: str) -> tuple[QFrame, QVBoxLayout, QLabel]:
        panel = CardPanel()
        layout = panel.content_layout
        heading = QLabel(title)
        heading.setObjectName("panelTitle")
        heading.setStyleSheet("font-size:16px;font-weight:600")
        layout.addWidget(heading)
        return panel, layout, heading

    def _buttons(
        self,
        layout: QVBoxLayout,
        items: list[tuple[str, object, str]],
        *,
        columns: int | None = None,
    ) -> list[QPushButton]:
        rows: list[QHBoxLayout] = []
        row = QHBoxLayout()
        rows.append(row)
        buttons = []
        for index, (text, callback, tip) in enumerate(items):
            if columns and index and index % columns == 0:
                row = QHBoxLayout()
                rows.append(row)
            button = QPushButton(text)
            button.clicked.connect(callback)
            button.setToolTip(tip)
            row.addWidget(button)
            buttons.append(button)
        for button_row in rows:
            layout.addLayout(button_row)
        return buttons

    def _build_ui(self) -> None:
        left, lv, self.source_heading = self._panel(self.tr("panel.source"))
        self.source_buttons = self._buttons(
            lv,
            [
                (self.tr("action.new"), self.new, self.tr("tip.new")),
                (self.tr("action.open"), self.open, self.tr("tip.open")),
                (self.tr("action.paste"), self.paste_source, self.tr("tip.paste")),
                (self.tr("action.sample"), self.load_sample, self.tr("tip.sample")),
                (self.tr("action.clear"), self.clear_source, self.tr("tip.clear")),
            ],
        )
        self.source_buttons[-1].setObjectName("danger")
        self.input = QPlainTextEdit()
        self.input.setPlaceholderText(self.tr("placeholder.source"))
        lv.addWidget(self.input)
        self.source_meta = QLabel(self.tr("status.source_meta", count=0, paragraphs=0, encoding="UTF-8"))
        self.source_meta.setObjectName("muted")
        lv.addWidget(self.source_meta)
        middle, mv, self.settings_heading = self._panel(self.tr("panel.settings"))
        self.settings_panel = middle
        self.preset = QComboBox()
        for key, value in (("preset.light", "light"), ("preset.standard", "standard"), ("preset.deep", "deep"), ("preset.markdown", "markdown"), ("preset.linebreak", "linebreak"), ("preset.custom", "custom")):
            self.preset.addItem(self.tr(key), value)
        self.preset.setCurrentIndex(1)
        self.preset_label = QLabel(self.tr("preset.label"))
        mv.addWidget(self.preset_label)
        mv.addWidget(self.preset)
        rules = QWidget()
        rules.setObjectName("settingsContent")
        rv = QVBoxLayout(rules)
        self.remove_markdown = QCheckBox(self.tr("option.remove_markdown"))
        self.remove_markdown.setChecked(True)
        self.remove_emoji = QCheckBox(self.tr("option.remove_emoji"))
        self.remove_emoji.setChecked(True)
        self.clean_instructional = QCheckBox(self.tr("option.instructional"))
        self.clean_instructional.setChecked(False)
        self.link_mode = QComboBox()
        for key, value in (("link.text", LinkMode.TEXT_ONLY), ("link.url", LinkMode.TEXT_AND_URL), ("link.markdown", LinkMode.KEEP_MARKDOWN)):
            self.link_mode.addItem(self.tr(key), value)
        self.url_mode = QComboBox()
        for key, value in (("url.keep", IndependentURLMode.PRESERVE), ("url.merge", IndependentURLMode.MERGE_PREVIOUS), ("url.delete", IndependentURLMode.DELETE_TUTORIAL)):
            self.url_mode.addItem(self.tr(key), value)
        self.paragraph_mode = QComboBox()
        for key, value in (("paragraph.compact", ParagraphBreakMode.COMPACT), ("paragraph.smart", ParagraphBreakMode.SMART_SECTIONS), ("paragraph.preserve", ParagraphBreakMode.PRESERVE_ALL)):
            self.paragraph_mode.addItem(self.tr(key), value)
        self.paragraph_mode.setCurrentIndex(1)
        self.list_mode = QComboBox()
        for key, value in (("list.keep", ListMode.KEEP), ("list.remove", ListMode.REMOVE_MARKERS), ("list.natural", ListMode.NATURAL_PARAGRAPH)):
            self.list_mode.addItem(self.tr(key), value)
        self.detect_math = QCheckBox(self.tr("option.detect_math"))
        self.detect_math.setChecked(True)
        self.detect_math.setToolTip(self.tr("tip.detect_math"))
        self.protect_math = QCheckBox(self.tr("option.protect_math"))
        self.protect_math.setChecked(True)
        self.protect_math.setToolTip(self.tr("tip.protect_math"))
        self.normalize_math = QCheckBox(self.tr("option.normalize_math"))
        self.normalize_math.setChecked(True)
        self.normalize_math.setToolTip(self.tr("tip.normalize_math"))
        self.repair_math = QCheckBox(self.tr("option.repair_math"))
        self.repair_math.setChecked(True)
        self.repair_math.setToolTip(self.tr("tip.repair_math"))
        self.preserve_equation_numbers = QCheckBox(self.tr("option.equation_numbers"))
        self.preserve_equation_numbers.setChecked(True)
        self.word_math_omml = QCheckBox(self.tr("option.word_omml"))
        self.word_math_omml.setChecked(True)
        self.word_math_omml.setToolTip(self.tr("tip.word_omml"))
        self.math_output_mode = QComboBox()
        for key, value in (("math.preserve", MathOutputMode.PRESERVE), ("math.latex", MathOutputMode.LATEX), ("math.unicode", MathOutputMode.UNICODE)):
            self.math_output_mode.addItem(self.tr(key), value)
        self.math_output_mode.setToolTip(self.tr("tip.math_output"))
        self.group_basic = QLabel(self.tr("group.basic"))
        self.group_links = QLabel(self.tr("group.links"))
        self.group_url = QLabel(self.tr("group.url"))
        self.group_paragraph = QLabel(self.tr("group.paragraph"))
        self.group_list = QLabel(self.tr("group.list"))
        self.group_math = QLabel(self.tr("group.math"))
        self.group_math_output = QLabel(self.tr("group.math_output"))
        settings_widgets = (
            self.group_basic,
            self.remove_markdown,
            self.remove_emoji,
            self.clean_instructional,
            self.group_links,
            self.link_mode,
            self.group_url,
            self.url_mode,
            self.group_paragraph,
            self.paragraph_mode,
            self.group_list,
            self.list_mode,
            self.group_math,
            self.detect_math,
            self.protect_math,
            self.normalize_math,
            self.repair_math,
            self.preserve_equation_numbers,
            self.word_math_omml,
            self.group_math_output,
            self.math_output_mode,
        )
        rules.setMinimumWidth(0)
        for widget in settings_widgets:
            widget.setMinimumWidth(0)
            if isinstance(widget, QCheckBox):
                widget.setSizePolicy(
                    QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred
                )
            elif isinstance(widget, QComboBox):
                widget.setSizePolicy(
                    QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred
                )
            rv.addWidget(widget)
        rv.addStretch()
        scroll = QScrollArea()
        scroll.setObjectName("settingsScrollView")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.settings_scroll = scroll
        scroll.setWidget(rules)
        mv.addWidget(scroll)
        self.rule_count = QLabel(self.tr("status.rules", count=8))
        self.rule_count.setObjectName("ruleCount")
        self.rule_count.setAlignment(Qt.AlignmentFlag.AlignCenter)
        mv.addWidget(self.rule_count)
        self.clean_button = QPushButton(self.tr("action.clean"))
        self.clean_button.setObjectName("primary")
        self.clean_button.setEnabled(False)
        self.clean_button.clicked.connect(self.start_clean)
        mv.addWidget(self.clean_button)
        right, ov, self.result_heading = self._panel(self.tr("panel.result"))
        mode_row = QHBoxLayout()
        mode_container = QWidget()
        mode_container.setObjectName("displayModeToolbar")
        mode_container.setLayout(mode_row)
        self.result_mode_label = QLabel(self.tr("result.mode"))
        mode_row.addWidget(self.result_mode_label)
        self.result_mode = QComboBox()
        self.result_mode.addItem(self.tr("result.text"), "text")
        self.result_mode.addItem(self.tr("result.preview"), "preview")
        self.result_mode.addItem(self.tr("result.structure"), "structure")
        mode_row.addWidget(self.result_mode)
        mode_row.addStretch()
        ov.addWidget(mode_container)
        result_buttons = self._buttons(
            ov,
            [
                (self.tr("action.export_word"), self.save_word, self.tr("tip.export_word")),
                (self.tr("action.copy"), self.copy_result, self.tr("tip.copy")),
                (self.tr("action.export_txt"), self.save_txt, "Ctrl+Shift+T"),
                (self.tr("action.undo"), self.undo_result, "Ctrl+Z"),
                (self.tr("action.restore"), self.restore_result, self.tr("action.restore")),
                (self.tr("action.clear"), self.clear_result, self.tr("tip.clear")),
            ],
            columns=3,
        )
        (
            self.word_button,
            self.copy_button,
            self.txt_button,
            self.undo_button,
            self.restore_button,
            self.clear_result_button,
        ) = result_buttons
        self.word_tip = QLabel(self.tr("result.word_tip"))
        self.word_tip.setWordWrap(True)
        self.word_tip.setObjectName("muted")
        ov.addWidget(self.word_tip)
        self.ai_button = QPushButton(self.tr("action.ai"))
        self.ai_button.setToolTip(self.tr("tip.ai"))
        self.ai_button.clicked.connect(self.start_ai_optimization)
        ov.addWidget(self.ai_button)
        self.output = QPlainTextEdit()
        self.output.setPlaceholderText(self.tr("placeholder.result"))
        self.preview_container = QWidget()
        self.preview_container.setObjectName("previewContent")
        self.preview_layout = QVBoxLayout(self.preview_container)
        self.preview_layout.addStretch()
        self.preview = QScrollArea()
        self.preview.setWidgetResizable(True)
        self.preview.setWidget(self.preview_container)
        self.structure_output = QPlainTextEdit()
        self.structure_output.setReadOnly(True)
        self.result_stack = QStackedWidget()
        self.result_stack.addWidget(self.output)
        self.result_stack.addWidget(self.preview)
        self.result_stack.addWidget(self.structure_output)
        ov.addWidget(self.result_stack)
        self.result_notice = QLabel(self.tr("status.not_cleaned"))
        self.result_notice.setObjectName("muted")
        self.result_notice.setWordWrap(True)
        ov.addWidget(self.result_notice)
        self.residual_button = QPushButton(self.tr("action.view_residuals"))
        self.residual_button.clicked.connect(self.show_residuals)
        self.residual_button.hide()
        ov.addWidget(self.residual_button)
        self.open_folder_button = QPushButton(self.tr("action.open_folder"))
        self.open_folder_button.hide()
        ov.addWidget(self.open_folder_button)
        self.result_meta = QLabel(self.tr("status.result_meta", count=0))
        self.result_meta.setWordWrap(True)
        self.result_meta.setObjectName("muted")
        ov.addWidget(self.result_meta)
        self.splitter = QSplitter()
        self.splitter.setObjectName("mainSplitter")
        self.splitter.addWidget(left)
        self.splitter.addWidget(right)
        self.splitter.addWidget(middle)
        self.splitter.setChildrenCollapsible(False)
        self.splitter.setStretchFactor(0, 4)
        self.splitter.setStretchFactor(1, 4)
        self.splitter.setStretchFactor(2, 2)
        left.setMinimumWidth(225)
        middle.setMinimumWidth(220)
        right.setMinimumWidth(225)
        shell = QWidget()
        shell_layout = QHBoxLayout(shell)
        shell_layout.setContentsMargins(8, 6, 8, 6)
        shell_layout.setSpacing(8)
        self.workspace_shell = shell
        self.workspace_layout = shell_layout
        sidebar = self.workspace_sidebar = QFrame(shell)
        sidebar.setObjectName("workspaceSidebar")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(6, 6, 6, 6)
        self.sidebar_toggle = QToolButton()
        self.sidebar_toggle.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_TitleBarMenuButton))
        self.sidebar_toggle.setCheckable(True)
        self.sidebar_toggle.setAccessibleName(self.tr("toolbar.collapse_settings"))
        sidebar_layout.addWidget(self.sidebar_toggle)
        self.sidebar_buttons = []
        self.cleanup_action = QAction(self.tr("panel.source"), self)
        self.cleanup_action.triggered.connect(self._focus_source)
        self.cleanup_action.setCheckable(True)
        self.cleanup_action.setChecked(True)
        self.navigation_ai_action = QAction(self.tr("action.ai"), self)
        self.navigation_ai_action.triggered.connect(self.start_ai_optimization)
        icons = QStyle.StandardPixmap
        for action, icon in (
            (self.cleanup_action, icons.SP_FileIcon),
            (self.conversion_action, icons.SP_DialogOpenButton),
            (self.navigation_ai_action, icons.SP_ComputerIcon),
            (self.settings_action, icons.SP_FileDialogDetailedView),
            (self.about_action, icons.SP_MessageBoxInformation),
        ):
            action.setIcon(self.style().standardIcon(icon))
            button = QToolButton()
            button.setObjectName("workspaceNavigation")
            button.setDefaultAction(action)
            button.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
            button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
            if action is self.about_action:
                sidebar_layout.addStretch()
            sidebar_layout.addWidget(button)
            self.sidebar_buttons.append(button)
        self.desktop_sidebar_expanded = str(
            self.settings_store.value("workspace_sidebar", "true")
        ).lower() == "true"
        self.sidebar_compact = False
        self.sidebar_toggle.setChecked(self.desktop_sidebar_expanded)
        self.sidebar_toggle.toggled.connect(self._set_sidebar_expanded)
        self._render_sidebar()
        shell_layout.addWidget(sidebar)
        shell_layout.addWidget(self.splitter, 1)
        self.setCentralWidget(shell)
        self.input.textChanged.connect(self._source_changed)
        self.output.textChanged.connect(self._result_changed)
        self.result_mode.currentIndexChanged.connect(self.result_stack.setCurrentIndex)
        self.preset.currentIndexChanged.connect(lambda _index: self._preset_changed())
        for control in (
            self.remove_markdown,
            self.remove_emoji,
            self.clean_instructional,
            self.detect_math,
            self.protect_math,
            self.normalize_math,
            self.repair_math,
            self.preserve_equation_numbers,
            self.word_math_omml,
        ):
            control.toggled.connect(self._customized)
        self.paragraph_mode.currentIndexChanged.connect(self._customized)
        self.list_mode.currentIndexChanged.connect(self._customized)
        self.link_mode.currentIndexChanged.connect(self._customized)
        self.url_mode.currentIndexChanged.connect(self._customized)
        self.math_output_mode.currentIndexChanged.connect(self._customized)
        self._set_result_actions(False)

    def _focus_source(self) -> None:
        self.cleanup_action.setChecked(True)
        self.input.setFocus()

    def _set_sidebar_expanded(self, expanded: bool) -> None:
        if not self.sidebar_compact:
            self.desktop_sidebar_expanded = expanded
            self.settings_store.setValue("workspace_sidebar", expanded)
        self._render_sidebar()

    def _render_sidebar(self) -> None:
        expanded = self.sidebar_toggle.isChecked()
        style = (
            Qt.ToolButtonStyle.ToolButtonTextBesideIcon if expanded
            else Qt.ToolButtonStyle.ToolButtonIconOnly
        )
        for button in self.sidebar_buttons:
            button.setToolButtonStyle(style)
        self.workspace_sidebar.setFixedWidth(185 if expanded else 50)
        self._place_sidebar()

    def _place_sidebar(self) -> None:
        sidebar = self.workspace_sidebar
        layout = self.workspace_layout
        if self.sidebar_compact:
            layout.removeWidget(sidebar)
            rtl = self.layoutDirection() == Qt.LayoutDirection.RightToLeft
            layout.setContentsMargins(8 if rtl else 58, 6, 58 if rtl else 8, 6)
            x = self.workspace_shell.width() - sidebar.width() - 8 if rtl else 8
            sidebar.setGeometry(x, 6, sidebar.width(), self.workspace_shell.height() - 12)
            sidebar.raise_()
        elif layout.indexOf(sidebar) < 0:
            layout.setContentsMargins(8, 6, 8, 6)
            layout.insertWidget(0, sidebar)

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        if not hasattr(self, "workspace_sidebar"):
            return
        compact = event.size().width() < 1220
        if compact != self.sidebar_compact:
            self.sidebar_compact = compact
            self.sidebar_toggle.setChecked(False if compact else self.desktop_sidebar_expanded)
        self._place_sidebar()

    def _shortcuts(self) -> None:
        for sequence, callback in [
            ("Ctrl+N", self.new),
            ("Ctrl+O", self.open),
            ("Ctrl+Return", self.start_clean),
            ("Ctrl+Shift+C", self.copy_result),
            ("Ctrl+Shift+T", self.save_txt),
            ("Ctrl+Shift+W", self.save_word),
            ("Ctrl+,", self.show_settings),
            ("F1", self.show_help),
        ]:
            action = QAction(self)
            action.setShortcut(QKeySequence(shortcut_sequence(sequence)))
            action.triggered.connect(callback)
            self.addAction(action)

    def _options(self) -> CleanOptions:
        return CleanOptions(
            remove_markdown=self.remove_markdown.isChecked(),
            remove_emoji=self.remove_emoji.isChecked(),
            merge_level=MergeLevel.STANDARD,
            paragraph_break_mode=cast(ParagraphBreakMode, self.paragraph_mode.currentData()),
            list_mode=cast(ListMode, self.list_mode.currentData()),
            clean_instructional_labels=self.clean_instructional.isChecked(),
            link_mode=cast(LinkMode, self.link_mode.currentData()),
            independent_url_mode=cast(IndependentURLMode, self.url_mode.currentData()),
            detect_math=self.detect_math.isChecked(),
            protect_math=self.protect_math.isChecked(),
            normalize_math_spacing=self.normalize_math.isChecked(),
            repair_math_delimiters=self.repair_math.isChecked(),
            preserve_equation_numbers=self.preserve_equation_numbers.isChecked(),
            math_export_mode=(
                MathExportMode.WORD_OMML
                if self.word_math_omml.isChecked()
                else MathExportMode.LATEX_TEXT
            ),
            math_output_mode=cast(MathOutputMode, self.math_output_mode.currentData()),
        )

    def _source_changed(self) -> None:
        text = self.input.toPlainText()
        if self.session.source_tree is not None:
            self.session.source_tree_valid = text == self.session.source_text
        self.session.source_text = text
        self.session.source_modified = True
        self.clean_button.setEnabled(
            bool(text.strip()) and not (self.worker and self.worker.isRunning())
        )
        self.source_meta.setText(
            self.tr(
                "status.source_meta",
                count=len(text),
                paragraphs=len([line for line in text.splitlines() if line.strip()]),
                encoding=self.session.encoding,
            )
        )
        if self.session.local_result_text:
            self.session.result_outdated = True
            self.result_notice.setText(self.tr("status.outdated"))

    def _result_changed(self) -> None:
        text = self.output.toPlainText()
        self.session.edited_result_text = text
        if self.session.local_result_text and text != self.session.local_result_text:
            self.session.result_modified = True
            self.result_notice.setText(self.tr("status.modified"))
        self.result_meta.setText(self.tr("status.result_meta", count=len(text)))
        self._set_result_actions(bool(text))

    def _set_result_actions(self, enabled: bool) -> None:
        for button in (self.word_button, self.copy_button, self.txt_button):
            button.setEnabled(enabled)

    def _customized(self, *_: object) -> None:
        if self.preset.currentData() != "custom":
            self.preset.blockSignals(True)
            self.preset.setCurrentIndex(self.preset.findData("custom"))
            self.preset.blockSignals(False)

    def _preset_changed(self) -> None:
        name = cast(str, self.preset.currentData())
        if name == "custom":
            return
        self.remove_markdown.setChecked(name != "linebreak")
        self.remove_emoji.setChecked(name not in {"markdown", "linebreak"})
        self.clean_instructional.setChecked(name == "deep")
        self.paragraph_mode.setCurrentIndex(
            2 if name == "light" else 0 if name == "deep" else 1
        )

    def start_clean(self) -> None:
        if not self.input.toPlainText().strip():
            return
        if self.worker and self.worker.isRunning():
            self.worker.requestInterruption()
            self.clean_button.setText(self.tr("action.cancelling"))
            return
        self.session.processing_state = "processing"
        self.clean_button.setText(self.tr("action.cancel_clean"))
        self.clean_button.setEnabled(True)
        self.session.cleaning_options = self._options()
        source: str | SourceDocument | DocumentTree
        if self.session.source_tree_valid and isinstance(self.session.source_tree, DocumentTree):
            source = self.session.source_tree
        else:
            source = self.input.toPlainText()
        self.worker = CleanWorker(source, self.session.cleaning_options)
        self.worker.completed.connect(self._cleaned)
        self.worker.failed.connect(self._failed)
        self.worker.start()

    def _cleaned(self, result: CleanResult) -> None:
        self.session.local_result_text = result.text
        self.session.edited_result_text = result.text
        self.session.result_blocks = result.blocks
        self.session.document_tree = result.document_tree
        self.session.structure_report = result.structure_report
        self.session.cleaning_stats = result.stats
        self.session.residual_warnings = result.residuals
        self.session.result_modified = False
        self.session.result_outdated = False
        self.session.processing_state = "idle"
        self.output.blockSignals(True)
        self.output.setPlainText(result.text)
        self.output.blockSignals(False)
        tree = result.document_tree if isinstance(result.document_tree, DocumentTree) else None
        self._render_preview(tree)
        self.structure_output.setPlainText(self._structure_report_text(result.structure_report))
        if tree is not None and any(node.node_type == NodeType.TABLE for node in tree.children):
            self.result_mode.setCurrentIndex(1)
        self.clean_button.setText(self.tr("action.clean"))
        self.clean_button.setEnabled(True)
        self._set_result_actions(bool(result.text))
        warning = self.tr("status.residual_count", count=len(result.residuals)) if result.residuals else ""
        self.residual_button.setVisible(bool(result.residuals))
        self.result_notice.setText(
            self.tr("status.cleaned", count=result.stats.removed_chars,
                    merged=result.stats.merged_linebreaks) + warning
        )
        self.result_meta.setText(
            self.tr("statistics.summary", markdown=result.stats.removed_markdown,
                    ai=result.stats.removed_ai_patterns, blank=result.stats.removed_blank_lines,
                    emoji=result.stats.removed_emoji, headings=result.stats.headings_detected,
                    columns=result.stats.empty_table_columns_removed,
                    elapsed=result.stats.elapsed_ms)
        )

    def show_residuals(self) -> None:
        if not self.session.residual_warnings:
            return
        details = "\n".join(
            self.tr(
                "dialog.residual_line",
                line=item.line_number,
                kind=item.warning_type,
                snippet=item.snippet,
            )
            for item in self.session.residual_warnings[:50]
        )
        QMessageBox.warning(self, self.tr("dialog.residual_title"), details)

    def _render_preview(self, tree: DocumentTree | None) -> None:
        while self.preview_layout.count() > 1:
            item = self.preview_layout.takeAt(0)
            if item is not None:
                widget = item.widget()
                if widget is not None:
                    widget.deleteLater()
        if tree is None:
            return
        renderer = PreviewRenderer()
        for node in tree.children:
            if node.node_type == NodeType.TABLE:
                self._preview_table(node)
                continue
            label = QLabel(renderer.render(DocumentTree([node])))
            label.setWordWrap(True)
            label.setTextFormat(Qt.TextFormat.RichText)
            if node.node_type == NodeType.MATH_BLOCK:
                label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                label.setObjectName("mathPreview")
                label.setToolTip(self.tr("tip.word_omml"))
            self.preview_layout.insertWidget(self.preview_layout.count() - 1, label)

    def _preview_table(self, node: DocumentNode) -> None:
        rows = node.children
        if not rows:
            return
        columns = max((len(row.children) for row in rows), default=0)
        if columns == 0:
            return
        table = QTableWidget(len(rows), columns)
        table.setWordWrap(True)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        table.verticalHeader().hide()
        header_labels: list[str] = [""] * columns
        first_row = rows[0].children
        for column, cell_node in enumerate(first_row):
            if not bool(getattr(cell_node, "is_merge_anchor", True)):
                continue
            header_labels[column] = cell_node.normalized_text
            for offset in range(1, int(getattr(cell_node, "col_span", 1))):
                if column + offset < columns:
                    header_labels[column + offset] = ""
        table.setHorizontalHeaderLabels(header_labels)
        renderer = PreviewRenderer()
        for row_index, row in enumerate(rows):
            for column, cell_node in enumerate(row.children):
                if not bool(getattr(cell_node, "is_merge_anchor", True)):
                    continue
                html = renderer.render(DocumentTree([cell_node]))
                cell = QLabel(html)
                cell.setTextFormat(Qt.TextFormat.RichText)
                cell.setWordWrap(True)
                cell.setMargin(6)
                table.setCellWidget(row_index, column, cell)
                row_span = max(1, int(getattr(cell_node, "row_span", 1)))
                col_span = max(1, int(getattr(cell_node, "col_span", 1)))
                if row_span > 1 or col_span > 1:
                    table.setSpan(row_index, column, row_span, col_span)
        table.resizeRowsToContents()
        table.setMinimumHeight(
            min(420, 70 + sum(table.rowHeight(i) for i in range(table.rowCount())))
        )
        self.preview_layout.insertWidget(self.preview_layout.count() - 1, table)

    @staticmethod
    def _runs_rich_text(runs: Sequence[object], fallback: str) -> str:
        """Render the formula AST already produced by the cleaning pipeline.

        Preview must not re-detect LaTeX independently of the DOCX exporter.
        Text runs are escaped and formula runs use their attached AST; an
        invalid expression is retained as visible text with its validator
        warning elsewhere in the structure report.
        """
        if not runs:
            return html.escape(fallback)
        rendered: list[str] = []
        formula_renderer = PreviewFormulaRenderer()
        for run in runs:
            math = getattr(run, "math", None)
            if math is None:
                rendered.append(html.escape(str(getattr(run, "text", ""))))
                continue
            ast = math.metadata.get("ast")
            rendered.append(
                formula_renderer.render(cast(FormulaNode, ast))
                if ast is not None
                else html.escape(math.normalized_text)
            )
        return "".join(rendered)

    def _structure_report_text(self, report: dict[str, int]) -> str:
        table_formulae = 0
        tree = self.session.document_tree
        if isinstance(tree, DocumentTree):
            def count_table_math(node: DocumentNode) -> int:
                return sum(
                    child.node_type in {NodeType.INLINE_MATH, NodeType.MATH_BLOCK}
                    for child in _iter_nodes(node)
                )

            table_formulae = sum(
                count_table_math(table)
                for table in tree.children
                if table.node_type == NodeType.TABLE
            )
        return self.tr(
            "statistics.structure_report",
            headings=report.get("heading", 0),
            paragraphs=report.get("paragraph", 0),
            lists=report.get("list", 0),
            tables=report.get("table", 0),
            inline_math=report.get("inline_math", 0),
            block_math=report.get("math_block", 0),
            table_math=table_formulae,
            links=report.get("link", 0),
            repairs=report.get("repairs", 0),
            degraded=report.get("degraded_nodes", 0),
        )

    @staticmethod
    def _math_block_html(data: MathBlockData) -> str:
        ast = data.metadata.get("ast")
        if ast is None:
            try:
                ast = FormulaParser().parse(data.expression_source or data.normalized_text)
            except ValueError:
                return html.escape(data.expression_source or data.normalized_text)
        rendered = PreviewFormulaRenderer().render(cast(FormulaNode, ast))
        number = f"&nbsp;&nbsp;&nbsp;{html.escape(data.equation_number)}" if data.equation_number else ""
        return rendered + number

    def _failed(self, message: str) -> None:
        self.session.processing_state = "idle"
        self.clean_button.setText(self.tr("action.clean"))
        QMessageBox.critical(self, self.tr("dialog.processing_failed"), message)

    def new(self) -> None:
        if (
            self.session.result_modified
            and QMessageBox.question(
                self,
                self.tr("dialog.confirm"),
                self.tr("dialog.clear_confirmation"),
            )
            != QMessageBox.StandardButton.Yes
        ):
            return
        self.input.clear()
        self.output.clear()
        self.session = DocumentSession()
        self.file_label.setText(self.tr("file.untitled"))

    def open(self) -> None:
        name, _ = QFileDialog.getOpenFileName(
            self,
            self.tr("dialog.open"),
            "",
            self.tr("dialog.open_filter"),
        )
        if name:
            try:
                source = import_source(Path(name))
                self.session.source_text = source.text
                self.session.source_tree = source.tree
                self.session.source_tree_valid = source.tree is not None
                self.session.source_format = source.source_format
                self.session.source_encoding = source.encoding
                self.session.source_revision += 1
                self.session.current_file = Path(name)
                self.session.encoding = source.encoding
                self.file_label.setText(Path(name).name)
                self.input.setPlainText(source.text)
            except Exception as exc:
                self._import_error(exc)

    def _import_error(self, exc: Exception) -> None:
        code = getattr(exc, "code", None)
        params = dict(getattr(exc, "params", {}) or {})
        if code == "file_too_large":
            message = self.tr("dialog.file_too_large", **params)
        elif code == "encoding_detection_failed":
            message = self.tr("dialog.encoding_failed")
        elif code == "unsupported_file_type":
            message = self.tr("dialog.unsupported_file_type", **params)
        else:
            message = str(exc)
        QMessageBox.critical(self, self.tr("dialog.import_failed"), message)

    def paste_source(self) -> None:
        self.input.setFocus()
        self.input.paste()

    def load_sample(self) -> None:
        self.input.setPlainText(SAMPLE)

    def clear_source(self) -> None:
        self.input.clear()

    def clear_result(self) -> None:
        self.output.clear()

    def copy_result(self) -> None:
        QApplication.clipboard().setText(self.output.toPlainText())

    def undo_result(self) -> None:
        self.output.undo()

    def restore_result(self) -> None:
        self.output.setPlainText(self.session.local_result_text)

    def save_txt(self) -> None:
        if not self.output.toPlainText():
            return
        name, _ = QFileDialog.getSaveFileName(
            self, self.tr("dialog.export_txt_title"), "CleanText_cleaned.txt", "TXT (*.txt)"
        )
        if name:
            export_txt(self.output.toPlainText(), Path(name))

    def save_word(self) -> None:
        if not self.output.toPlainText():
            return
        if self.session.result_modified:
            export_result = clean_text(self.output.toPlainText(), self.session.cleaning_options)
            export_blocks = export_result.blocks
            export_tree = export_result.document_tree
            residuals = export_result.residuals
        else:
            export_blocks = self.session.result_blocks
            export_tree = self.session.document_tree
            residuals = self.session.residual_warnings
        counts = (
            self._word_structure_counts(export_blocks, export_tree)
            if isinstance(export_tree, DocumentTree)
            else self._word_structure_counts(export_blocks)
        )
        if any(counts.values()) or residuals:
            box = QMessageBox(self)
            box.setWindowTitle(self.tr("dialog.export_word_title"))
            summary = [
                self.tr(
                    "dialog.export_summary_item",
                    count=count,
                    item=self.tr(item_key),
                )
                for item_key, count in counts.items()
                if count
            ]
            text = self.tr("dialog.export_summary_intro") + "\n" + "\n".join(summary)
            if residuals:
                text += "\n\n" + self.tr(
                    "dialog.export_summary_residuals",
                    count=len(residuals),
                )
            text += "\n\n" + self.tr("dialog.export_summary_recommendation")
            box.setText(text)
            continue_button = box.addButton(
                self.tr("dialog.export_word_continue"),
                QMessageBox.ButtonRole.AcceptRole,
            )
            box.addButton(self.tr("dialog.cancel"), QMessageBox.ButtonRole.RejectRole)
            box.exec()
            if box.clickedButton() != continue_button:
                return
        name, _ = QFileDialog.getSaveFileName(
            self,
            self.tr("dialog.export_word_title"),
            "CleanText_cleaned.docx",
            "Word (*.docx)",
        )
        if name:
            try:
                if isinstance(export_tree, DocumentTree):
                    export_docx_tree(
                        export_tree,
                        Path(name),
                        math_export_mode=self.session.cleaning_options.math_export_mode,
                    )
                else:
                    export_docx_blocks(
                        export_blocks,
                        Path(name),
                        math_export_mode=self.session.cleaning_options.math_export_mode,
                    )
                self.result_notice.setText(self.tr("status.export_success", path=name))
                self.open_folder_button.show()
                with suppress(RuntimeError):
                    self.open_folder_button.clicked.disconnect()
                    self.open_folder_button.clicked.connect(
                        lambda: open_path(Path(name).parent)
                    )
            except Exception as exc:
                QMessageBox.critical(self, self.tr("dialog.export_failed"), str(exc))

    @staticmethod
    def _word_structure_counts(
        blocks: list[TextBlock], tree: DocumentTree | None = None
    ) -> dict[str, int]:
        if tree is not None:
            counts = {
                "structure.headings": 0,
                "structure.lists": 0,
                "structure.tables": 0,
                "structure.quotes": 0,
                "structure.code_blocks": 0,
            }
            for node in _iter_nodes(tree):
                if node.node_type == NodeType.HEADING:
                    counts["structure.headings"] += 1
                elif node.node_type == NodeType.LIST_ITEM:
                    counts["structure.lists"] += 1
                elif node.node_type == NodeType.TABLE:
                    counts["structure.tables"] += 1
                elif node.node_type == NodeType.QUOTE:
                    counts["structure.quotes"] += 1
                elif node.node_type == NodeType.CODE_BLOCK:
                    counts["structure.code_blocks"] += 1
            return counts
        return {
            "structure.headings": sum(b.type.value.startswith("heading") for b in blocks),
            "structure.lists": sum("list_item" in b.type.value for b in blocks),
            "structure.tables": sum(b.table is not None for b in blocks),
            "structure.quotes": sum(b.type.value == "quote" for b in blocks),
            "structure.code_blocks": sum(b.type.value == "code" for b in blocks),
        }

    def set_theme_preference(self, theme: Theme) -> None:
        self.theme_preference = theme
        self.settings_store.setValue("theme", theme.value)
        self.apply_theme(theme)

    def _system_theme_changed(self, theme: Theme) -> None:
        if self.theme_preference == Theme.SYSTEM:
            self.apply_theme(theme)

    def toggle_settings_panel(self) -> None:
        self.settings_panel.setVisible(not self.settings_panel.isVisible())

    def apply_theme(self, theme: Theme) -> None:
        effective = self.theme_watcher.current() if theme == Theme.SYSTEM else theme
        app = cast(QApplication | None, QApplication.instance())
        if app:
            app.setStyleSheet(stylesheet(effective))
        for value, action in self.theme_actions.items():
            action.setChecked(value == self.theme_preference)

    def show_settings(self) -> None:
        dialog = QDialog(self)
        dialog.setWindowTitle(self.tr("settings.title"))
        layout = QVBoxLayout(dialog)
        layout.addWidget(QLabel(self.tr("settings.language_region")))
        layout.addWidget(QLabel(self.tr("settings.interface_language")))
        selector = QComboBox(dialog)
        for language in self.i18n.languages():
            label = self.tr("settings.follow_system") if language.code == "system" else language.native_name
            selector.addItem(label, language.code)
        selector.setCurrentIndex(selector.findData(self.i18n.preference))
        layout.addWidget(selector)
        buttons = QHBoxLayout()
        buttons.addStretch()
        cancel = QPushButton(self.tr("dialog.cancel"))
        save = QPushButton(self.tr("dialog.save"))
        save.setObjectName("primary")
        cancel.clicked.connect(dialog.reject)
        save.clicked.connect(dialog.accept)
        buttons.addWidget(cancel)
        buttons.addWidget(save)
        layout.addLayout(buttons)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.i18n.set_language(cast(str, selector.currentData()))

    def _language_changed(self, _code: str) -> None:
        """Refresh the visible shell without touching session or cleaning options."""
        QApplication.instance().setLayoutDirection(self.i18n.direction())  # type: ignore[union-attr]
        QApplication.instance().setFont(FontManager(locale=self.i18n.active).application_font())  # type: ignore[union-attr]
        self.setWindowTitle(self.tr("app.title"))
        self.brand_label.setText("  " + self.tr("brand.title") + "  ")
        if self.session.current_file is None:
            self.file_label.setText(self.tr("file.untitled"))
        self.cleanup_action.setText(self.tr("panel.source"))
        self.navigation_ai_action.setText(self.tr("action.ai"))
        self._place_sidebar()
        self.source_heading.setText(self.tr("panel.source"))
        self.settings_heading.setText(self.tr("panel.settings"))
        self.result_heading.setText(self.tr("panel.result"))
        self.theme_button.setText(self.tr("toolbar.theme"))
        for _theme, action in self.theme_actions.items():
            action.setText(self.tr(cast(str, action.data())))
        self.collapse_action.setText(self.tr("toolbar.collapse_settings"))
        self.settings_action.setText(self.tr("toolbar.settings"))
        self.help_action.setText(self.tr("toolbar.help"))
        self.about_action.setText(self.tr("toolbar.about"))
        self.conversion_action.setText(self.tr("conversion.title"))
        for button, key in zip(self.source_buttons, ("action.new", "action.open", "action.paste", "action.sample", "action.clear"), strict=True):
            button.setText(self.tr(key))
        for button, key in zip((self.word_button, self.copy_button, self.txt_button, self.undo_button, self.restore_button, self.clear_result_button), ("action.export_word", "action.copy", "action.export_txt", "action.undo", "action.restore", "action.clear"), strict=True):
            button.setText(self.tr(key))
        self.ai_button.setText(self.tr("action.ai"))
        self.clean_button.setText(self.tr("action.clean"))
        self.input.setPlaceholderText(self.tr("placeholder.source"))
        self.output.setPlaceholderText(self.tr("placeholder.result"))
        self.preset_label.setText(self.tr("preset.label"))
        self.group_basic.setText(self.tr("group.basic"))
        self.group_links.setText(self.tr("group.links"))
        self.group_url.setText(self.tr("group.url"))
        self.group_paragraph.setText(self.tr("group.paragraph"))
        self.group_list.setText(self.tr("group.list"))
        self.group_math.setText(self.tr("group.math"))
        self.group_math_output.setText(self.tr("group.math_output"))
        self.result_mode_label.setText(self.tr("result.mode"))
        if self.session.structure_report:
            self.structure_output.setPlainText(
                self._structure_report_text(self.session.structure_report)
            )
        self.remove_markdown.setText(self.tr("option.remove_markdown"))
        self.remove_emoji.setText(self.tr("option.remove_emoji"))
        self.clean_instructional.setText(self.tr("option.instructional"))
        self.detect_math.setText(self.tr("option.detect_math"))
        self.protect_math.setText(self.tr("option.protect_math"))
        self.normalize_math.setText(self.tr("option.normalize_math"))
        self.repair_math.setText(self.tr("option.repair_math"))
        self.preserve_equation_numbers.setText(self.tr("option.equation_numbers"))
        self.word_math_omml.setText(self.tr("option.word_omml"))
        self.detect_math.setToolTip(self.tr("tip.detect_math"))
        self.protect_math.setToolTip(self.tr("tip.protect_math"))
        self.normalize_math.setToolTip(self.tr("tip.normalize_math"))
        self.repair_math.setToolTip(self.tr("tip.repair_math"))
        self.word_math_omml.setToolTip(self.tr("tip.word_omml"))
        self.math_output_mode.setToolTip(self.tr("tip.math_output"))
        self.word_tip.setText(self.tr("result.word_tip"))
        self.residual_button.setText(self.tr("action.view_residuals"))
        self.open_folder_button.setText(self.tr("action.open_folder"))
        self.source_meta.setText(
            self.tr(
                "status.source_meta",
                count=len(self.input.toPlainText()),
                paragraphs=len([line for line in self.input.toPlainText().splitlines() if line.strip()]),
                encoding=self.session.encoding,
            )
        )
        self.result_meta.setText(self.tr("status.result_meta", count=len(self.output.toPlainText())))
        self.rule_count.setText(self.tr("status.rules", count=8))
        self.statusBar().showMessage(self.tr("status.ready"))
        self._retranslate_combo(
            self.result_mode,
            (
                ("result.text", "text"),
                ("result.preview", "preview"),
                ("result.structure", "structure"),
            ),
        )
        self._retranslate_combo(self.preset, (("preset.light", "light"), ("preset.standard", "standard"), ("preset.deep", "deep"), ("preset.markdown", "markdown"), ("preset.linebreak", "linebreak"), ("preset.custom", "custom")))
        self._retranslate_combo(self.paragraph_mode, (("paragraph.compact", ParagraphBreakMode.COMPACT), ("paragraph.smart", ParagraphBreakMode.SMART_SECTIONS), ("paragraph.preserve", ParagraphBreakMode.PRESERVE_ALL)))
        self._retranslate_combo(self.list_mode, (("list.keep", ListMode.KEEP), ("list.remove", ListMode.REMOVE_MARKERS), ("list.natural", ListMode.NATURAL_PARAGRAPH)))
        self._retranslate_combo(self.link_mode, (("link.text", LinkMode.TEXT_ONLY), ("link.url", LinkMode.TEXT_AND_URL), ("link.markdown", LinkMode.KEEP_MARKDOWN)))
        self._retranslate_combo(self.url_mode, (("url.keep", IndependentURLMode.PRESERVE), ("url.merge", IndependentURLMode.MERGE_PREVIOUS), ("url.delete", IndependentURLMode.DELETE_TUTORIAL)))
        self._retranslate_combo(self.math_output_mode, (("math.preserve", MathOutputMode.PRESERVE), ("math.latex", MathOutputMode.LATEX), ("math.unicode", MathOutputMode.UNICODE)))

    def _retranslate_combo(self, combo: QComboBox, values: tuple[tuple[str, object], ...]) -> None:
        current = combo.currentData()
        combo.blockSignals(True)
        combo.clear()
        for key, value in values:
            combo.addItem(self.tr(key), value)
        combo.setCurrentIndex(combo.findData(current))
        combo.blockSignals(False)

    def configure_provider(self) -> None:
        dialog = ProviderDialog(self)

        def start_connection(fetch_models: bool = False) -> None:
            try:
                config = dialog.config()
                provider = create_provider(config, dialog.api_key.text())
                if fetch_models:
                    dialog.start_model_fetch(provider)
                else:
                    dialog.start_connection_test(provider)
            except Exception as exc:
                QMessageBox.warning(
                    dialog, self.tr("dialog.ai_config_incomplete"), str(exc)
                )

        dialog.test_button.clicked.connect(lambda: start_connection(False))
        dialog.fetch_models.clicked.connect(lambda: start_connection(True))
        if dialog.exec() != dialog.DialogCode.Accepted:
            return
        try:
            config = dialog.config()
            self.provider_store.save([config])
            stored = self.credential_store.save(
                config.name, dialog.api_key.text(), dialog.remember.currentIndex() == 0
            )
            message = (
                self.tr("dialog.ai_config_saved_key")
                if stored
                else self.tr("dialog.ai_config_saved_session")
            )
            QMessageBox.information(
                self, self.tr("dialog.ai_config_title"), message
            )
        except Exception as exc:
            QMessageBox.critical(
                self, self.tr("dialog.ai_config_invalid"), str(exc)
            )

    def start_ai_optimization(self) -> None:
        if self.ai_worker and self.ai_worker.isRunning():
            self.ai_worker.requestInterruption()
            self.ai_worker.provider.cancel()
            self.ai_button.setText(self.tr("action.cancelling"))
            return
        if not self.output.toPlainText():
            QMessageBox.information(
                self,
                self.tr("dialog.ai_optimization_title"),
                self.tr("dialog.ai_requires_clean"),
            )
            return
        providers = self.provider_store.load()
        if not providers:
            QMessageBox.information(
                self,
                self.tr("dialog.ai_optimization_title"),
                self.tr("dialog.ai_requires_config"),
            )
            return
        config = providers[0]
        key = self.credential_store.get(config.name)
        if not key:
            QMessageBox.warning(
                self,
                self.tr("dialog.ai_optimization_title"),
                self.tr("dialog.ai_missing_key"),
            )
            return
        provider = create_provider(config, key)
        redacted = redact_sensitive(self.output.toPlainText())
        dialog = SendConfirmationDialog(
            config, provider.estimate_request_size(redacted.text), redacted.counts, self
        )
        if dialog.exec() != dialog.DialogCode.Accepted:
            return
        self.ai_button.setText(self.tr("action.cancel_clean"))
        self.ai_worker = AIWorker(provider, redacted.text, dialog.selected_mode())
        self.ai_worker.completed.connect(self._ai_completed)
        self.ai_worker.failed.connect(self._ai_failed)
        self.ai_worker.start()

    def _ai_completed(self, response: OptimizationResponse) -> None:
        self.ai_button.setText(self.tr("action.ai"))
        suggested = "\n".join(block.text for block in response.blocks)
        metadata = response.metadata
        risky = metadata.facts_added or metadata.facts_removed or metadata.references_changed
        dialog = AIDiffDialog(self.output.toPlainText(), suggested, risky, self)
        if dialog.exec() == dialog.DialogCode.Accepted:
            self.output.setPlainText(suggested)

    def _ai_failed(self, message: str) -> None:
        self.ai_button.setText(self.tr("action.ai"))
        QMessageBox.critical(
            self,
            self.tr("dialog.ai_optimization_failed"),
            self.tr("dialog.ai_result_preserved", message=message),
        )

    def show_help(self) -> None:
        HelpDialog(self.i18n, self).exec()

    def show_conversion(self) -> None:
        ConversionDialog(self, self.tr).exec()

    def about(self) -> None:
        AboutDialog(self.i18n, self).exec()

    def closeEvent(self, event: QCloseEvent) -> None:
        self.settings_store.setValue("workspace_splitter_sizes", self.splitter.sizes())
        self.theme_watcher.stop()
        self.credential_store.clear_session()
        if (
            self.session.result_modified
            and QMessageBox.question(
                self,
                self.tr("dialog.exit_title"),
                self.tr("dialog.exit_confirmation"),
            )
            != QMessageBox.StandardButton.Yes
        ):
            event.ignore()
            return
        event.accept()


def create_app() -> tuple[QApplication, MainWindow]:
    app = cast(QApplication | None, QApplication.instance()) or QApplication([])
    app.setApplicationName("CleanText Studio")
    icon = resource_path("assets", "icon.png")
    if icon.exists():
        app.setWindowIcon(QIcon(str(icon)))
    return app, MainWindow()
