from dataclasses import dataclass
from enum import StrEnum

from cleantext_studio.platform import resource_path
from cleantext_studio.ui.theme.tokens import CONTROL_HEIGHT, RADIUS, SPACING


class Theme(StrEnum):
    SYSTEM = "system"
    LIGHT = "light"
    DARK = "dark"


@dataclass(slots=True, frozen=True)
class DesignToken:
    background: str
    surface: str
    surface_alt: str
    border: str
    border_hover: str
    text_primary: str
    text_secondary: str
    text_disabled: str
    accent: str
    accent_hover: str
    accent_pressed: str
    success: str
    warning: str
    error: str
    selection: str
    xs: int = SPACING.spacing_xs
    sm: int = SPACING.spacing_sm
    md: int = SPACING.spacing_md
    lg: int = SPACING.spacing_lg
    xl: int = SPACING.spacing_xl
    radius_small: int = RADIUS.radius_sm
    radius_medium: int = RADIUS.radius_md
    radius_large: int = RADIUS.radius_lg
    radius_dialog: int = RADIUS.radius_xl
    control_height_small: int = CONTROL_HEIGHT.control_compact
    control_height_medium: int = CONTROL_HEIGHT.control_normal
    control_height_large: int = CONTROL_HEIGHT.control_large


LIGHT = DesignToken(
    "#f2f5f7",
    "#ffffff",
    "#f7f9fa",
    "#dde5e9",
    "#2d737c",
    "#23313a",
    "#667984",
    "#a2a8b7",
    "#2d737c",
    "#255f68",
    "#204f56",
    "#3b9b70",
    "#c58a2a",
    "#c84b55",
    "#cbe9e5",
)
DARK = DesignToken(
    "#161c20",
    "#222b30",
    "#29343a",
    "#39474d",
    "#85d0c6",
    "#e6eeed",
    "#a8b7b8",
    "#697083",
    "#85d0c6",
    "#a5e4da",
    "#69b6ad",
    "#58b98c",
    "#d5a34c",
    "#e06b75",
    "#305c58",
)


