from dataclasses import dataclass
from enum import StrEnum

from cleantext_studio.platform import resource_path
from cleantext_studio.ui.theme.tokens import (
    CONTROL_HEIGHT,
    RADIUS,
    SPACING,
    THEME_COLORS,
    TYPOGRAPHY,
)


class Theme(StrEnum):
    SYSTEM = "system"
    LIGHT = "light"
    DARK = "dark"


@dataclass(slots=True, frozen=True)
class DesignToken:
    background: str
    sidebar: str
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
    info: str
    selection: str
    focus: str
    shadow: str
    accent_ink: str
    font_ui: str
    font_mono: str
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


def _theme_tokens(colors: dict[str, str]) -> DesignToken:
    return DesignToken(
        background=colors["background"], sidebar=colors["sidebar"], surface=colors["surface"],
        surface_alt=colors["surface_alt"], border=colors["border"], border_hover=colors["border_hover"],
        text_primary=colors["text_primary"], text_secondary=colors["text_secondary"], text_disabled=colors["text_disabled"],
        accent=colors["accent"], accent_hover=colors["accent_hover"], accent_pressed=colors["accent_pressed"],
        success=colors["success"], warning=colors["warning"], error=colors["error"], info=colors["info"],
        selection=colors["selection"], focus=colors["focus"], shadow=colors["shadow"], accent_ink=colors["accent_ink"],
        font_ui=TYPOGRAPHY["ui"], font_mono=TYPOGRAPHY["mono"],
    )


LIGHT = _theme_tokens(THEME_COLORS["light"])
DARK = _theme_tokens(THEME_COLORS["dark"])


