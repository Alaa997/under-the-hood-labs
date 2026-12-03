"""Brand tokens, 9:16 60FPS coordinate helpers, and StudioScene base class."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import manimpango
import numpy as np

# Ensure user-space TinyTeX (latex + dvisvgm) is always on PATH for Manim MathTex/Tex
_appdata = os.environ.get("APPDATA", "")
if _appdata:
    _tinytex_bin = Path(_appdata) / "TinyTeX" / "bin" / "windows"
    if _tinytex_bin.exists() and str(_tinytex_bin) not in os.environ.get("PATH", ""):
        os.environ["PATH"] = f"{_tinytex_bin}{os.pathsep}{os.environ.get('PATH', '')}"
from manim import (
    ORIGIN,
    UP,
    DOWN,
    LEFT,
    RIGHT,
    Line,
    Rectangle,
    MovingCameraScene,
    VGroup,
    Circle,
    config,
    rate_functions,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
BRAND_TOKENS_PATH = REPO_ROOT / "config" / "brand_tokens.json"
FONTS_DIR = REPO_ROOT / "shared_assets" / "fonts"

# Register bundled studio fonts with Pango so JetBrains Mono, Space Grotesk, and Inter always render
if FONTS_DIR.exists():
    for _ttf in sorted(FONTS_DIR.glob("*.ttf")):
        try:
            manimpango.register_font(str(_ttf))
        except Exception:
            pass

with BRAND_TOKENS_PATH.open("r", encoding="utf-8") as _f:
    BRAND: dict[str, Any] = json.load(_f)

COLORS: dict[str, str] = BRAND["colors"]

# Canvas geometry: 1080x1920 mapped to 9.0 x 16.0 Manim units (1 unit = 120 px)
PX_PER_UNIT = 120.0
FRAME_WIDTH = 9.0
FRAME_HEIGHT = 16.0


def configure_vertical_hd(transparent: bool = False) -> None:
    """Configure Manim globally for 1080x1920 @ 60 FPS vertical broadcast output."""
    config.pixel_width = BRAND["canvas"]["width"]
    config.pixel_height = BRAND["canvas"]["height"]
    config.frame_rate = BRAND["canvas"]["fps"]
    config.frame_width = FRAME_WIDTH
    config.frame_height = FRAME_HEIGHT
    config.background_color = COLORS["background_deep"]
    config.transparent = transparent


def px_to_manim(px_x: float, px_y: float) -> np.ndarray:
    """Convert top-left pixel coordinates (0..1080, 0..1920) to Manim world coords."""
    x = (px_x / PX_PER_UNIT) - (FRAME_WIDTH / 2.0)
    y = (FRAME_HEIGHT / 2.0) - (px_y / PX_PER_UNIT)
    return np.array([x, y, 0.0], dtype=float)


def px_size_to_manim(px_size: float) -> float:
    """Convert pixel distance into Manim world units."""
    return px_size / PX_PER_UNIT


# Platform Safe-Zone Bounding Box (strictly avoids TikTok / YouTube Shorts UI overlays)
_pv = BRAND["safe_zones"]["primary_visual_canvas"]
SAFE_X_MIN = px_to_manim(_pv["x_min"], 0)[0]
SAFE_X_MAX = px_to_manim(_pv["x_max"], 0)[0]
SAFE_Y_MAX = px_to_manim(0, _pv["y_min"])[1]
SAFE_Y_MIN = px_to_manim(0, _pv["y_max"])[1]
SAFE_CANVAS_WIDTH = px_size_to_manim(_pv["width"])    # 7.0 units (840px)
SAFE_CANVAS_HEIGHT = px_size_to_manim(_pv["height"])  # 8.333 units (1000px)
SAFE_CANVAS_CENTER = np.array(
    [(SAFE_X_MIN + SAFE_X_MAX) / 2.0, (SAFE_Y_MIN + SAFE_Y_MAX) / 2.0, 0.0],
    dtype=float,
)

_cz = BRAND["safe_zones"]["kinetic_caption_zone"]
CAPTION_ZONE_CENTER = px_to_manim(_cz["center_x"], _cz["center_y"])

# Snappy exponential ease-out matching cubic-bezier(0.16, 1, 0.3, 1)
SNAPPY_EASE = rate_functions.ease_out_expo


class StudioScene(MovingCameraScene):
    """Base broadcast scene with animated dark micro-grid, radial vignette, and safe-zone layout."""

    transparent_overlay: bool = False
    show_safe_zone_debug: bool = False
    enable_micro_motion: bool = True

    def setup(self) -> None:
        super().setup()
        configure_vertical_hd(transparent=self.transparent_overlay)
        self.camera.background_color = COLORS["background_deep"]
        self._elapsed_grid_t = 0.0

        if not self.transparent_overlay:
            self._build_backdrop()

        if self.show_safe_zone_debug:
            self._add_safe_zone_guides()

    def _build_backdrop(self) -> None:
        """Create subtle radial vignette and 4% opacity drifting engineering micro-grid."""
        # Subtle layered radial glow behind primary canvas center
        vignette = VGroup()
        for idx, (radius, opacity) in enumerate([(5.8, 0.04), (4.2, 0.05), (2.6, 0.06)]):
            glow = Circle(
                radius=radius,
                fill_color=COLORS["accent_primary_cyan"] if idx == 2 else "#1E3A5F",
                fill_opacity=opacity,
                stroke_width=0,
            ).move_to(SAFE_CANVAS_CENTER)
            vignette.add(glow)
        vignette.set_z_index(-100)
        self.add(vignette)

        # 4% opacity moving micro-grid
        grid_lines = VGroup()
        step = 0.5  # 60px spacing
        for x in np.arange(-FRAME_WIDTH / 2.0 - 1.0, FRAME_WIDTH / 2.0 + 1.5, step):
            grid_lines.add(
                Line(
                    np.array([x, -FRAME_HEIGHT / 2.0 - 1.0, 0.0]),
                    np.array([x, FRAME_HEIGHT / 2.0 + 1.0, 0.0]),
                    stroke_color=COLORS["background_grid"],
                    stroke_width=1.0,
                    stroke_opacity=0.14,
                )
            )
        for y in np.arange(-FRAME_HEIGHT / 2.0 - 1.0, FRAME_HEIGHT / 2.0 + 1.5, step):
            grid_lines.add(
                Line(
                    np.array([-FRAME_WIDTH / 2.0 - 1.0, y, 0.0]),
                    np.array([FRAME_WIDTH / 2.0 + 1.0, y, 0.0]),
                    stroke_color=COLORS["background_grid"],
                    stroke_width=1.0,
                    stroke_opacity=0.14,
                )
            )
        grid_lines.set_z_index(-90)

        if self.enable_micro_motion:
            def _drift_grid(mob: VGroup, dt: float) -> None:
                self._elapsed_grid_t += dt
                dx = (self._elapsed_grid_t * 0.09) % step
                dy = (self._elapsed_grid_t * 0.06) % step
                mob.move_to(np.array([dx - step / 2.0, -dy + step / 2.0, 0.0]))

            grid_lines.add_updater(_drift_grid)

        self.bg_grid = grid_lines
        self.add(grid_lines)

    def _add_safe_zone_guides(self) -> None:
        """Render non-shipping debug guides for Primary Canvas and Caption Zone."""
        primary_box = Rectangle(
            width=SAFE_CANVAS_WIDTH,
            height=SAFE_CANVAS_HEIGHT,
            stroke_color=COLORS["accent_success_emerald"],
            stroke_width=2.0,
            stroke_opacity=0.65,
        ).move_to(SAFE_CANVAS_CENTER)
        caption_box = Rectangle(
            width=px_size_to_manim(_cz["max_width"]),
            height=px_size_to_manim(_cz["y_max"] - _cz["y_min"]),
            stroke_color=COLORS["accent_warning_amber"],
            stroke_width=2.0,
            stroke_opacity=0.65,
        ).move_to(CAPTION_ZONE_CENTER)
        self.add(primary_box, caption_box)

    def safe_point(self, nx: float, ny: float) -> np.ndarray:
        """
        Return world coordinates inside the Active Primary Visual Canvas.
        nx in [-1.0, 1.0] (left..right), ny in [-1.0, 1.0] (bottom..top).
        """
        return SAFE_CANVAS_CENTER + np.array(
            [nx * (SAFE_CANVAS_WIDTH / 2.0), ny * (SAFE_CANVAS_HEIGHT / 2.0), 0.0],
            dtype=float,
        )
