from __future__ import annotations

from functools import lru_cache

from PySide6.QtCore import QByteArray, QRectF, QSize, Qt
from PySide6.QtGui import QIcon, QMouseEvent, QPainter, QPaintEvent, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QStyle,
    QStyleOptionComboBox,
    QStylePainter,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

# The first seven symbols are the approved prototype paths (see third-party notices).
PATHS = {
    "panel": '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M9 3v18"/>',
    "file": '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7zM14 2v5h5M8 13h8M8 17h8"/>',
    "convert": '<path d="M16 3l4 4-4 4M20 7H4M8 21l-4-4 4-4M4 17h16"/>',
    "refine": '<path d="M12 3v18M5 8h14M7 16h10"/><circle cx="12" cy="8" r="2"/><circle cx="9" cy="16" r="2"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
    "rules": '<path d="M4 7h16M4 17h16"/><circle cx="8" cy="7" r="2"/><circle cx="16" cy="17" r="2"/>',
    "close": '<path d="M18 6 6 18M6 6l12 12"/>',
    "more": '<path d="M5 12h.01M12 12h.01M19 12h.01" stroke-width="3"/>',
    "copy": '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/>',
    "download": '<path d="M12 3v12m-4-4 4 4 4-4M4 16v4h16v-4"/>',
    "dot": '<circle cx="12" cy="12" r="9" fill="currentColor"/>',
    "coffee": '<path d="M10 2v2M14 2v2M4 7h16l-1.2 11.2A2 2 0 0 1 16.8 20H7.2a2 2 0 0 1-2-1.8L4 7Z"/><path d="M20 10h1a2 2 0 1 1 0 4h-1M8 11v3M12 11v3M16 11v3"/>',
    "bell": '<path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9M10 21h4"/>',
}


@lru_cache(maxsize=64)
def line_icon(name: str, color: str, selected: str | None = None) -> QIcon:
    icon = QIcon()
    for state, ink in ((QIcon.State.Off, color), (QIcon.State.On, selected or color)):
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
            f'fill="none" stroke="{ink}" stroke-width="1.8" '
            'stroke-linecap="round" stroke-linejoin="round">'
            f'{PATHS[name].replace("currentColor", ink)}</svg>'
        )
        renderer = QSvgRenderer(QByteArray(svg.encode()))
        for ratio in (1, 2, 3):
            for size in (7, 17):
                pixmap = QPixmap(size * ratio, size * ratio)
                pixmap.fill(Qt.GlobalColor.transparent)
                with QPainter(pixmap) as painter:
                    renderer.render(painter, QRectF(0, 0, size * ratio, size * ratio))
                pixmap.setDevicePixelRatio(ratio)
                icon.addPixmap(pixmap, QIcon.Mode.Normal, state)
    return icon


def box(parent: QWidget, margins: tuple[int, int, int, int], spacing: int) -> QVBoxLayout:
    layout = QVBoxLayout(parent)
    layout.setContentsMargins(*margins)
    layout.setSpacing(spacing)
    return layout


def row(parent: QWidget, margins: tuple[int, int, int, int], spacing: int) -> QHBoxLayout:
    layout = QHBoxLayout(parent)
    layout.setContentsMargins(*margins)
    layout.setSpacing(spacing)
    return layout


def label(role: str) -> QLabel:
    widget = QLabel()
    widget.setTextFormat(Qt.TextFormat.PlainText)
    widget.setObjectName(role)
    return widget


def icon_button() -> QToolButton:
    button = QToolButton()
    button.setObjectName("workspaceIcon")
    button.setIconSize(QSize(17, 17))
    button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
    return button


class DocumentCard(QFrame):
    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("documentCard")
        self.content = box(self, (1, 1, 1, 1), 0)
        header = QFrame()
        header.setObjectName("paneHead")
        header.setMinimumHeight(68)
        self.header = row(header, (16, 8, 12, 8), 8)
        titles = QWidget()
        title_layout = box(titles, (0, 0, 0, 0), 3)
        self.eyebrow = label("eyebrow")
        self.heading = label("paneTitle")
        for title in (self.eyebrow, self.heading):
            title.setWordWrap(True)
            title_layout.addWidget(title)
        self.header.addWidget(titles, 1)
        self.content.addWidget(header)
        self.footer = QFrame()
        self.footer.setObjectName("paneFooter")
        self.footer.setMinimumHeight(32)
        self.footer_row = row(self.footer, (16, 3, 16, 3), 8)


class RuleGroup(QFrame):
    def __init__(self, expanded: bool) -> None:
        super().__init__()
        self.setObjectName("ruleGroup")
        layout = box(self, (0, 5, 0, 7), 6)
        self.toggle = QToolButton()
        self.toggle.setObjectName("ruleDisclosure")
        self.toggle.setSizePolicy(self.sizePolicy().Policy.Expanding, self.sizePolicy().Policy.Fixed)
        self.toggle.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.toggle.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.toggle.setCheckable(True)
        layout.addWidget(self.toggle)
        self.body = QWidget()
        self.controls = box(self.body, (3, 0, 3, 5), 8)
        layout.addWidget(self.body)
        self.toggle.toggled.connect(self.set_expanded)
        self.toggle.setChecked(expanded)
        self.set_expanded(expanded)

    def set_expanded(self, expanded: bool) -> None:
        self.body.setVisible(expanded)
        self.toggle.setArrowType(Qt.ArrowType.DownArrow if expanded else Qt.ArrowType.RightArrow)


class RuleLabel(QLabel):
    def __init__(self, control: QCheckBox) -> None:
        super().__init__()
        self.control = control

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton and self.rect().contains(event.position().toPoint()):
            self.control.click()
        super().mouseReleaseEvent(event)


class RuleCheck(QCheckBox):
    """Native keyboard checkbox plus a wrapping label that forwards mouse activation."""

    def __init__(self) -> None:
        super().__init__()
        self.setFixedWidth(22)
        self.text_label = RuleLabel(self)
        self.text_label.setObjectName("ruleLabel")
        self.text_label.setTextFormat(Qt.TextFormat.PlainText)
        self.text_label.setWordWrap(True)
        self.text_label.setBuddy(self)
        self.container = QWidget()
        layout = row(self.container, (0, 0, 0, 0), 4)
        layout.addWidget(self, alignment=Qt.AlignmentFlag.AlignTop)
        layout.addWidget(self.text_label, 1)

    def setText(self, text: str) -> None:
        title, _, description = text.partition("\n")
        self.text_label.setText(title)
        self.text_label.setToolTip(description)
        self.setAccessibleName(title)
        self.setAccessibleDescription(description)


class RuleSelect(QComboBox):
    def paintEvent(self, event: QPaintEvent) -> None:
        option = QStyleOptionComboBox()
        self.initStyleOption(option)
        bounds = self.style().subControlRect(
            QStyle.ComplexControl.CC_ComboBox, option,
            QStyle.SubControl.SC_ComboBoxEditField, self,
        )
        option.currentText = option.fontMetrics.elidedText(
            option.currentText, Qt.TextElideMode.ElideRight, max(0, bounds.width() - 4),
        )
        painter = QStylePainter(self)
        try:
            painter.drawComplexControl(QStyle.ComplexControl.CC_ComboBox, option)
            painter.drawControl(QStyle.ControlElement.CE_ComboBoxLabel, option)
        finally:
            painter.end()