def stylesheet(theme: Theme) -> str:
    token = DARK if theme == Theme.DARK else LIGHT
    sidebar, selected, primary_text = token.sidebar, token.selection, token.accent_ink
    arrow = resource_path("assets", "icons", "chevron-down.svg").as_posix()
    check = resource_path("assets", "icons", "check.svg").as_posix()
    return f"""
    /* Top-level windows must always paint an opaque client surface.  A broad
       QWidget transparency rule makes QDialog transparent on Windows because
       QDialog inherits QWidget. */
    QMainWindow, QDialog, QMessageBox {{ background-color:{token.background}; color:{token.text_primary}; }}
    QWidget {{ color:{token.text_primary}; font-family:{token.font_ui}; }}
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
    QPushButton, QToolButton {{ min-height:33px; padding:0 12px; border:1px solid {token.border}; border-radius:{token.radius_medium}px; background:{token.surface}; }}
    QPushButton:hover, QToolButton:hover {{ border-color:{token.border_hover}; background:{token.surface_alt}; }}
    QPushButton:pressed {{ background:{token.accent_pressed}; color:white; }} QPushButton:disabled {{ color:{token.text_disabled}; }}
    QPushButton#primary {{ color:{primary_text}; background:{token.accent}; border:none; min-height:35px; font-weight:600; }} QPushButton#primary:hover {{ background:{token.accent_hover}; }} QPushButton#primary:disabled {{ color:{token.text_secondary}; background:{selected}; }}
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
    QFrame#aboutSurface {{ background:{token.surface}; border:1px solid {token.border}; border-radius:11px; }}
    QFrame#aboutSection {{ border-top:1px solid {token.border}; }}
    QFrame#workspaceSidebar {{ background:{sidebar}; }}
    QFrame#workspaceDivider {{ background:{token.border}; }}
    QLabel#paneMeta, QLabel#muted {{ font-size:12px; color:{token.text_secondary}; }}
    QLabel#pageTitle {{ font-size:19px; font-weight:700; }}
    QLabel#paneTitle {{ font-size:14px; font-weight:700; }}
    QLabel#eyebrow {{ font-size:10px; font-weight:700; color:{token.text_secondary}; }}
    QFrame#workspaceToolbar, QFrame#documentCard, QFrame#rulesPanel {{
        background:{token.surface}; border:1px solid {token.border}; border-radius:11px;
    }}
    QFrame#rulesPanel {{ background:{token.surface_alt}; }}
    QFrame#paneHead, QWidget#displayModeToolbar {{ border-style:solid; border-width:0; border-bottom:1px solid {token.border}; }}
    QFrame#paneFooter, QFrame#ruleGroup {{ border-top:1px solid {token.border}; }}
    QLabel#statusMeta, QStatusBar {{ font-size:11px; color:{token.text_secondary}; }}
    QWidget#previewContent, QScrollArea#documentPreview {{ background:{token.surface}; }}
    QScrollArea#settingsScrollView, QScrollArea#settingsScrollView::viewport, QWidget#settingsContent {{ background:{token.surface_alt}; }}
    QLabel#previewTableHead {{ font-weight:700; background:{token.surface_alt}; }}
    QPlainTextEdit#documentEditor {{ border:0; border-radius:0; padding:14px; }}
    QPlainTextEdit#documentEditor:focus {{ border:0; }}
    QTextBrowser#documentEditor {{ border:0; border-radius:0; background:{token.surface}; padding:12px; }}
    QTabWidget#workspaceTabs::pane, QTabWidget#settingsTabs::pane {{
        border:0; border-top:1px solid {token.border}; background:{token.surface};
    }}
    QTabWidget#settingsTabs {{ background:{token.surface}; }}
    QTabBar::tab {{ background:{token.surface}; color:{token.text_secondary};
        padding:8px 14px; border-bottom:2px solid transparent; }}
    QTabBar::tab:selected {{ color:{token.accent}; border-bottom-color:{token.accent}; font-weight:600; }}
    QTabBar::tab:hover {{ color:{token.text_primary}; }}
    QTabBar::tab:disabled {{ color:{token.text_disabled}; }}
    QToolButton#workspaceNavigation {{
        min-height:37px; border:1px solid transparent; border-radius:8px;
        padding:0 12px; background:transparent; color:{token.text_secondary}; font-weight:600;
    }}
    QToolButton#workspaceNavigation:hover {{ background:{token.surface}; color:{token.text_primary}; }}
    QToolButton#workspaceNavigation:checked {{ background:{selected}; color:{token.accent}; border-color:transparent; }}
    QToolButton#workspaceIcon {{
        min-width:28px; max-width:28px; min-height:28px; max-height:28px;
        border:1px solid transparent; border-radius:8px; padding:0;
        color:{token.text_secondary}; background:transparent;
    }}
    QToolButton#workspaceIcon:hover, QToolButton#ruleDisclosure:hover {{ background:{token.surface}; }}
    QToolButton#workspaceIcon[updateAvailable="true"] {{
        border-color:{token.accent}; color:{token.accent}; background:{token.selection};
    }}
    QToolButton#workspaceTool {{ border-radius:8px; min-height:33px; }}
    QToolButton#workspaceTool:checked {{ border-color:{token.border}; }}
    QToolButton#ruleDisclosure {{
        min-height:27px; padding:0 3px; font-size:12px; font-weight:700;
        border:1px solid transparent; background:transparent; text-align:left;
    }}
    QPushButton#workspaceTab {{
        min-height:35px; padding:0; border:0; border-bottom:2px solid transparent;
        border-radius:0; background:transparent; font-size:12px; color:{token.text_secondary};
    }}
    QPushButton#workspaceTab:hover {{ color:{token.text_primary}; }}
    QPushButton#workspaceTab:checked {{ color:{token.accent}; border-bottom-color:{token.accent}; font-weight:600; }}
    QToolButton:focus, QPushButton:focus {{ border-color:{token.accent}; }}
    QToolButton#workspaceIcon:focus, QToolButton#workspaceNavigation:focus,
    QToolButton#ruleDisclosure:focus {{ border-color:{token.accent}; }}
    QLabel#ruleLabel, QLabel#ruleValue {{ font-size:12px; }}
    QLabel#ruleValue {{ color:{token.text_secondary}; }}
    QScrollBar::add-page, QScrollBar::sub-page {{ background:transparent; }}
    QFrame#rulesPanel QComboBox {{ font-size:12px; min-height:28px; }}
    QComboBox {{ min-height:33px; border-radius:8px; }}
    """
