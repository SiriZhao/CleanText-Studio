from __future__ import annotations

import html
import weakref
from collections.abc import Callable, Iterable, Sequence
from contextlib import suppress
from datetime import datetime
from pathlib import Path
from typing import cast

from PySide6.QtCore import QEvent, QObject, QPoint, QSettings, QSize, Qt, QThread, QTimer, Signal
from PySide6.QtGui import (
    QAction,
    QCloseEvent,
    QDragEnterEvent,
    QDropEvent,
    QIcon,
    QKeyEvent,
    QKeySequence,
    QResizeEvent,
)
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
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
    QTableWidget,
    QTabWidget,
    QToolButton,
    QWidget,
)

from cleantext_studio import __version__
from cleantext_studio.about_dialog import AboutDialog
from cleantext_studio.ai_dialogs import AIDiffDialog, ProviderDialog, SendConfirmationDialog
from cleantext_studio.cleaners import clean_text
from cleantext_studio.conversion_dialog import ConversionPage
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
from cleantext_studio.support import SupportPopover
from cleantext_studio.system_theme import SystemThemeWatcher
from cleantext_studio.theme import DARK, LIGHT, Theme, stylesheet
from cleantext_studio.ui.workspace import (
    DocumentCard,
    RuleCheck,
    RuleGroup,
    RuleSelect,
    box,
    icon_button,
    label,
    line_icon,
    row,
)
from cleantext_studio.update_dialog import UpdateDialog
from cleantext_studio.update_service import UpdateResult, UpdateService, UpdateStatus


def _iter_nodes(node: DocumentNode) -> Iterable[DocumentNode]:
    yield node
    for child in node.children:
        yield from _iter_nodes(child)

SAMPLE = """# A clearer way to work

Good documents make ideas easier to understand. Preserve the structure, remove distractions, and keep the meaning intact.

## Project overview

This sample shows a reading hierarchy for headings, paragraphs, tables, and formulas.

| Stage | Focus | Status |
| --- | --- | --- |
| 01 | Review the source | Ready |
| 02 | Refine the structure | Next |

$$E = mc^2$$

- Check the headings and lists.
- Review the document before exporting.

> Clarity is a result of considered choices."""

THEMES = (("theme.system", Theme.SYSTEM), ("theme.light", Theme.LIGHT), ("theme.dark", Theme.DARK))
PRESETS = tuple((f"preset.{name}", name) for name in ("light", "standard", "deep", "markdown", "linebreak", "custom"))
RESULT_VIEWS = (("workspace.text", "text"), ("workspace.preview", "preview"), ("result.structure", "structure"))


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


class UpdateWorker(QThread):
    completed = Signal(object)

    def __init__(self, current_version: str, *, force: bool, include_prerelease: bool) -> None:
        super().__init__()
        self.current_version = current_version
        self.force = force
        self.include_prerelease = include_prerelease

    def run(self) -> None:
        settings = QSettings("CleanText Studio", "CleanText Studio")
        result = UpdateService(settings, self.current_version).check(
            force=self.force,
            include_prerelease=self.include_prerelease,
            cancelled=self.isInterruptionRequested,
        )
        self.completed.emit(result)


_LIVE_MAIN_WINDOWS: weakref.WeakSet[MainWindow] = weakref.WeakSet()


