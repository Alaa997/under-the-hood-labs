"""High-contrast dark-engineering Manim components (nodes, packets, B-trees, memory grids, token buckets)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Sequence

import numpy as np
from manim import (
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    Arrow,
    Circle,
    CurvedArrow,
    DashedLine,
    Dot,
    FadeIn,
    GrowFromCenter,
    Line,
    MoveAlongPath,
    RoundedRectangle,
    Rectangle,
    Text,
    VGroup,
    ValueTracker,
    always_redraw,
    rate_functions,
)

from .theme import COLORS, SAFE_CANVAS_CENTER, SAFE_CANVAS_WIDTH


class TechNode(VGroup):
    """Elevated engineering card/node with glowing border, title, optional subtitle, and status pill."""

    def __init__(
        self,
        title: str,
        subtitle: str = "",
        accent_color: str | None = None,
        width: float = 2.2,
        height: float = 1.05,
        corner_radius: float = 0.14,
        badge: str | None = None,
        mono_title: bool = False,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self.accent_color = accent_color or COLORS["accent_primary_cyan"]

        # Outer soft glow halo
        self.glow = RoundedRectangle(
            width=width + 0.08,
            height=height + 0.08,
            corner_radius=corner_radius + 0.03,
            fill_color=self.accent_color,
            fill_opacity=0.09,
            stroke_color=self.accent_color,
            stroke_width=3.0,
            stroke_opacity=0.22,
        )
        # Main surface
        self.body = RoundedRectangle(
            width=width,
            height=height,
            corner_radius=corner_radius,
            fill_color=COLORS["surface_elevated"],
            fill_opacity=0.96,
            stroke_color=self.accent_color,
            stroke_width=1.8,
            stroke_opacity=0.85,
        )
        # Top accent strip
        self.top_bar = RoundedRectangle(
            width=width - 0.24,
            height=0.05,
            corner_radius=0.025,
            fill_color=self.accent_color,
            fill_opacity=0.95,
            stroke_width=0,
        ).move_to(self.body.get_top() + DOWN * 0.08)

        font_title = "JetBrains Mono" if mono_title else "Space Grotesk"
        self.title_mob = Text(
            title,
            font=font_title,
            weight="BOLD",
            font_size=24,
            color=COLORS["text_primary"],
        )
        if self.title_mob.width > width - 0.26:
            self.title_mob.scale((width - 0.26) / self.title_mob.width)

        text_group = VGroup(self.title_mob)
        if subtitle:
            self.subtitle_mob = Text(
                subtitle,
                font="JetBrains Mono",
                font_size=16,
                color=COLORS["text_secondary"],
            )
            if self.subtitle_mob.width > width - 0.26:
                self.subtitle_mob.scale((width - 0.26) / self.subtitle_mob.width)
            self.subtitle_mob.next_to(self.title_mob, DOWN, buff=0.08)
            text_group.add(self.subtitle_mob)
        else:
            self.subtitle_mob = None

        text_group.move_to(self.body.get_center() + DOWN * 0.02)
        self.add(self.glow, self.body, self.top_bar, text_group)

        if badge:
            badge_text = Text(
                badge,
                font="JetBrains Mono",
                weight="BOLD",
                font_size=14,
                color=COLORS["background_deep"],
            )
            badge_bg = RoundedRectangle(
                width=badge_text.width + 0.22,
                height=badge_text.height + 0.12,
                corner_radius=0.08,
                fill_color=self.accent_color,
                fill_opacity=1.0,
                stroke_width=0,
            )
            badge_grp = VGroup(badge_bg, badge_text).move_to(
                self.body.get_top() + RIGHT * (width * 0.28)
            )
            self.badge = badge_grp
            self.add(badge_grp)
        else:
            self.badge = None

    def set_state_color(self, color: str) -> "TechNode":
        """Retint border, glow, and top accent strip (e.g., error crimson or success emerald)."""
        self.accent_color = color
        self.glow.set_fill(color, opacity=0.14).set_stroke(color, opacity=0.35)
        self.body.set_stroke(color, opacity=0.95)
        self.top_bar.set_fill(color, opacity=1.0)
        return self


class DataPacket(VGroup):
    """Glowing animated network/data packet orb with optional micro label."""

    def __init__(
        self,
        color: str | None = None,
        radius: float = 0.11,
        label: str = "",
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        c = color or COLORS["accent_primary_cyan"]
        halo = Circle(radius=radius * 2.1, fill_color=c, fill_opacity=0.22, stroke_width=0)
        core = Circle(radius=radius, fill_color=c, fill_opacity=1.0, stroke_color="#FFFFFF", stroke_width=1.2)
        self.add(halo, core)
        if label:
            lbl = Text(label, font="JetBrains Mono", weight="BOLD", font_size=14, color=COLORS["text_primary"])
            lbl.next_to(core, UP, buff=0.06)
            self.add(lbl)


class EdgeBeam(VGroup):
    """Glowing connection edge between two points with optional dashed/curved styling."""

    def __init__(
        self,
        start: np.ndarray,
        end: np.ndarray,
        color: str | None = None,
        stroke_width: float = 2.6,
        dashed: bool = False,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        c = color or COLORS["accent_primary_cyan"]
        self.glow_line = Line(start, end, stroke_color=c, stroke_width=stroke_width * 3.0, stroke_opacity=0.18)
        if dashed:
            self.core_line = DashedLine(start, end, stroke_color=c, stroke_width=stroke_width, dash_length=0.12)
        else:
            self.core_line = Line(start, end, stroke_color=c, stroke_width=stroke_width, stroke_opacity=0.92)
        self.add(self.glow_line, self.core_line)

    def packet_animation(
        self,
        packet: DataPacket | None = None,
        run_time: float = 0.65,
        color: str | None = None,
    ) -> MoveAlongPath:
        pkt = packet or DataPacket(color=color or COLORS["accent_primary_cyan"])
        return MoveAlongPath(pkt, self.core_line, run_time=run_time, rate_func=rate_functions.ease_in_out_cubic)


class MetricCounter(VGroup):
    """Animated monospace telemetry badge using pre-cached JetBrains Mono glyphs (zero per-frame SVG I/O)."""

    def __init__(
        self,
        label: str,
        initial_value: float = 0.0,
        prefix: str = "",
        suffix: str = "",
        decimals: int = 1,
        accent_color: str | None = None,
        width: float = 3.2,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self.tracker = ValueTracker(initial_value)
        self._prefix = prefix
        self._suffix = suffix
        self._decimals = decimals
        c = accent_color or COLORS["accent_primary_cyan"]

        self.bg = RoundedRectangle(
            width=width,
            height=1.0,
            corner_radius=0.14,
            fill_color=COLORS["surface_elevated"],
            fill_opacity=0.95,
            stroke_color=c,
            stroke_width=2.0,
        )
        self.label_mob = Text(
            label.upper(),
            font="JetBrains Mono",
            font_size=14,
            color=COLORS["text_secondary"],
        ).move_to(self.bg.get_top() + DOWN * 0.24)

        # Pre-render unique characters ONCE so per-frame updates do pure in-memory vector copies
        charset = set("0123456789,.-+" + prefix + suffix)
        self._glyph_cache: dict[str, Text] = {
            ch: Text(ch, font="JetBrains Mono", weight="BOLD", font_size=30, color=c)
            for ch in charset
            if ch != " "
        }
        self._last_text = ""
        self.value_mob = VGroup()
        self._sync_digits(force=True)

        def _update_digits(mob: VGroup) -> None:
            self._sync_digits(force=False)

        self.value_mob.add_updater(_update_digits)
        self.add(self.bg, self.label_mob, self.value_mob)

    def _format_value(self) -> str:
        val = self.tracker.get_value()
        if self._decimals > 0:
            return f"{self._prefix}{val:,.{self._decimals}f}{self._suffix}"
        return f"{self._prefix}{int(round(val)):,}{self._suffix}"

    def _sync_digits(self, force: bool = False) -> None:
        text = self._format_value()
        if not force and text == self._last_text:
            return
        self._last_text = text
        glyphs = VGroup()
        for ch in text:
            if ch == " ":
                continue
            tmpl = self._glyph_cache.get(ch)
            if tmpl is not None:
                glyphs.add(tmpl.copy())
        if len(glyphs) > 0:
            glyphs.arrange(RIGHT, buff=0.03)
            glyphs.move_to(self.bg.get_bottom() + UP * 0.34)
        self.value_mob.become(glyphs)


class MemoryBlockGrid(VGroup):
    """Hex-addressed RAM heap grid for memory safety, caching, and ownership visualizations."""

    def __init__(
        self,
        rows: int = 2,
        cols: int = 4,
        base_addr: int = 0x7F00,
        cell_width: float = 1.45,
        cell_height: float = 0.85,
        buff: float = 0.14,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self.cells: list[VGroup] = []
        grid = VGroup()
        idx = 0
        for r in range(rows):
            row_grp = VGroup()
            for c in range(cols):
                addr = f"0x{base_addr + idx:04X}"
                box = RoundedRectangle(
                    width=cell_width,
                    height=cell_height,
                    corner_radius=0.08,
                    fill_color=COLORS["surface_elevated"],
                    fill_opacity=0.95,
                    stroke_color=COLORS["text_secondary"],
                    stroke_width=1.4,
                )
                addr_lbl = Text(addr, font="JetBrains Mono", font_size=12, color=COLORS["text_secondary"])
                addr_lbl.move_to(box.get_top() + DOWN * 0.16)
                cell = VGroup(box, addr_lbl)
                self.cells.append(cell)
                row_grp.add(cell)
                idx += 1
            row_grp.arrange(RIGHT, buff=buff)
            grid.add(row_grp)
        grid.arrange(DOWN, buff=buff)
        self.add(grid)

    def highlight_cell(self, index: int, color: str, fill_opacity: float = 0.25) -> None:
        box = self.cells[index][0]
        box.set_stroke(color, width=2.4).set_fill(color, opacity=fill_opacity)


class BTreeVisualizer(VGroup):
    """Balanced B-Tree hierarchy for database indexing episodes."""

    def __init__(
        self,
        root_keys: Sequence[str] = ("M",),
        internal_keys: Sequence[Sequence[str]] = (("D", "H"), ("R", "W")),
        leaf_keys: Sequence[str] = ("A..C", "D..G", "H..L", "M..Q", "R..V", "W..Z"),
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self.root_node = TechNode(" | ".join(root_keys), accent_color=COLORS["accent_primary_cyan"], width=1.6, height=0.68, mono_title=True)
        self.internal_nodes = VGroup(
            *[
                TechNode(" | ".join(keys), accent_color=COLORS["accent_highlight_sky"], width=1.9, height=0.64, mono_title=True)
                for keys in internal_keys
            ]
        ).arrange(RIGHT, buff=1.1)
        self.leaf_nodes = VGroup(
            *[
                TechNode(k, accent_color=COLORS["text_secondary"], width=1.02, height=0.56, mono_title=True)
                for k in leaf_keys
            ]
        ).arrange(RIGHT, buff=0.12)

        self.root_node.move_to(UP * 2.0)
        self.internal_nodes.move_to(ORIGIN)
        self.leaf_nodes.move_to(DOWN * 2.0)

        self.edges = VGroup()
        for inode in self.internal_nodes:
            self.edges.add(EdgeBeam(self.root_node.get_bottom(), inode.get_top(), color=COLORS["accent_primary_cyan"], stroke_width=2.0))
        half = len(self.leaf_nodes) // max(1, len(self.internal_nodes))
        for i, lnode in enumerate(self.leaf_nodes):
            parent_idx = min(len(self.internal_nodes) - 1, i // max(1, half))
            self.edges.add(EdgeBeam(self.internal_nodes[parent_idx].get_bottom(), lnode.get_top(), color=COLORS["accent_highlight_sky"], stroke_width=1.6))

        self.add(self.edges, self.root_node, self.internal_nodes, self.leaf_nodes)


class TokenBucketNode(VGroup):
    """Translucent glass token bucket visualization for Rate Limiting / DDoS defense."""

    def __init__(self, capacity: int = 5, width: float = 2.1, height: float = 2.6, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self.capacity = capacity
        wall_left = Line(UP * height / 2 + LEFT * width / 2, DOWN * height / 2 + LEFT * width / 2, stroke_color=COLORS["accent_primary_cyan"], stroke_width=3.5)
        wall_right = Line(UP * height / 2 + RIGHT * width / 2, DOWN * height / 2 + RIGHT * width / 2, stroke_color=COLORS["accent_primary_cyan"], stroke_width=3.5)
        wall_bottom = Line(DOWN * height / 2 + LEFT * width / 2, DOWN * height / 2 + RIGHT * width / 2, stroke_color=COLORS["accent_primary_cyan"], stroke_width=3.5)
        glass = Rectangle(width=width, height=height, fill_color=COLORS["accent_primary_cyan"], fill_opacity=0.07, stroke_width=0)
        self.tokens = VGroup()
        token_h = (height - 0.35) / capacity
        for i in range(capacity):
            tok = RoundedRectangle(
                width=width - 0.32,
                height=token_h - 0.08,
                corner_radius=0.07,
                fill_color=COLORS["accent_success_emerald"],
                fill_opacity=0.88,
                stroke_color="#FFFFFF",
                stroke_width=1.0,
            )
            tok.move_to(DOWN * (height / 2 - 0.18 - token_h * (i + 0.5)))
            self.tokens.add(tok)
        self.add(glass, self.tokens, wall_left, wall_right, wall_bottom)


class GlassCalloutCard(VGroup):
    """3-second glassmorphic Lead Magnet / GitHub Repo CTA card positioned cleanly in safe zone."""

    def __init__(
        self,
        kicker: str,
        headline: str,
        subtext: str,
        accent_color: str | None = None,
        width: float = 6.2,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        c = accent_color or COLORS["accent_primary_cyan"]
        bg = RoundedRectangle(
            width=width,
            height=1.75,
            corner_radius=0.2,
            fill_color=COLORS["surface_elevated"],
            fill_opacity=0.94,
            stroke_color=c,
            stroke_width=2.2,
        )
        k_mob = Text(kicker.upper(), font="JetBrains Mono", weight="BOLD", font_size=16, color=c)
        h_mob = Text(headline, font="Space Grotesk", weight="BOLD", font_size=28, color=COLORS["text_primary"])
        s_mob = Text(subtext, font="Inter", font_size=18, color=COLORS["text_secondary"])
        for m in (k_mob, h_mob, s_mob):
            if m.width > width - 0.5:
                m.scale((width - 0.5) / m.width)
        stack = VGroup(k_mob, h_mob, s_mob).arrange(DOWN, buff=0.12).move_to(bg.get_center())
        self.add(bg, stack)


class TimelineSync:
    """Millisecond-accurate word-timestamp synchronizer backed by episode timestamps.json."""

    def __init__(self, timestamps_path: str | Path) -> None:
        self.path = Path(timestamps_path)
        self.words: list[dict[str, Any]] = []
        self.duration_sec: float = 0.0
        if self.path.exists():
            data = json.loads(self.path.read_text(encoding="utf-8"))
            self.words = data.get("words", [])
            self.duration_sec = float(data.get("duration_sec", 0.0))

    def word_start(self, needle: str, occurrence: int = 1, default: float = 0.0) -> float:
        """Find start time (seconds) of the Nth occurrence of a spoken word/substring."""
        needle_low = needle.lower().strip()
        seen = 0
        for w in self.words:
            token = str(w.get("word", "")).lower().strip(".,!?;:'\"()[]{}")
            if needle_low == token or needle_low in token:
                seen += 1
                if seen == occurrence:
                    return float(w["start"])
        return default

    def wait_until(self, scene: Any, target_sec: float, min_wait: float = 0.05) -> None:
        """Advance scene timeline precisely to target_sec (clamped cleanly for ±80ms sync)."""
        current = float(getattr(scene.renderer, "time", 0.0))
        delta = target_sec - current
        if delta >= min_wait:
            scene.wait(delta)
