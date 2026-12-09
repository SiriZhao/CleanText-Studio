"""Versioned CleanText Design System tokens shared with the Web frontend."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from cleantext_studio.platform import resource_path

TOKEN_DATA: dict[str, Any] = json.loads(
    resource_path("assets", "design-system", "tokens.json").read_text(encoding="utf-8")
)
DESIGN_SYSTEM_VERSION = int(TOKEN_DATA["version"])


@dataclass(frozen=True, slots=True)
class RadiusTokens:
    radius_xs: int
    radius_sm: int
    radius_md: int
    radius_lg: int
    radius_xl: int


@dataclass(frozen=True, slots=True)
class SpacingTokens:
    spacing_xs: int
    spacing_sm: int
    spacing_md: int
    spacing_lg: int
    spacing_xl: int
    spacing_xxl: int


@dataclass(frozen=True, slots=True)
class ControlHeightTokens:
    control_compact: int
    control_normal: int
    control_large: int


@dataclass(frozen=True, slots=True)
class BorderTokens:
    border_normal: int
    focus_ring_width: int


_radius = TOKEN_DATA["radius"]
RADIUS = RadiusTokens(
    _radius["xs"], _radius["sm"], _radius["md"], _radius["lg"], _radius["xl"]
)

_spacing = TOKEN_DATA["spacing"]
SPACING = SpacingTokens(
    _spacing["xs"],
    _spacing["sm"],
    _spacing["md"],
    _spacing["lg"],
    _spacing["xl"],
    _spacing["xxl"],
)

_controls = TOKEN_DATA["controls"]
CONTROL_HEIGHT = ControlHeightTokens(
    _controls["compact"], _controls["normal"], _controls["large"]
)
_borders = TOKEN_DATA["borders"]
BORDERS = BorderTokens(_borders["width"], _borders["focusRing"])

THEME_COLORS: dict[str, dict[str, str]] = TOKEN_DATA["themes"]
TYPOGRAPHY: dict[str, Any] = TOKEN_DATA["typography"]
MOTION: dict[str, Any] = TOKEN_DATA["motion"]
BREAKPOINTS: dict[str, Any] = TOKEN_DATA["breakpoints"]