def live_main_windows() -> tuple[MainWindow, ...]:
    return tuple(_LIVE_MAIN_WINDOWS)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        _LIVE_MAIN_WINDOWS.add(self)
        self.session = DocumentSession()
        self.provider_store = ProviderConfigStore()
        self.credential_store = CredentialStore()
        self.worker: CleanWorker | None = None
        self.ai_worker: AIWorker | None = None
        self.settings_store = QSettings("CleanText Studio", "CleanText Studio")
        self.i18n = I18nService(self.settings_store)
        self.update_service = UpdateService(self.settings_store, __version__)
        self.update_worker: UpdateWorker | None = None
        self.update_dialog: UpdateDialog | None = None
        self.support_popover: SupportPopover | None = None
        self.update_result: UpdateResult | None = None
        self.i18n.language_changed.connect(self._language_changed)
        try:
            self.theme_preference = Theme(
                str(self.settings_store.value("theme", Theme.SYSTEM.value))
            )
        except ValueError:
            self.theme_preference = Theme.SYSTEM
        self.theme_watcher = SystemThemeWatcher()
        self.theme_watcher.changed.connect(self._system_theme_changed)
        self.theme_watcher.start()
        self.setWindowTitle(self.tr("app.title"))
        self.resize(1440, 900)
        self.setMinimumSize(560, 480)
        icon = resource_path("assets", "icon.png")
        if icon.exists():
            self.setWindowIcon(QIcon(str(icon)))
        self._build_ui()
        self._shortcuts()
        QApplication.instance().setLayoutDirection(self.i18n.direction())  # type: ignore[union-attr]
        QApplication.instance().setFont(FontManager(locale=self.i18n.active).application_font())  # type: ignore[union-attr]
        self.apply_theme(self.theme_preference)
        saved = self.settings_store.value("workspace_document_sizes_v2")
        rules_visible = str(self.settings_store.value("workspace_rules_visible", "false")).lower() in {
            "1", "true", "yes",
        }
        self._set_rules_visible(rules_visible)
        if rules_visible and isinstance(saved, list) and len(saved) == 3:
            self.splitter.setSizes([int(value) for value in saved])
        elif rules_visible:
            self.splitter.setSizes([470, 470, 240])
        else:
            self.splitter.setSizes([1, 1, 0])
        self.statusBar().showMessage(self.tr("status.ready"))
        QTimer.singleShot(1200, self._maybe_auto_check_updates)

    def tr(self, key: str, /, **values: object) -> str:  # type: ignore[override]
        return self.i18n.tr(key, **values)

    def _local_label(self, role: str, key: str) -> QLabel:
        widget = label(role)
        self._workspace_copy.append((widget.setText, key))
        return widget

    def _workspace_action(self, key: str, callback: Callable[[], None], *, tip: str | None = None, icon: str | None = None) -> QAction:
        action = QAction(self)
        action.triggered.connect(callback)
        self._workspace_copy.append((lambda text: action.setText(text.replace("&", "&&")), key))
        if tip:
            self._workspace_copy.append((action.setToolTip, tip))
        if icon:
            self._workspace_icons.append((action, icon))
        return action

    def _tool(self, key: str, *, icon: str | None = None, menu: QMenu | None = None, callback: Callable[[], None] | None = None, text: bool = False) -> QToolButton:
        button = icon_button()
        if text:
            button.setObjectName("workspaceTool")
            button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
            self._workspace_copy.append((button.setText, key))
        self._workspace_copy.extend(((button.setAccessibleName, key), (button.setToolTip, key)))
        if icon:
            self._workspace_icons.append((button, icon))
        if menu is not None:
            button.setMenu(menu)
            button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        if callback is not None:
            button.clicked.connect(callback)
        return button

    def _build_ui(self) -> None:
        self._workspace_copy: list[tuple[Callable[[str], None], str]] = []
        self._workspace_icons: list[tuple[QAction | QToolButton, str]] = []
        root = QWidget()
        shell_layout = box(root, (0, 0, 0, 0), 0)
        self.workspace_shell = QWidget()
        self.workspace_layout = row(self.workspace_shell, (0, 0, 0, 0), 0)
        self._build_sidebar()
        self.workspace_layout.addWidget(self.workspace_sidebar)
        self.workspace_pages = QStackedWidget()
        self.workspace_layout.addWidget(self.workspace_pages, 1)
        workspace = QWidget()
        self.cleanup_workspace = workspace
        self.workspace_pages.addWidget(workspace)
        self.workspace_body = box(workspace, (12, 0, 12, 0), 0)
        self.workspace_panel = workspace
        self.workspace_body.addWidget(self._workspace_heading())
        self.workspace_body.addWidget(self._processing_toolbar())
        self.workspace_body.addSpacing(9)
        self.workspace_body.addWidget(self._pane_selector())
        self.splitter = QSplitter()
        self.splitter.setObjectName("mainSplitter")
        self.splitter.setHandleWidth(9)
        self.source_card = self._source_card()
        self.result_card = self._result_card()
        self.settings_panel = self._rules_panel()
        for card in (self.source_card, self.result_card, self.settings_panel):
            self.splitter.addWidget(card)
        self.splitter.setChildrenCollapsible(False)
        for index in (0, 1):
            self.splitter.setStretchFactor(index, 1)
        self.workspace_body.addWidget(self.splitter, 1)
        self.rules_overlay_on = False
        self.statusBar().setSizeGripEnabled(False)
        self.statusBar().setFixedHeight(30)
        self.encoding_label = label("statusMeta")
        self.statusBar().addPermanentWidget(self.encoding_label, 0)
        self.statusBar().setContentsMargins(12, 0, 12, 0)
        shell_layout.addWidget(self.workspace_shell, 1)
        self.setCentralWidget(root)
        self.conversion_page = ConversionPage(self, self.tr)
        self.workspace_pages.addWidget(self.conversion_page)
        self.ai_page = self._ai_workspace()
        self.workspace_pages.addWidget(self.ai_page)
        self.settings_page = self._settings_workspace()
        self.workspace_pages.addWidget(self.settings_page)
        self._show_workspace(self.cleanup_workspace, self.cleanup_action)
        self.input.textChanged.connect(self._source_changed)
        self.output.textChanged.connect(self._result_changed)
        self.output.textChanged.connect(self._update_ai_workspace)
        self.preset.currentIndexChanged.connect(self._preset_changed)
        self._set_result_actions(False)
        self._language_changed(self.i18n.active)
        self._render_sidebar()

    def _build_sidebar(self) -> None:
        sidebar = self.workspace_sidebar = QFrame(self.workspace_shell)
        sidebar.setObjectName("workspaceSidebar")
        layout = box(sidebar, (8, 12, 8, 12), 3)
        header = QWidget()
        header_row = row(header, (0, 0, 0, 0), 0)
        self.side_label = self._local_label("eyebrow", "workspace.title")
        self.side_label.setIndent(10)
        header_row.addWidget(self.side_label, 1)
        self.sidebar_toggle = icon_button()
        self._workspace_icons.append((self.sidebar_toggle, "panel"))
        self.sidebar_toggle.setCheckable(True)
        header_row.addWidget(self.sidebar_toggle, alignment=Qt.AlignmentFlag.AlignHCenter)
        layout.addWidget(header)
        layout.addSpacing(5)
        self.sidebar_buttons = []
        self.cleanup_action = self._workspace_action(
            "workspace.cleanup", self._show_cleanup_workspace, icon="file"
        )
        self.cleanup_action.setCheckable(True)
        self.cleanup_action.setChecked(True)
        self.conversion_action = self._workspace_action("workspace.conversion", self.show_conversion, icon="convert")
        self.navigation_ai_action = self._workspace_action("workspace.refine", self.show_ai_workspace, icon="refine")
        self.settings_action = self._workspace_action("toolbar.settings", self._open_settings, icon="rules")
        self.about_action = self._workspace_action("workspace.about", self.about, icon="info")
        for action in (self.cleanup_action, self.conversion_action, self.navigation_ai_action, self.settings_action, self.about_action):
            if action is self.about_action:
                layout.addStretch()
                divider = QFrame()
                divider.setObjectName("workspaceDivider")
                divider.setFixedHeight(1)
                layout.addWidget(divider)
                layout.addSpacing(5)
            button = icon_button()
            button.setObjectName("workspaceNavigation")
            button.setDefaultAction(action)
            action.setCheckable(action is not self.about_action)
            button.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
            layout.addWidget(button)
            self.sidebar_buttons.append(button)
        self.desktop_sidebar_expanded = str(self.settings_store.value("workspace_sidebar", "true")).lower() == "true"
        self.sidebar_compact = False
        self.sidebar_toggle.setChecked(self.desktop_sidebar_expanded)
        self.sidebar_toggle.toggled.connect(self._set_sidebar_expanded)

    def _workspace_heading(self) -> QWidget:
        header = QWidget()
        header.setMinimumHeight(66)
        layout = row(header, (3, 6, 3, 6), 12)
        title = QWidget()
        title_column = box(title, (0, 0, 0, 0), 3)
        self.breadcrumb = self._local_label("eyebrow", "workspace.breadcrumb")
        title_column.addWidget(self.breadcrumb)
        title_column.addWidget(self._local_label("pageTitle", "workspace.cleanup"))
        layout.addWidget(title, 1)
        self.support_button = self._tool("sponsor.open", icon="coffee", callback=self.show_support)
        layout.addWidget(self.support_button)
        self.notifications_button = self._tool("update.open", icon="bell", callback=self.show_updates)
        self.notifications_button.setProperty("updateAvailable", False)
        layout.addWidget(self.notifications_button)
        self.rules_toggle = self._tool("workspace.rules", icon="rules", callback=self.toggle_settings_panel, text=True)
        self.rules_toggle.setCheckable(True)
        self.rules_toggle.setChecked(False)
        layout.addWidget(self.rules_toggle)
        return header

    def _processing_toolbar(self) -> QFrame:
        toolbar = QFrame()
        toolbar.setObjectName("workspaceToolbar")
        layout = row(toolbar, (8, 8, 8, 8), 9)
        sample = QPushButton()
        self._workspace_copy.append((sample.setText, "workspace.example"))
        sample.clicked.connect(self.load_sample)
        layout.addWidget(sample)
        self.preset_label = self._local_label("muted", "workspace.preset")
        layout.addWidget(self.preset_label)
        self.preset = QComboBox()
        self._workspace_copy.append((self.preset.setAccessibleName, "workspace.preset"))
        for key, value in PRESETS:
            self.preset.addItem(self.tr(key), value)
        self.preset.setCurrentIndex(1)
        self.preset.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.preset.setMinimumContentsLength(16)
        self.preset.setMaximumWidth(220)
        layout.addWidget(self.preset)
        layout.addStretch()
        self.clean_button = QPushButton()
        self.clean_button.setObjectName("primary")
        self.clean_button.setEnabled(False)
        self.clean_button.clicked.connect(self.start_clean)
        layout.addWidget(self.clean_button)
        return toolbar

    def _pane_selector(self) -> QWidget:
        self.pane_selector = QWidget()
        layout = row(self.pane_selector, (8, 0, 8, 5), 20)
        self.pane_buttons = []
        self.showing_result = False
        for result, key in ((False, "workspace.source"), (True, "workspace.result")):
            button = QPushButton()
            button.setObjectName("workspaceTab")
            button.setCheckable(True)
            self._workspace_copy.append((button.setText, key))
            button.clicked.connect(lambda _checked, selected=result: self._select_pane(selected))
            layout.addWidget(button)
            self.pane_buttons.append(button)
        layout.addStretch()
        self.pane_selector.hide()
        return self.pane_selector

    def _select_pane(self, result: bool) -> None:
        self.showing_result = result
        self.pane_buttons[0].setChecked(not result)
        self.pane_buttons[1].setChecked(result)
        self.source_card.setVisible(not self.sidebar_compact or not result)
        self.result_card.setVisible(not self.sidebar_compact or result)

    def _source_card(self) -> DocumentCard:
        card = DocumentCard()
        self._workspace_copy.append((card.eyebrow.setText, "workspace.source"))
        self.file_label = card.heading
        self.file_label.setMaximumHeight(42)
        self.dirty_label = self._local_label("paneMeta", "workspace.editable")
        card.header.addWidget(self.dirty_label)
        menu = QMenu(card)
        for key, handler in (("action.new", self.new), ("action.open", self.open), ("action.paste", self.paste_source), ("action.clear", self.clear_source)):
            menu.addAction(self._workspace_action(key, handler))
        card.header.addWidget(self._tool("workspace.source_actions", icon="more", menu=menu))
        self.input = QPlainTextEdit()
        self.input.setObjectName("documentEditor")
        self.input.setAcceptDrops(False)
        self.setAcceptDrops(True)
        self._workspace_copy.extend(((self.input.setPlaceholderText, "placeholder.source"), (self.input.setAccessibleName, "panel.source")))
        card.content.addWidget(self.input, 1)
        self.source_format_label = label("statusMeta")
        self.source_meta = label("statusMeta")
        card.footer_row.addWidget(self.source_format_label)
        card.footer_row.addStretch()
        card.footer_row.addWidget(self.source_meta)
        card.content.addWidget(card.footer)
        return card

    def _result_card(self) -> DocumentCard:
        card = DocumentCard()
        self._workspace_copy.extend(((card.eyebrow.setText, "workspace.result"), (card.heading.setText, "workspace.document_preview")))
        exports = QMenu(card)
        self.word_button = self._workspace_action("action.export_word", self.save_word, tip="tip.export_word")
        self.txt_button = self._workspace_action("action.export_txt", self.save_txt)
        exports.addAction(self.word_button)
        exports.addAction(self.txt_button)
        self.export_tool = self._tool("workspace.export", icon="download", menu=exports)
        self.copy_button = self._tool("action.copy", icon="copy", callback=self.copy_result)
        more = QMenu(card)
        for key, handler in (("action.undo", self.undo_result), ("action.restore", self.restore_result), ("action.clear", self.clear_result), ("result.structure", self._show_structure)):
            more.addAction(self._workspace_action(key, handler))
        self.ai_button = self._workspace_action("action.ai", self.start_ai_optimization, tip="tip.ai")
        more.addAction(self.ai_button)
        self.open_folder_button = QAction(self)
        self._workspace_copy.append((self.open_folder_button.setText, "action.open_folder"))
        self.open_folder_button.setVisible(False)
        more.addAction(self.open_folder_button)
        for widget in (self.copy_button, self.export_tool, self._tool("workspace.result_actions", icon="more", menu=more)):
            card.header.addWidget(widget)
        mode_container = QWidget()
        mode_container.setObjectName("displayModeToolbar")
        mode_row = row(mode_container, (16, 0, 16, 0), 20)
        self.result_tabs = []
        for index in (1, 0, 2):
            button = QPushButton()
            button.setObjectName("workspaceTab")
            button.setCheckable(True)
            self._workspace_copy.append((button.setText, RESULT_VIEWS[index][0]))
            button.clicked.connect(lambda _checked, view=index: self._select_result_view(view))
            if index == 2:
                button.hide()
            mode_row.addWidget(button)
            self.result_tabs.append((button, index))
        mode_row.addStretch()
        card.content.addWidget(mode_container)
        self.result_mode = QComboBox(card)
        self.result_mode.hide()
        for key, value in RESULT_VIEWS:
            self.result_mode.addItem(self.tr(key), value)
        self.output = QPlainTextEdit()
        self.output.setObjectName("documentEditor")
        self._workspace_copy.extend(((self.output.setPlaceholderText, "placeholder.result"), (self.output.setAccessibleName, "panel.result")))
        self.preview_container = QWidget()
        self.preview_container.setObjectName("previewContent")
        self.preview_layout = box(self.preview_container, (32, 24, 32, 18), 12)
        self.preview_empty = self._local_label("muted", "placeholder.result")
        self.preview_empty.setWordWrap(True)
        self.preview_layout.addWidget(self.preview_empty)
        self.preview_layout.addStretch()
        self.preview = QScrollArea()
        self.preview.setObjectName("documentPreview")
        self.preview.setWidgetResizable(True)
        self.preview.setWidget(self.preview_container)
        self.structure_output = QPlainTextEdit()
        self.structure_output.setObjectName("documentEditor")
        self.structure_output.setReadOnly(True)
        self.result_stack = QStackedWidget()
        for pane in (self.output, self.preview, self.structure_output):
            self.result_stack.addWidget(pane)
        self.result_mode.currentIndexChanged.connect(self._select_result_view)
        self.result_mode.setCurrentIndex(1)
        card.content.addWidget(self.result_stack, 1)
        self.result_notice = label("statusMeta")
        self.result_notice.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        card.footer_row.addWidget(self.result_notice, 1)
        self.residual_button = self._tool("action.view_residuals", icon="info", callback=self.show_residuals)
        self._workspace_copy.append((self.residual_button.setText, "action.view_residuals"))
        self.residual_button.hide()
        card.footer_row.addWidget(self.residual_button)
        self.result_meta = label("statusMeta")
        card.footer_row.addWidget(self.result_meta)
        card.content.addWidget(card.footer)
        return card

    def _select_result_view(self, index: int) -> None:
        if self.result_mode.currentIndex() != index:
            self.result_mode.setCurrentIndex(index)
            return
        self.result_stack.setCurrentIndex(index)
        for button, view in self.result_tabs:
            button.setChecked(view == index)
            if view == 2:
                button.setVisible(index == 2)

    def _show_structure(self) -> None:
        self._select_result_view(2)

    def _rules_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("rulesPanel")
        panel.setMinimumWidth(210)
        panel.setMaximumWidth(320)
        layout = box(panel, (16, 16, 16, 12), 8)
        header = QWidget()
        heading = row(header, (0, 0, 0, 0), 4)
        names = QWidget()
        title_column = box(names, (0, 0, 0, 0), 4)
        title_column.addWidget(self._local_label("eyebrow", "workspace.configuration"))
        self.settings_heading = self._local_label("paneTitle", "workspace.processing_rules")
        self.settings_heading.setWordWrap(True)
        title_column.addWidget(self.settings_heading)
        heading.addWidget(names, 1)
        heading.addWidget(self._tool("dialog.close", icon="close", callback=self.toggle_settings_panel))
        layout.addWidget(header)
        rules = QWidget()
        rules.setObjectName("settingsContent")
        controls = box(rules, (0, 0, 4, 0), 0)
        self.remove_markdown = RuleCheck()
        self.remove_markdown.setText(self.tr("option.remove_markdown"))
        self.remove_markdown.setChecked(True)
        self.remove_emoji = RuleCheck()
        self.remove_emoji.setText(self.tr("option.remove_emoji"))
        self.remove_emoji.setChecked(True)
        self.clean_instructional = RuleCheck()
        self.clean_instructional.setText(self.tr("option.instructional"))
        self.clean_instructional.setChecked(False)
        choice: object
        self.link_mode = RuleSelect()
        for key, choice in (("link.text", LinkMode.TEXT_ONLY), ("link.url", LinkMode.TEXT_AND_URL), ("link.markdown", LinkMode.KEEP_MARKDOWN)):
            self.link_mode.addItem(self.tr(key), choice)
        self.url_mode = RuleSelect()
        for key, choice in (("url.keep", IndependentURLMode.PRESERVE), ("url.merge", IndependentURLMode.MERGE_PREVIOUS), ("url.delete", IndependentURLMode.DELETE_TUTORIAL)):
            self.url_mode.addItem(self.tr(key), choice)
        self.paragraph_mode = RuleSelect()
        for key, choice in (("paragraph.compact", ParagraphBreakMode.COMPACT), ("paragraph.smart", ParagraphBreakMode.SMART_SECTIONS), ("paragraph.preserve", ParagraphBreakMode.PRESERVE_ALL)):
            self.paragraph_mode.addItem(self.tr(key), choice)
        self.paragraph_mode.setCurrentIndex(1)
        self.list_mode = RuleSelect()
        for key, choice in (("list.keep", ListMode.KEEP), ("list.remove", ListMode.REMOVE_MARKERS), ("list.natural", ListMode.NATURAL_PARAGRAPH)):
            self.list_mode.addItem(self.tr(key), choice)
        self.detect_math = RuleCheck()
        self.detect_math.setText(self.tr("option.detect_math"))
        self.detect_math.setChecked(True)
        self.detect_math.setToolTip(self.tr("tip.detect_math"))
        self.protect_math = RuleCheck()
        self.protect_math.setText(self.tr("option.protect_math"))
        self.protect_math.setChecked(True)
        self.protect_math.setToolTip(self.tr("tip.protect_math"))
        self.normalize_math = RuleCheck()
        self.normalize_math.setText(self.tr("option.normalize_math"))
        self.normalize_math.setChecked(True)
        self.normalize_math.setToolTip(self.tr("tip.normalize_math"))
        self.repair_math = RuleCheck()
        self.repair_math.setText(self.tr("option.repair_math"))
        self.repair_math.setChecked(True)
        self.repair_math.setToolTip(self.tr("tip.repair_math"))
        self.preserve_equation_numbers = RuleCheck()
        self.preserve_equation_numbers.setText(self.tr("option.equation_numbers"))
        self.preserve_equation_numbers.setChecked(True)
        self.word_math_omml = RuleCheck()
        self.word_math_omml.setText(self.tr("option.word_omml"))
        self.word_math_omml.setChecked(True)
        self.word_math_omml.setToolTip(self.tr("tip.word_omml"))
        self.math_output_mode = RuleSelect()
        for key, choice in (("math.preserve", MathOutputMode.PRESERVE), ("math.latex", MathOutputMode.LATEX), ("math.unicode", MathOutputMode.UNICODE)):
            self.math_output_mode.addItem(self.tr(key), choice)
        self.math_output_mode.setToolTip(self.tr("tip.math_output"))
        self._rule_values: list[tuple[QComboBox, QLabel]] = []
        self.settings_scroll = QScrollArea()
        groups = (
            ("workspace.document_structure", True, (("group.list", self.list_mode), ("group.paragraph", self.paragraph_mode))),
            ("workspace.cleanup", True, (self.remove_markdown, self.remove_emoji, self.clean_instructional)),
            ("group.links", False, (("group.links", self.link_mode), ("group.url", self.url_mode))),
            ("group.math", False, (self.detect_math, self.protect_math, self.normalize_math, self.repair_math, self.preserve_equation_numbers, self.word_math_omml, ("group.math_output", self.math_output_mode))),
        )
        for key, expanded, items in groups:
            group = RuleGroup(expanded)
            self._workspace_copy.extend(((group.toggle.setText, key), (group.toggle.setToolTip, key)))
            for item in items:
                if isinstance(item, tuple):
                    name, combo = item
                    title = self._local_label("ruleLabel", name)
                    title.setWordWrap(True)
                    title.setBuddy(combo)
                    self._workspace_copy.append((combo.setAccessibleName, name))
                    combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
                    combo.setMinimumContentsLength(0)
                    combo.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
                    value = label("ruleValue")
                    value.setWordWrap(True)
                    value.setText(combo.currentText())
                    self._rule_values.append((combo, value))
                    combo.currentIndexChanged.connect(lambda _index, control=combo, display=value: self._show_rule_value(control, display))
                    combo.currentIndexChanged.connect(self._customized)
                    group.controls.addWidget(title)
                    group.controls.addWidget(combo)
                    group.controls.addWidget(value)
                else:
                    item.toggled.connect(self._customized)
                    group.controls.addWidget(item.container)
            controls.addWidget(group)
        controls.addStretch()
        self.settings_scroll.setObjectName("settingsScrollView")
        self.settings_scroll.setWidgetResizable(True)
        self.settings_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.settings_scroll.setWidget(rules)
        self.settings_scroll.viewport().installEventFilter(self)
        layout.addWidget(self.settings_scroll, 1)
        return panel

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        if hasattr(self, "settings_scroll") and watched is self.settings_scroll.viewport() and event.type() == QEvent.Type.Resize:
            QTimer.singleShot(0, self, self._update_rule_values)
        return super().eventFilter(watched, event)

    def _update_rule_values(self) -> None:
        for combo, value in self._rule_values:
            self._show_rule_value(combo, value)

    @staticmethod
    def _show_rule_value(combo: QComboBox, value: QLabel) -> None:
        text = combo.currentText()
        combo.setToolTip(text)
        value.setText(text)
        value.setVisible(combo.fontMetrics().horizontalAdvance(text) > combo.width() - 52)

    def _focus_source(self) -> None:
        self._show_workspace(self.cleanup_workspace, self.cleanup_action)
        self._select_pane(False)
        self.input.setFocus()

    def _show_cleanup_workspace(self) -> None:
        self._show_workspace(self.cleanup_workspace, self.cleanup_action)

    def _show_workspace(self, page: QWidget, action: QAction) -> None:
        self.workspace_pages.setCurrentWidget(page)
        for candidate in (
            self.cleanup_action,
            self.conversion_action,
            self.navigation_ai_action,
            self.settings_action,
        ):
            candidate.setChecked(candidate is action)
        if self.sidebar_compact and self.sidebar_toggle.isChecked():
            self.sidebar_toggle.setChecked(False)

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
        key = "workspace.collapse" if expanded else "workspace.expand"
        self.sidebar_toggle.setAccessibleName(self.tr(key))
        self.sidebar_toggle.setToolTip(self.tr(key))
        for button in self.sidebar_buttons:
            button.setToolButtonStyle(style)
            if action := button.defaultAction():
                button.setAccessibleName(action.text().replace("&&", "&"))
        self.side_label.setVisible(expanded)
        self.workspace_sidebar.setFixedWidth((200 if self.width() > 1050 else 175) if expanded else 56)
        self._place_sidebar()

    def _place_sidebar(self) -> None:
        sidebar = self.workspace_sidebar
        layout = self.workspace_layout
        if self.sidebar_compact:
            layout.removeWidget(sidebar)
            rtl = self.layoutDirection() == Qt.LayoutDirection.RightToLeft
            layout.setContentsMargins(0 if rtl else 56, 0, 56 if rtl else 0, 0)
            x = self.workspace_shell.width() - sidebar.width() if rtl else 0
            sidebar.setGeometry(x, 0, sidebar.width(), self.workspace_shell.height())
            sidebar.raise_()
        elif layout.indexOf(sidebar) < 0:
            layout.setContentsMargins(0, 0, 0, 0)
            layout.insertWidget(0, sidebar)

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        compact = event.size().width() <= 760
        if compact != self.sidebar_compact:
            self.sidebar_compact = compact
            self.sidebar_toggle.setChecked(False if compact else self.desktop_sidebar_expanded)
            self.pane_selector.setVisible(compact)
            self._select_pane(self.showing_result)
            self._set_rules_visible(not compact)
        if self.rules_overlay_on:
            self._position_rules_overlay()
        self._render_sidebar()
        self._update_rule_values()
        self.breadcrumb.setVisible(not compact)
        if hasattr(self, "conversion_page"):
            self.conversion_page.reflow_toolbar()

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if event.key() == Qt.Key.Key_Escape:
            if self.sidebar_compact and self.sidebar_toggle.isChecked():
                self.sidebar_toggle.setChecked(False)
                self.sidebar_toggle.setFocus()
                return
            if self.settings_panel.isVisible() and self.settings_panel.isAncestorOf(self.focusWidget()):
                self._set_rules_visible(False)
                self.rules_toggle.setFocus()
                return
        super().keyPressEvent(event)

    def show_ai_workspace(self) -> None:
        self._show_workspace(self.ai_page, self.navigation_ai_action)

    def _ai_workspace(self) -> QWidget:
        page = QWidget()
        layout = box(page, (12, 0, 12, 0), 12)
        heading = QWidget()
        heading_layout = row(heading, (3, 6, 3, 6), 12)
        self.ai_heading = self._local_label("pageTitle", "workspace.refine")
        heading_layout.addWidget(self.ai_heading, 1)
        layout.addWidget(heading)

        content = QFrame()
        content.setObjectName("documentCard")
        content_layout = box(content, (20, 20, 20, 20), 12)
        self.ai_description = self._local_label("muted", "workspace.ai_privacy")
        self.ai_description.setWordWrap(True)
        content_layout.addWidget(self.ai_description)
        self.ai_configure_button = QPushButton()
        self._workspace_copy.append(
            (self.ai_configure_button.setText, "workspace.ai_provider")
        )
        self.ai_configure_button.clicked.connect(self.configure_provider)
        content_layout.addWidget(self.ai_configure_button, alignment=Qt.AlignmentFlag.AlignLeft)
        self.ai_run_button = QPushButton()
        self.ai_run_button.setObjectName("primary")
        self._workspace_copy.append((self.ai_run_button.setText, "action.ai"))
        self.ai_run_button.clicked.connect(self.start_ai_optimization)
        content_layout.addWidget(self.ai_run_button, alignment=Qt.AlignmentFlag.AlignLeft)
        content_layout.addStretch()
        layout.addWidget(content, 1)
        self._update_ai_workspace()
        return page

    def _update_ai_workspace(self, *_: object) -> None:
        if hasattr(self, "ai_run_button"):
            running = bool(self.ai_worker and self.ai_worker.isRunning())
            self.ai_run_button.setEnabled(bool(self.output.toPlainText()) and not running)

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
        self._refresh_source_meta(text)
        if self.session.local_result_text:
            self.session.result_outdated = True
            self._set_result_notice("status.outdated")

    def _refresh_source_meta(self, text: str) -> None:
        self.source_meta.setText(self.tr("workspace.characters", count=len(text)))
        source_format = self.session.source_format
        self.source_format_label.setText(
            self.tr("workspace.plain_text") if source_format in {None, "text", "txt"}
            else str(source_format).upper()
        )
        self.encoding_label.setText(self.session.encoding)

    def _set_result_notice(self, key: str, **values: object) -> None:
        self._result_notice = (key, values)
        text = self.tr(key, **values)
        if key == "status.cleaned" and self.session.residual_warnings:
            text += self.tr("status.residual_count", count=len(self.session.residual_warnings))
        self.result_notice.setText(text)
        self.result_notice.setToolTip(text)

    def _result_changed(self) -> None:
        text = self.output.toPlainText()
        self.session.edited_result_text = text
        if self.session.local_result_text:
            self.session.result_modified = text != self.session.local_result_text
            if self.session.result_modified:
                self._set_result_notice("status.modified")
                self._render_preview(None, edited_text=text)
            elif isinstance(self.session.document_tree, DocumentTree):
                self._render_preview(self.session.document_tree)
                self._set_result_notice("status.outdated" if self.session.result_outdated else "status.ready")
        self.result_meta.setText(self.tr("status.result_meta", count=len(text)))
        self._set_result_actions(bool(text))

    def _set_result_actions(self, enabled: bool) -> None:
        for button in (self.word_button, self.copy_button, self.txt_button, self.export_tool):
            button.setEnabled(enabled)

    def _customized(self, *_: object) -> None:
        if not getattr(self, "_applying_preset", False) and self.preset.currentData() != "custom":
            self.preset.blockSignals(True)
            self.preset.setCurrentIndex(self.preset.findData("custom"))
            self.preset.blockSignals(False)

    def _preset_changed(self) -> None:
        name = cast(str, self.preset.currentData())
        if name == "custom":
            return
        self._applying_preset = True
        try:
            self.remove_markdown.setChecked(name != "linebreak")
            self.remove_emoji.setChecked(name not in {"markdown", "linebreak"})
            self.clean_instructional.setChecked(name == "deep")
            self.paragraph_mode.setCurrentIndex(2 if name == "light" else 0 if name == "deep" else 1)
        finally:
            self._applying_preset = False

    def start_clean(self) -> None:
        if not self.input.toPlainText().strip():
            return
        if self.worker and self.worker.isRunning():
            self.worker.requestInterruption()
            self.clean_button.setText(self.tr("action.cancelling"))
            return
        self.session.processing_state = "processing"
        self.clean_button.setText(self.tr("action.cancel_clean"))
        self.statusBar().showMessage(self.tr("action.cancel_clean"))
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
        self.clean_button.setText(self.tr("workspace.clean_text"))
        self.clean_button.setEnabled(bool(self.input.toPlainText().strip()))
        self.statusBar().showMessage(self.tr("status.ready"))
        self._set_result_actions(bool(result.text))
        self.residual_button.setVisible(bool(result.residuals))
        self._set_result_notice("status.cleaned", count=result.stats.removed_chars, merged=result.stats.merged_linebreaks)
        self.result_meta.setText(self.tr("status.result_meta", count=len(result.text)))
        self.result_meta.setToolTip(self.tr(
            "statistics.summary", markdown=result.stats.removed_markdown,
            ai=result.stats.removed_ai_patterns, blank=result.stats.removed_blank_lines,
            emoji=result.stats.removed_emoji, headings=result.stats.headings_detected,
            columns=result.stats.empty_table_columns_removed, elapsed=result.stats.elapsed_ms,
        ))
        if self.sidebar_compact:
            self._select_pane(True)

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

    def _render_preview(self, tree: DocumentTree | None, *, edited_text: str = "") -> None:
        self.preview_empty.setVisible(not edited_text and (tree is None or not tree.children))
        while self.preview_layout.count() > 2:
            item = self.preview_layout.takeAt(1)
            if item is not None:
                widget = item.widget()
                if widget is not None:
                    widget.deleteLater()
        if tree is None:
            if edited_text:
                edited = QLabel()
                edited.setTextFormat(Qt.TextFormat.PlainText)
                edited.setText(edited_text)
                edited.setWordWrap(True)
                edited.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
                self.preview_layout.insertWidget(self.preview_layout.count() - 1, edited)
            return
        renderer = PreviewRenderer()
        for node in tree.children:
            if node.node_type == NodeType.TABLE:
                self._preview_table(node)
                continue
            rich = renderer.render(DocumentTree([node]))
            if node.node_type == NodeType.HEADING:
                level = getattr(node, "level", 1)
                size = 22 if level == 1 else 15
                rich = f'<span style="font-size:{size}px;font-weight:700">{rich.partition(">")[-1].rpartition("<")[0]}</span>'
            if node.node_type == NodeType.PARAGRAPH:
                rich = rich.replace("<p>", '<p style="line-height:160%">', 1)
            if node.node_type == NodeType.QUOTE:
                rich = rich.replace("<blockquote>", '<blockquote style="margin:8px 14px">', 1)
            label = QLabel(rich)
            label.setWordWrap(True)
            label.setTextFormat(Qt.TextFormat.RichText)
            label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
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
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.verticalHeader().hide()
        table.setHorizontalHeaderLabels([cell.normalized_text for cell in rows[0].children])
        table.horizontalHeader().hide()
        table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        renderer = PreviewRenderer()
        for row_index, table_row in enumerate(rows):
            for column, cell_node in enumerate(table_row.children):
                if not bool(getattr(cell_node, "is_merge_anchor", True)):
                    continue
                markup = renderer.render(DocumentTree([cell_node]))
                # A standalone QLabel needs cell content, not an orphan table tag.
                body = markup.partition(">")[2].rpartition("<")[0]
                cell = QLabel(body)
                cell.setTextFormat(Qt.TextFormat.RichText)
                cell.setWordWrap(True)
                cell.setMargin(6)
                cell.setAlignment(Qt.AlignmentFlag.AlignLeading | Qt.AlignmentFlag.AlignVCenter)
                if cell_node.metadata.get("header"):
                    cell.setObjectName("previewTableHead")
                table.setCellWidget(row_index, column, cell)
                row_span = max(1, int(getattr(cell_node, "row_span", 1)))
                col_span = max(1, int(getattr(cell_node, "col_span", 1)))
                if row_span > 1 or col_span > 1:
                    table.setSpan(row_index, column, row_span, col_span)
        def fit_table() -> None:
            for index in range(table.rowCount()):
                heights = [
                    widget.heightForWidth(sum(table.columnWidth(c) for c in range(col, min(columns, col + table.columnSpan(index, col)))) - 4) + 16
                    for col in range(columns)
                    if (widget := table.cellWidget(index, col)) is not None
                    and table.rowSpan(index, col) == 1
                ]
                table.setRowHeight(index, max((30, *heights)))
            table.setFixedHeight(min(420, 4 + sum(table.rowHeight(i) for i in range(table.rowCount()))))

        table.horizontalHeader().sectionResized.connect(lambda *_: QTimer.singleShot(0, table, fit_table))
        table.setFixedHeight(min(420, 4 + table.rowCount() * 32))
        self.preview_layout.insertWidget(self.preview_layout.count() - 1, table)
        QTimer.singleShot(0, table, fit_table)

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
        self.clean_button.setText(self.tr("workspace.clean_text"))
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
        self._refresh_source_meta("")
        self._set_result_notice("status.not_cleaned")
        self.residual_button.hide()
        self._render_preview(None)
        self.structure_output.clear()

    def open(self) -> None:
        name, _ = QFileDialog.getOpenFileName(
            self,
            self.tr("dialog.open"),
            "",
            self.tr("dialog.open_filter"),
        )
        if name:
            self._open_source(Path(name))

    def _open_source(self, path: Path) -> None:
        try:
            source = import_source(path)
        except Exception as exc:
            self._import_error(exc)
            return
        self.session.source_text = source.text
        self.session.source_tree = source.tree
        self.session.source_tree_valid = source.tree is not None
        self.session.source_format = source.source_format
        self.session.source_encoding = source.encoding
        self.session.source_revision += 1
        self.session.current_file = path
        self.session.encoding = source.encoding
        self.file_label.setText(path.name)
        self.input.setPlainText(source.text)
        self.session.source_modified = False
        self._refresh_source_meta(source.text)

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        urls = event.mimeData().urls()
        if len(urls) == 1 and urls[0].isLocalFile():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent) -> None:
        urls = event.mimeData().urls()
        if len(urls) == 1 and urls[0].isLocalFile():
            self._open_source(Path(urls[0].toLocalFile()))
            self._select_pane(False)
            event.acceptProposedAction()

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
        self.session.current_file = None
        self.session.source_tree = None
        self.session.source_tree_valid = False
        self.session.source_format = "markdown"
        self.session.encoding = "UTF-8"
        self.file_label.setText(self.tr("file.untitled"))
        self.input.setPlainText(SAMPLE)
        self._refresh_source_meta(SAMPLE)
        self._select_pane(False)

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
                self._set_result_notice("status.export_success", path=name)
                self.open_folder_button.setVisible(True)
                with suppress(RuntimeError):
                    self.open_folder_button.triggered.disconnect()
                    self.open_folder_button.triggered.connect(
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
        self._set_rules_visible(not self.settings_panel.isVisible())
        self.rules_toggle.setFocus()

    def _set_rules_visible(self, visible: bool) -> None:
        if self.sidebar_compact and visible and not self.rules_overlay_on:
            self.settings_panel.setParent(self.workspace_panel)
            self.rules_overlay_on = True
        elif not self.sidebar_compact and self.rules_overlay_on:
            self.splitter.addWidget(self.settings_panel)
            self.rules_overlay_on = False
        if visible and not self.sidebar_compact:
            self.splitter.setSizes([470, 470, 240])
        self.settings_panel.setVisible(visible)
        self.settings_store.setValue("workspace_rules_visible", visible)
        if visible and self.rules_overlay_on:
            self._position_rules_overlay()
        self.rules_toggle.setChecked(visible)

    def _position_rules_overlay(self) -> None:
        bounds = self.splitter.geometry()
        width = min(285, bounds.width())
        x = bounds.x() if self.layoutDirection() == Qt.LayoutDirection.RightToLeft else bounds.right() - width + 1
        self.settings_panel.setGeometry(x, bounds.y(), width, bounds.height())
        self.settings_panel.raise_()

    def apply_theme(self, theme: Theme) -> None:
        effective = self.theme_watcher.current() if theme == Theme.SYSTEM else theme
        app = cast(QApplication | None, QApplication.instance())
        if app:
            app.setStyleSheet(stylesheet(effective))
        token = DARK if effective == Theme.DARK else LIGHT
        for widget, name in self._workspace_icons:
            widget.setIcon(line_icon(name, token.text_secondary, token.accent))
        for button in self.sidebar_buttons:
            button.setIconSize(QSize(17, 17))
        self.theme_selector.blockSignals(True)
        self.theme_selector.setCurrentIndex(self.theme_selector.findData(str(self.theme_preference)))
        self.theme_selector.blockSignals(False)

    def _open_settings(self) -> None:
        self.show_settings()

    def show_settings(self) -> None:
        self._show_workspace(self.settings_page, self.settings_action)

    def _settings_workspace(self) -> QWidget:
        page = QWidget()
        layout = box(page, (12, 0, 12, 0), 12)
        heading = QWidget()
        heading_layout = row(heading, (3, 6, 3, 6), 12)
        self.settings_heading = self._local_label("pageTitle", "settings.title")
        heading_layout.addWidget(self.settings_heading, 1)
        layout.addWidget(heading)
        self.settings_tabs = QTabWidget()
        self.settings_tabs.setObjectName("settingsTabs")

        language_page = QWidget()
        language_layout = box(language_page, (20, 20, 20, 20), 10)
        self.language_heading = self._local_label("paneTitle", "settings.interface_language")
        language_layout.addWidget(self.language_heading)
        self.language_selector = QComboBox()
        for language in self.i18n.languages():
            text = (
                self.tr("settings.follow_system")
                if language.code == "system"
                else language.native_name
            )
            self.language_selector.addItem(text, language.code)
        self.language_selector.setCurrentIndex(
            self.language_selector.findData(self.i18n.preference)
        )
        self.language_selector.setMaximumWidth(360)
        self.language_selector.currentIndexChanged.connect(
            lambda: self.i18n.set_language(str(self.language_selector.currentData()))
        )
        language_layout.addWidget(self.language_selector)
        language_layout.addStretch()

        theme_page = QWidget()
        theme_layout = box(theme_page, (20, 20, 20, 20), 10)
        self.theme_heading = self._local_label("paneTitle", "settings.theme")
        theme_layout.addWidget(self.theme_heading)
        self.theme_selector = QComboBox()
        self.theme_selector.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
        self.theme_selector.setMaximumWidth(360)
        for key, value in THEMES:
            self.theme_selector.addItem(self.tr(key), str(value))
        self.theme_selector.currentIndexChanged.connect(
            lambda: self.set_theme_preference(Theme(self.theme_selector.currentData()))
        )
        theme_layout.addWidget(self.theme_selector)
        theme_layout.addStretch()

        update_page = QWidget()
        update_layout = box(update_page, (20, 20, 20, 20), 12)
        self.update_settings_heading = self._local_label("paneTitle", "update.settings")
        update_layout.addWidget(self.update_settings_heading)
        self.auto_update_checkbox = QCheckBox()
        saved_auto = self.settings_store.value("updates/automatic", True)
        self.auto_update_checkbox.setChecked(str(saved_auto).lower() in {"1", "true", "yes"})
        self.auto_update_checkbox.toggled.connect(self._save_auto_update)
        update_layout.addWidget(self.auto_update_checkbox)
        self.update_channel_label = self._local_label("muted", "update.channel")
        update_layout.addWidget(self.update_channel_label)
        self.update_channel_selector = QComboBox()
        self.update_channel_selector.addItem(self.tr("update.channel.stable"), "stable")
        self.update_channel_selector.addItem(self.tr("update.channel.beta"), "beta")
        current_channel = str(self.settings_store.value("updates/channel", "stable"))
        self.update_channel_selector.setCurrentIndex(self.update_channel_selector.findData(current_channel))
        self.update_channel_selector.setMaximumWidth(360)
        self.update_channel_selector.currentIndexChanged.connect(self._save_update_channel)
        update_layout.addWidget(self.update_channel_selector)
        self.update_settings_note = self._local_label("muted", "update.privacy")
        self.update_settings_note.setWordWrap(True)
        update_layout.addWidget(self.update_settings_note)
        self.update_last_checked = label("muted")
        update_layout.addWidget(self.update_last_checked)
        self.update_check_button = QPushButton(self.tr("update.check"))
        self.update_check_button.clicked.connect(lambda: self.check_for_updates(manual=True))
        update_layout.addWidget(self.update_check_button, alignment=Qt.AlignmentFlag.AlignLeft)
        update_layout.addStretch()

        self.settings_tabs.addTab(language_page, self.tr("settings.interface_language"))
        self.settings_tabs.addTab(theme_page, self.tr("settings.theme"))
        self.settings_tabs.addTab(update_page, self.tr("update.settings"))
        layout.addWidget(self.settings_tabs, 1)
        self._refresh_update_settings_labels()
        return page

    def _save_auto_update(self, enabled: bool) -> None:
        self.settings_store.setValue("updates/automatic", enabled)
        if enabled:
            QTimer.singleShot(100, self._maybe_auto_check_updates)

    def _save_update_channel(self, _index: int = -1) -> None:
        if not hasattr(self, "update_channel_selector"):
            return
        self.settings_store.setValue("updates/channel", self.update_channel_selector.currentData())

    def _refresh_update_settings_labels(self) -> None:
        if not hasattr(self, "update_last_checked"):
            return
        raw = str(self.settings_store.value("updates/lastSuccess", ""))
        try:
            checked_at = datetime.fromisoformat(raw.replace("Z", "+00:00"))
            date = checked_at.astimezone().strftime("%Y-%m-%d %H:%M")
            self.update_last_checked.setText(self.tr("update.last_checked", date=date))
        except ValueError:
            self.update_last_checked.setText(self.tr("update.never_checked"))

    def _maybe_auto_check_updates(self) -> None:
        automatic = self.settings_store.value("updates/automatic", True)
        if str(automatic).lower() in {"1", "true", "yes"}:
            self.check_for_updates(manual=False)

    def show_support(self) -> None:
        if self.support_popover and self.support_popover.isVisible():
            self.support_popover.close()
            return
        self.support_popover = SupportPopover(self.i18n, self)
        self.support_popover.adjustSize()
        anchor = self.support_button.mapToGlobal(QPoint(0, self.support_button.height()))
        screen = self.screen()
        if screen is not None:
            bounds = screen.availableGeometry()
            x = max(bounds.left() + 8, min(anchor.x() - self.support_popover.width() + self.support_button.width(), bounds.right() - self.support_popover.width() - 8))
            y = max(bounds.top() + 8, min(anchor.y(), bounds.bottom() - self.support_popover.height() - 8))
            self.support_popover.move(x, y)
        else:
            self.support_popover.move(anchor)
        self.support_popover.show()

    def _ensure_update_dialog(self) -> UpdateDialog:
        if self.update_dialog is None:
            self.update_dialog = UpdateDialog(self.i18n, __version__, self)
            self.update_dialog.check_requested.connect(lambda: self.check_for_updates(manual=True))
            self.update_dialog.cancel_requested.connect(self.cancel_update_check)
            self.update_dialog.skip_requested.connect(self._skip_current_update)
            self.update_dialog.remind_later_requested.connect(self._remind_later)
        return self.update_dialog

    def show_updates(self) -> None:
        dialog = self._ensure_update_dialog()
        if self.update_result is not None:
            dialog.show_result(self.update_result)
        dialog.show()
        dialog.raise_()
        dialog.activateWindow()
        if self.update_result is None and not (self.update_worker and self.update_worker.isRunning()):
            self.check_for_updates(manual=True)

    def check_for_updates(self, *, manual: bool) -> None:
        if self.update_worker and self.update_worker.isRunning():
            if manual:
                self.show_updates()
                self._ensure_update_dialog().set_checking(True)
            return
        if manual:
            dialog = self._ensure_update_dialog()
            dialog.show()
            dialog.set_checking(True)
        channel = str(self.settings_store.value("updates/channel", "stable"))
        worker = UpdateWorker(
            __version__,
            force=manual,
            include_prerelease=channel == "beta",
        )
        self.update_worker = worker
        worker.completed.connect(self._update_check_completed)
        worker.finished.connect(worker.deleteLater)
        worker.start()

    def cancel_update_check(self) -> None:
        if self.update_worker and self.update_worker.isRunning():
            self.update_worker.requestInterruption()

    def _update_check_completed(self, result: UpdateResult) -> None:
        worker = cast(UpdateWorker, self.sender())
        manual = worker.force
        if self.update_worker is worker:
            self.update_worker = None
        self.settings_store.sync()
        self.update_result = result
        available = result.status == UpdateStatus.AVAILABLE
        self.notifications_button.setProperty("updateAvailable", available)
        self.notifications_button.setAccessibleDescription(
            self.tr("update.available_accessible", version=result.release.version)
            if available and result.release
            else self.tr("update.open")
        )
        self.notifications_button.style().unpolish(self.notifications_button)
        self.notifications_button.style().polish(self.notifications_button)
        if self.update_dialog is not None:
            self.update_dialog.set_checking(False)
            self.update_dialog.show_result(result)
        self._refresh_update_settings_labels()
        if manual and result.status != UpdateStatus.CANCELLED:
            status_keys = {
                UpdateStatus.AVAILABLE: "update.available",
                UpdateStatus.LATEST: "update.latest",
                UpdateStatus.SKIPPED: "update.skipped",
                UpdateStatus.SNOOZED: "update.snoozed",
                UpdateStatus.OFFLINE: "update.offline",
                UpdateStatus.RATE_LIMITED: "update.rate_limited",
                UpdateStatus.FAILED: "update.failed",
            }
            self.statusBar().showMessage(self.tr(status_keys[result.status]), 7000)

    def _skip_current_update(self) -> None:
        if self.update_result is None or self.update_result.release is None:
            return
        release = self.update_result.release
        self.update_service.skip(release)
        self.update_result = UpdateResult(
            UpdateStatus.SKIPPED,
            self.update_result.current_version,
            release,
            self.update_result.recommended_asset,
            self.update_result.checksum_asset,
        )
        self.notifications_button.setProperty("updateAvailable", False)
        self._ensure_update_dialog().show_result(self.update_result)

    def _remind_later(self) -> None:
        if self.update_result is None or self.update_result.release is None:
            return
        release = self.update_result.release
        self.update_service.remind_later(release)
        self.update_result = UpdateResult(
            UpdateStatus.SNOOZED,
            self.update_result.current_version,
            release,
            self.update_result.recommended_asset,
            self.update_result.checksum_asset,
        )
        self.notifications_button.setProperty("updateAvailable", False)
        self._ensure_update_dialog().show_result(self.update_result)

    def _language_changed(self, _code: str) -> None:
        """Refresh the visible shell without touching session or cleaning options."""
        QApplication.instance().setLayoutDirection(self.i18n.direction())  # type: ignore[union-attr]
        QApplication.instance().setFont(FontManager(locale=self.i18n.active).application_font())  # type: ignore[union-attr]
        self.setWindowTitle(self.tr("app.title"))
        for translate, key in self._workspace_copy:
            translate(self.tr(key))
        if self.session.current_file is None:
            self.file_label.setText(self.tr("file.untitled"))
        self.clean_button.setText(self.tr("action.cancel_clean" if self.session.processing_state == "processing" else "workspace.clean_text"))
        self._refresh_source_meta(self.input.toPlainText())
        notice_key, notice_values = getattr(self, "_result_notice", ("status.not_cleaned", {}))
        self._set_result_notice(notice_key, **notice_values)
        self.result_meta.setText(self.tr("status.result_meta", count=len(self.output.toPlainText())))
        self.statusBar().showMessage(self.tr("status.ready"))
        if self.session.structure_report:
            self.structure_output.setPlainText(self._structure_report_text(self.session.structure_report))
        self._retranslate_combo(self.theme_selector, tuple((key, str(value)) for key, value in THEMES))
        language_preference = self.i18n.preference
        self.language_selector.blockSignals(True)
        self.language_selector.clear()
        for language in self.i18n.languages():
            text = (
                self.tr("settings.follow_system")
                if language.code == "system"
                else language.native_name
            )
            self.language_selector.addItem(text, language.code)
        self.language_selector.setCurrentIndex(
            self.language_selector.findData(language_preference)
        )
        self.language_selector.blockSignals(False)
        self.settings_tabs.setTabText(0, self.tr("settings.interface_language"))
        self.settings_tabs.setTabText(1, self.tr("settings.theme"))
        self.settings_tabs.setTabText(2, self.tr("update.settings"))
        self.auto_update_checkbox.setText(self.tr("update.auto_check"))
        self.update_channel_selector.setItemText(0, self.tr("update.channel.stable"))
        self.update_channel_selector.setItemText(1, self.tr("update.channel.beta"))
        self.update_check_button.setText(self.tr("update.check"))
        self._refresh_update_settings_labels()
        self.conversion_page.retranslate()
        self._retranslate_combo(self.result_mode, RESULT_VIEWS)
        self._retranslate_combo(self.preset, PRESETS)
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
        self._retranslate_combo(self.paragraph_mode, (("paragraph.compact", ParagraphBreakMode.COMPACT), ("paragraph.smart", ParagraphBreakMode.SMART_SECTIONS), ("paragraph.preserve", ParagraphBreakMode.PRESERVE_ALL)))
        self._retranslate_combo(self.list_mode, (("list.keep", ListMode.KEEP), ("list.remove", ListMode.REMOVE_MARKERS), ("list.natural", ListMode.NATURAL_PARAGRAPH)))
        self._retranslate_combo(self.link_mode, (("link.text", LinkMode.TEXT_ONLY), ("link.url", LinkMode.TEXT_AND_URL), ("link.markdown", LinkMode.KEEP_MARKDOWN)))
        self._retranslate_combo(self.url_mode, (("url.keep", IndependentURLMode.PRESERVE), ("url.merge", IndependentURLMode.MERGE_PREVIOUS), ("url.delete", IndependentURLMode.DELETE_TUTORIAL)))
        self._retranslate_combo(self.math_output_mode, (("math.preserve", MathOutputMode.PRESERVE), ("math.latex", MathOutputMode.LATEX), ("math.unicode", MathOutputMode.UNICODE)))
        self._render_sidebar()
        if self.rules_overlay_on:
            self._position_rules_overlay()

    def _retranslate_combo(self, combo: QComboBox, values: tuple[tuple[str, object], ...]) -> None:
        current = combo.currentData()
        combo.blockSignals(True)
        combo.clear()
        for key, value in values:
            combo.addItem(self.tr(key), value)
        combo.setCurrentIndex(combo.findData(current))
        combo.blockSignals(False)
        for control, value in self._rule_values:
            if combo is control:
                self._show_rule_value(control, value)
                break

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
            config = dialog.config().model_copy(update={"credential_scope": "endpoint"})
            stored = self.credential_store.save(
                config.credential_name, dialog.api_key.text(), dialog.remember.currentIndex() == 0
            )
            self.provider_store.save([config])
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
        key = self.credential_store.get(config.credential_name)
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
        self.ai_worker.finished.connect(self._update_ai_workspace)
        self.ai_worker.start()
        self._update_ai_workspace()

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
        self._show_workspace(self.conversion_page, self.conversion_action)

    def about(self) -> None:
        AboutDialog(self.i18n, self).exec()

    def stop_background_workers(self) -> None:
        for worker in (self.worker, self.ai_worker, self.update_worker):
            if worker is not None and worker.isRunning():
                worker.requestInterruption()
                worker.wait(9000)
        self.theme_watcher.stop()

    def closeEvent(self, event: QCloseEvent) -> None:
        if not self.sidebar_compact and self.settings_panel.isVisible():
            self.settings_store.setValue("workspace_document_sizes_v2", self.splitter.sizes())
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
        self.stop_background_workers()
        self.credential_store.clear_session()
        event.accept()


def create_app() -> tuple[QApplication, MainWindow]:
    app = cast(QApplication | None, QApplication.instance()) or QApplication([])
    app.setApplicationName("CleanText Studio")
    icon = resource_path("assets", "icon.png")
    if icon.exists():
        app.setWindowIcon(QIcon(str(icon)))
    return app, MainWindow()