def stylesheet(theme: Theme) -> str:
    token = DARK if theme == Theme.DARK else LIGHT
    primary_text = "#142322" if theme == Theme.DARK else "#ffffff"
    arrow = resource_path("assets", "icons", "chevron-down.svg").as_posix()
    check = resource_path("assets", "icons", "check.svg").as_posix()
    return f"""
    /* Top-level windows must always paint an opaque client surface.  A broad
       QWidget transparency rule makes QDialog transparent on Windows because
       QDialog inherits QWidget. */
    QMainWindow, QDialog, QMessageBox {{ background-color:{token.background}; color:{token.text_primary}; }}
    QWidget {{ color:{token.text_primary}; }}
    QToolBar, QStatusBar, QSplitter#mainSplitter {{ background:{token.background}; border:0; }}
    QSplitter#mainSplitter::handle {{ background:{token.background}; }}
    QToolButton#workspaceNavigation {{ background:transparent; border:1px solid transparent; padding:4px; }}
    QToolButton#workspaceNavigation:hover, QToolButton#workspaceNavigation:focus {{ border-color:{token.border}; background:{token.surface}; }}
    QToolButton#workspaceNavigation:checked {{ border-color:{token.accent}; background:{token.surface}; }}
    QStatusBar::item {{ border:0; }}
    QFrame#cardPanel {{ background:{token.surface}; border:1px solid {token.border}; border-radius:{token.radius_large}px; }}
    QWidget#displayModeToolbar {{ background:transparent; border:none; }}
    /* Qt scroll viewports do not composite transparent backgrounds reliably on Windows.
       Match the owning CardPanel surface instead of exposing the app background. */
    QScrollArea#settingsScrollView, QScrollArea#settingsScrollView::viewport, QWidget#settingsContent {{ background:{token.surface}; border:none; }}
    QWidget#previewContent {{ background:{token.surface}; border:none; }}
    QLabel#panelTitle {{ background:transparent; padding:0 {token.xs}px; }}
    QLabel#ruleCount {{ background:{token.surface_alt}; border:1px solid {token.border}; border-radius:{token.radius_medium}px; padding:{token.sm}px; }}
    QPlainTextEdit, QTextEdit, QLineEdit, QSpinBox, QDoubleSpinBox {{ background:{token.surface}; color:{token.text_primary}; border:1px solid {token.border}; border-radius:{token.radius_medium}px; padding:8px; selection-background-color:{token.selection}; }}
    QScrollArea, QAbstractScrollArea {{ background:{token.surface}; border:0; }}
    QScrollArea::viewport, QAbstractScrollArea::viewport {{ background:{token.surface}; border:0; }}
    QTableView, QTableWidget, QTableView::viewport, QTableWidget::viewport {{ background:{token.surface}; color:{token.text_primary}; gridline-color:{token.border}; }}
    QTableView::item, QTableWidget::item {{ background:{token.surface}; color:{token.text_primary}; }}
    QHeaderView::section {{ background:{token.surface_alt}; color:{token.text_primary}; border:1px solid {token.border}; padding:4px; }}
    QPlainTextEdit:focus, QLineEdit:focus, QComboBox:focus {{ border:1px solid {token.accent}; }}
    QPushButton, QToolButton {{ min-height:{token.control_height_medium}px; padding:2px 12px; border:1px solid {token.border}; border-radius:{token.radius_medium}px; background:{token.surface}; }}
    QPushButton:hover, QToolButton:hover {{ border-color:{token.border_hover}; background:{token.surface_alt}; }}
    QPushButton:pressed {{ background:{token.accent_pressed}; color:white; }} QPushButton:disabled {{ color:{token.text_disabled}; }}
    QPushButton#primary {{ color:{primary_text}; background:{token.accent}; border:none; min-height:{token.control_height_large}px; font-weight:600; }} QPushButton#primary:hover {{ background:{token.accent_hover}; }}
    QPushButton#danger {{ color:{token.error}; }} QLabel#muted {{ color:{token.text_secondary}; background:transparent; }}
    QLabel, QCheckBox {{ background:transparent; }}
    QComboBox {{ min-height:{token.control_height_medium}px; border:1px solid {token.border}; border-radius:{token.radius_medium}px; padding:0 32px 0 10px; background:{token.surface}; }}
    QComboBox::drop-down {{ width:28px; border:0; border-top-right-radius:{token.radius_medium}px; border-bottom-right-radius:{token.radius_medium}px; }} QComboBox::down-arrow {{ image:url({arrow}); width:12px; height:12px; }}
    QComboBox QAbstractItemView {{ background:{token.surface}; color:{token.text_primary}; border:1px solid {token.border}; border-radius:{token.radius_medium}px; padding:6px; selection-background-color:{token.selection}; outline:0; }}
    QCheckBox {{ spacing:{token.sm}px; }} QCheckBox::indicator {{ width:17px; height:17px; border:1px solid {token.border}; border-radius:{token.radius_small}px; background:{token.surface}; }} QCheckBox::indicator:hover {{ border-color:{token.border_hover}; background:{token.surface_alt}; }} QCheckBox::indicator:pressed {{ background:{token.selection}; }} QCheckBox::indicator:checked {{ background:{token.accent}; border-color:{token.accent}; image:url({check}); }} QCheckBox::indicator:checked:hover {{ background:{token.accent_hover}; }} QCheckBox::indicator:checked:disabled {{ background:{token.text_disabled}; border-color:{token.text_disabled}; }} QCheckBox::indicator:focus {{ border:2px solid {token.accent}; }}
    QRadioButton::indicator {{ width:17px; height:17px; border:1px solid {token.border}; border-radius:9px; }} QRadioButton::indicator:checked {{ background:{token.accent}; border:4px solid {token.surface}; }}
    QMenu {{ background:{token.surface}; color:{token.text_primary}; border:1px solid {token.border}; border-radius:{token.radius_medium}px; padding:6px; }} QMenu::item:selected {{ background:{token.selection}; border-radius:6px; }}
    QToolTip {{ color:{token.text_primary}; background:{token.surface_alt}; border:1px solid {token.border}; border-radius:6px; padding:6px; }}
    QToolBar QToolButton {{ min-height:36px; padding:0 12px; font-size:13px; margin-left:6px; }} QToolButton::menu-indicator {{ image:none; width:0; }}
    QScrollBar:vertical {{ width:12px; background:transparent; }} QScrollBar::handle:vertical {{ min-height:30px; background:{token.border}; border-radius:6px; }} QScrollBar::handle:vertical:hover {{ background:{token.border_hover}; }} QScrollBar::add-line, QScrollBar::sub-line {{ height:0; }}
    """
