"""Data-Driven Universal 60 FPS Manim Vector Templates.

Every scene reads its JSON configuration from `SCENE_CONFIG_PATH` and exact duration
from `SCENE_DURATION`, enabling infinite software/architecture topics with zero code edits.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Arc,
    Arrow,
    Circle,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    GrowFromCenter,
    Indicate,
    Line,
    MoveAlongPath,
    ReplacementTransform,
    RoundedRectangle,
    Scene,
    SurroundingRectangle,
    Text,
    VGroup,
    Write,
    config,
    rate_functions,
)

# Set 1:1 square world coordinates by default; switches automatically for 16:9 widescreen
_ASPECT = os.environ.get("SCENE_ASPECT", "1:1")
if _ASPECT == "16:9":
    config.frame_width = 14.222
    config.frame_height = 8.0
else:
    config.frame_width = 8.0
    config.frame_height = 8.0

BG_HEX = "#070B14"
SURFACE_HEX = "#0F172A"
SURFACE_ALT = "#162033"
BORDER_HEX = "#26354F"
SLATE_LIGHT = "#E2E8F0"
SLATE_MUTED = "#94A3B8"

ACCENT_MAP = {
    "cyan": "#38BDF8",
    "emerald": "#10B981",
    "crimson": "#F43F5E",
    "amber": "#F59E0B",
    "violet": "#A78BFA",
}

FONT_SANS = "Segoe UI"
FONT_MONO = "Consolas"


def _col(name: str, default: str = "#38BDF8") -> str:
    if name.startswith("#"):
        return name
    return ACCENT_MAP.get(name.lower(), default)


def _load_cfg() -> dict[str, Any]:
    p = os.environ.get("SCENE_CONFIG_PATH")
    if p and Path(p).exists():
        return json.loads(Path(p).read_text(encoding="utf-8"))
    return {}


def _target_duration(default_sec: float = 5.5) -> float:
    return float(os.environ.get("SCENE_DURATION", str(default_sec)))


def _fit_text(mob: Text, max_width: float) -> Text:
    if mob.width > max_width and mob.width > 0:
        mob.scale(max_width / mob.width)
    return mob


def _grid_bg() -> VGroup:
    lines = VGroup()
    half_w = int(config.frame_width / 2) + 1
    for x in range(-half_w, half_w + 1):
        lines.add(Line([x * 1.0, -4.2, 0], [x * 1.0, 4.2, 0], stroke_width=1.0, stroke_color="#111C30", stroke_opacity=0.65))
    for y in range(-4, 5):
        lines.add(Line([-half_w, y * 1.0, 0], [half_w, y * 1.0, 0], stroke_width=1.0, stroke_color="#111C30", stroke_opacity=0.65))
    return lines


def _node_card(title: str, subtitle: str, accent: str, width: float = 2.8, height: float = 1.12, fill: str = SURFACE_HEX) -> VGroup:
    bg = RoundedRectangle(
        corner_radius=0.22,
        width=width,
        height=height,
        fill_color=fill,
        fill_opacity=0.96,
        stroke_color=accent,
        stroke_width=3.2,
    )
    glow = RoundedRectangle(
        corner_radius=0.25,
        width=width + 0.14,
        height=height + 0.14,
        fill_opacity=0.0,
        stroke_color=accent,
        stroke_width=1.2,
        stroke_opacity=0.35,
    )
    t1 = _fit_text(Text(str(title), font=FONT_SANS, weight="BOLD", font_size=26, color=SLATE_LIGHT), width - 0.30)
    t2 = _fit_text(Text(str(subtitle), font=FONT_MONO, font_size=17, color=accent), width - 0.30)
    lbl = VGroup(t1, t2).arrange(DOWN, buff=0.09).move_to(bg.get_center())
    return VGroup(glow, bg, lbl)


def _packet_badge(text: str, accent: str, width: float = 1.65, height: float = 0.44) -> VGroup:
    box = RoundedRectangle(
        corner_radius=0.14,
        width=width,
        height=height,
        fill_color="#121C2E",
        fill_opacity=0.98,
        stroke_color=accent,
        stroke_width=2.5,
    )
    lbl = _fit_text(Text(str(text), font=FONT_MONO, weight="BOLD", font_size=19, color=SLATE_LIGHT), width - 0.22)
    lbl.move_to(box.get_center())
    return VGroup(box, lbl)


def _shield_icon(color: str = "#10B981", scale: float = 0.68) -> VGroup:
    body = RoundedRectangle(
        corner_radius=0.10,
        width=0.72,
        height=0.56,
        fill_color=color,
        fill_opacity=0.92,
        stroke_color="#FFFFFF",
        stroke_width=1.8,
    )
    shackle = Arc(radius=0.22, start_angle=0, angle=3.14159, stroke_color=color, stroke_width=7.0)
    shackle.next_to(body, UP, buff=-0.03)
    hole = Circle(radius=0.07, fill_color=BG_HEX, fill_opacity=1.0, stroke_width=0).move_to(body.get_center())
    return VGroup(shackle, body, hole).scale(scale)


class BaseUniversalScene(Scene):
    def setup(self) -> None:
        self.camera.background_color = BG_HEX
        self.add(_grid_bg())

    def pad_to_duration(self, target_sec: float) -> None:
        rem = target_sec - self.renderer.time
        if rem > 0.04:
            self.wait(rem)


class UniversalFlowScene(BaseUniversalScene):
    """Data-driven 3-node architecture & packet/event flow with live side capture log."""

    def construct(self) -> None:
        cfg = _load_cfg()
        dur = _target_duration(5.5)
        accent = _col(cfg.get("accent", "crimson"))

        header = _fit_text(
            Text(str(cfg.get("header", "ARCHITECTURE DATA FLOW")), font=FONT_MONO, weight="BOLD", font_size=23, color=accent),
            7.2,
        ).to_edge(UP, buff=0.36)

        top_c = cfg.get("top_node", {"title": "CLIENT", "sub": "Initiator", "accent": "cyan"})
        bot_c = cfg.get("bottom_node", {"title": "TARGET", "sub": "Runtime", "accent": "amber"})
        side_c = cfg.get("side_node", {"title": "INSPECTOR", "sub": "Active Layer", "accent": "crimson"})

        top_node = _node_card(top_c.get("title", "CLIENT"), top_c.get("sub", ""), _col(top_c.get("accent", "cyan")), width=3.1).move_to([0, 2.38, 0])
        bot_node = _node_card(bot_c.get("title", "TARGET"), bot_c.get("sub", ""), _col(bot_c.get("accent", "amber")), width=3.1).move_to([0, -2.55, 0])
        side_node = _node_card(side_c.get("title", "LAYER"), side_c.get("sub", ""), _col(side_c.get("accent", "crimson")), width=2.28, fill="#1F0E18").move_to([-2.42, 0.0, 0])

        wire_top = Line(top_node.get_bottom(), [0, 0.0, 0], stroke_color=accent, stroke_width=4.0)
        wire_bot = Line([0, 0.0, 0], bot_node.get_top(), stroke_color=accent, stroke_width=4.0)
        tap_line = DashedLine(side_node.get_right(), [0, 0.0, 0], stroke_color=_col(side_c.get("accent", "crimson")), stroke_width=3.2)

        log_box = RoundedRectangle(
            corner_radius=0.18,
            width=2.85,
            height=2.35,
            fill_color="#121A2B",
            fill_opacity=0.95,
            stroke_color=accent,
            stroke_width=2.6,
        ).move_to([2.28, 0.0, 0])
        log_hdr = _fit_text(Text(str(cfg.get("log_title", "RUNTIME TRACE")), font=FONT_MONO, weight="BOLD", font_size=18, color=accent), 2.55)
        log_hdr.next_to(log_box.get_top(), DOWN, buff=0.18)

        self.play(
            FadeIn(header, shift=DOWN * 0.18),
            FadeIn(top_node, scale=0.92),
            FadeIn(bot_node, scale=0.92),
            Create(wire_top),
            Create(wire_bot),
            run_time=0.6,
        )
        self.play(FadeIn(side_node, shift=RIGHT * 0.25), Create(tap_line), FadeIn(log_box), FadeIn(log_hdr), run_time=0.5)

        packets = cfg.get("packets") or ["req: init", "proc: exec", "res: ok"]
        colors = ["#38BDF8", "#F59E0B", "#F43F5E"]
        path = Line(top_node.get_bottom() + DOWN * 0.15, bot_node.get_top() + UP * 0.15)
        step_t = max(0.72, (dur - 1.55) / max(len(packets), 1))

        for idx, p_text in enumerate(packets[:3]):
            col = colors[idx % len(colors)]
            pkt = _packet_badge(str(p_text), col, width=1.62, height=0.44).move_to(path.get_start())
            dot = Dot([0, 0, 0], color=accent, radius=0.13)
            captured = _fit_text(Text(f"> {p_text}", font=FONT_MONO, font_size=17, color=col), 2.52)
            captured.move_to(log_box.get_top() + DOWN * (0.68 + idx * 0.48))
            self.play(FadeIn(pkt, scale=0.82), run_time=0.14)
            self.play(
                MoveAlongPath(pkt, path, rate_func=rate_functions.ease_in_out_sine),
                FadeIn(dot, scale=1.5),
                FadeIn(captured, shift=RIGHT * 0.2),
                run_time=step_t * 0.72,
            )
            self.play(FadeOut(pkt), FadeOut(dot), run_time=0.12)

        self.play(Indicate(log_box, color=accent, scale_factor=1.04), run_time=0.35)
        self.pad_to_duration(dur)


class UniversalShieldScene(BaseUniversalScene):
    """Data-driven isolation / sandbox / encrypted tunnel architecture scene."""

    def construct(self) -> None:
        cfg = _load_cfg()
        dur = _target_duration(5.5)
        accent = _col(cfg.get("accent", "emerald"))

        header = _fit_text(
            Text(str(cfg.get("header", "ISOLATION BOUNDARY")), font=FONT_MONO, weight="BOLD", font_size=23, color=accent),
            7.2,
        ).to_edge(UP, buff=0.36)

        top_c = cfg.get("top_node", {"title": "PROCESS", "sub": "Scoped Namespace", "accent": "cyan"})
        bot_c = cfg.get("bottom_node", {"title": "HOST KERNEL", "sub": "Shared Core", "accent": "emerald"})
        side_c = cfg.get("side_node", {"title": "EXTERNAL", "sub": "Isolated Scope", "accent": "crimson"})

        top_node = _node_card(top_c.get("title", "TOP"), top_c.get("sub", ""), _col(top_c.get("accent", "cyan")), width=3.2).move_to([0, 2.45, 0])
        bot_node = _node_card(bot_c.get("title", "BOTTOM"), bot_c.get("sub", ""), _col(bot_c.get("accent", "emerald")), width=3.2).move_to([0, -2.55, 0])
        side_node = _node_card(side_c.get("title", "SIDE"), side_c.get("sub", ""), _col(side_c.get("accent", "crimson")), width=2.25, fill="#1F0E18").move_to([-2.52, -0.05, 0])

        tunnel = RoundedRectangle(
            corner_radius=0.34,
            width=1.42,
            height=3.65,
            fill_color=accent,
            fill_opacity=0.14,
            stroke_color=accent,
            stroke_width=4.0,
        ).move_to([0, -0.05, 0])
        lock = _shield_icon(accent, scale=0.68).move_to([0, -0.05, 0])

        info_box = RoundedRectangle(
            corner_radius=0.16,
            width=2.55,
            height=1.68,
            fill_color="#0A1F1A",
            fill_opacity=0.95,
            stroke_color=accent,
            stroke_width=2.5,
        ).move_to([2.42, -0.05, 0])
        i1 = _fit_text(Text(str(cfg.get("info_title", "ISOLATED")), font=FONT_MONO, weight="BOLD", font_size=19, color=accent), 2.25)
        i2 = _fit_text(Text(str(cfg.get("info_line1", "scope: active")), font=FONT_MONO, font_size=16, color=SLATE_LIGHT), 2.25)
        i3 = _fit_text(Text(str(cfg.get("info_line2", "ENFORCED")), font=FONT_MONO, weight="BOLD", font_size=15, color="#6EE7B7"), 2.25)
        info_grp = VGroup(i1, i2, i3).arrange(DOWN, buff=0.14).move_to(info_box.get_center())

        self.play(FadeIn(header, shift=DOWN * 0.18), FadeIn(top_node), FadeIn(bot_node), FadeIn(side_node), run_time=0.55)
        k1 = Dot(top_node.get_bottom(), color="#38BDF8", radius=0.13)
        k2 = Dot(bot_node.get_top(), color=accent, radius=0.13)
        self.play(k1.animate.move_to([0, -0.05, 0]), k2.animate.move_to([0, -0.05, 0]), run_time=0.5)
        self.play(FadeOut(k1), FadeOut(k2), Create(tunnel), GrowFromCenter(lock), run_time=0.6)

        probe = Arrow(side_node.get_right(), tunnel.get_left() + LEFT * 0.04, color="#F43F5E", stroke_width=4.2, buff=0.06)
        blocked = _fit_text(Text(str(cfg.get("blocked_label", "BLOCKED")), font=FONT_MONO, weight="BOLD", font_size=14, color="#F43F5E"), 0.72).next_to(probe, UP, buff=0.12)
        self.play(Create(probe), FadeIn(blocked), FadeIn(info_box), FadeIn(info_grp), run_time=0.6)

        packets = cfg.get("packets") or ["pkt#1", "pkt#2", "pkt#3"]
        path = Line([0, 1.55, 0], [0, -1.65, 0])
        for p_str in packets[:3]:
            pkt = _packet_badge(str(p_str), accent, width=1.30, height=0.42).move_to(path.get_start())
            self.play(MoveAlongPath(pkt, path, rate_func=rate_functions.linear), run_time=0.65)
            self.remove(pkt)

        self.play(Indicate(lock, color="#A7F3D0", scale_factor=1.18), run_time=0.4)
        self.pad_to_duration(dur)


class UniversalLayersScene(BaseUniversalScene):
    """Data-driven exploded stack / filesystem / packet / memory layout diagram."""

    def construct(self) -> None:
        cfg = _load_cfg()
        dur = _target_duration(5.5)
        accent = _col(cfg.get("accent", "cyan"))

        header = _fit_text(
            Text(str(cfg.get("header", "STACK ANATOMY")), font=FONT_MONO, weight="BOLD", font_size=23, color=accent),
            7.2,
        ).to_edge(UP, buff=0.36)

        frame_box = RoundedRectangle(
            corner_radius=0.24,
            width=7.1,
            height=4.55,
            fill_color=SURFACE_HEX,
            fill_opacity=0.96,
            stroke_color=BORDER_HEX,
            stroke_width=3.0,
        ).move_to([0, 0.32, 0])

        subtitle = _fit_text(
            Text(str(cfg.get("subtitle", "INTERNAL ARCHITECTURE LAYERS")), font=FONT_MONO, weight="BOLD", font_size=18, color=accent),
            6.5,
        ).next_to(frame_box.get_top(), DOWN, buff=0.22)

        rows_cfg = cfg.get("rows") or [
            {"key": "LAYER 1", "val": "User Interface", "highlight": False},
            {"key": "LAYER 2", "val": "Core Engine", "highlight": True},
            {"key": "LAYER 3", "val": "Host Kernel", "highlight": False},
        ]

        row_mobs = VGroup()
        hl_row = None
        row_count = min(len(rows_cfg), 5)
        spacing = 3.55 / max(row_count, 1)
        row_h = min(0.62, spacing - 0.10)

        for idx, r in enumerate(rows_cfg[:5]):
            is_hl = bool(r.get("highlight", False))
            rb = RoundedRectangle(
                corner_radius=0.12,
                width=6.45,
                height=row_h,
                fill_color="#2A0E19" if is_hl else SURFACE_ALT,
                fill_opacity=0.98,
                stroke_color="#F43F5E" if is_hl else BORDER_HEX,
                stroke_width=3.2 if is_hl else 1.8,
            )
            tk = _fit_text(Text(str(r.get("key", f"L{idx+1}")), font=FONT_MONO, weight="BOLD", font_size=17, color="#F43F5E" if is_hl else accent), 2.15)
            tv = _fit_text(Text(str(r.get("val", "")), font=FONT_MONO, weight="BOLD" if is_hl else "NORMAL", font_size=17, color="#FFE4E6" if is_hl else SLATE_LIGHT), 3.75)
            tk.move_to(rb.get_left() + RIGHT * (tk.width / 2 + 0.24))
            tv.move_to(rb.get_right() + LEFT * (tv.width / 2 + 0.24))
            grp = VGroup(rb, tk, tv)
            grp.move_to(frame_box.get_top() + DOWN * (0.92 + idx * spacing))
            row_mobs.add(grp)
            if is_hl:
                hl_row = grp

        if hl_row is None and len(row_mobs) > 0:
            hl_row = row_mobs[-1]

        footer_box = RoundedRectangle(
            corner_radius=0.20,
            width=6.9,
            height=0.86,
            fill_color="#121C2E",
            fill_opacity=0.96,
            stroke_color=accent,
            stroke_width=2.6,
        ).move_to([0, -2.75, 0])
        footer_txt = _fit_text(Text(str(cfg.get("footer", "DIRECT KERNEL EXECUTION")), font=FONT_MONO, weight="BOLD", font_size=18, color=SLATE_LIGHT), 6.35)
        footer_txt.move_to(footer_box.get_center())

        self.play(FadeIn(header), FadeIn(frame_box), FadeIn(subtitle), run_time=0.55)
        for row in row_mobs:
            self.play(FadeIn(row, shift=RIGHT * 0.18), run_time=0.32)
        if hl_row is not None:
            box_hl = SurroundingRectangle(hl_row, color="#F43F5E", buff=0.06, stroke_width=3.6, corner_radius=0.14)
            self.play(Create(box_hl), FadeIn(footer_box, shift=UP * 0.18), FadeIn(footer_txt), run_time=0.55)
            self.play(Indicate(hl_row, color="#FB7185", scale_factor=1.04), run_time=0.45)
        self.pad_to_duration(dur)


class UniversalTreeScene(BaseUniversalScene):
    """Data-driven fan-out / routing / B-Tree / multi-tenant cluster topology."""

    def construct(self) -> None:
        cfg = _load_cfg()
        dur = _target_duration(5.5)

        header = _fit_text(
            Text(str(cfg.get("header", "TOPOLOGY & ROUTING")), font=FONT_MONO, weight="BOLD", font_size=23, color="#38BDF8"),
            7.2,
        ).to_edge(UP, buff=0.36)

        root = _node_card(
            cfg.get("root_title", "DISPATCHER"),
            cfg.get("root_sub", "Shared Root"),
            "#38BDF8",
            width=4.4,
            height=1.18,
        ).move_to([0, 2.0, 0])

        mid_pill = RoundedRectangle(
            corner_radius=0.22,
            width=4.6,
            height=0.52,
            fill_color="#2A1C08",
            fill_opacity=0.95,
            stroke_color="#F59E0B",
            stroke_width=2.2,
        ).move_to([0, 0.42, 0])
        mid_txt = _fit_text(
            Text(str(cfg.get("connector_label", "DYNAMIC ROUTING")), font=FONT_MONO, weight="BOLD", font_size=17, color="#F59E0B"),
            4.2,
        ).move_to(mid_pill.get_center())

        children_cfg = cfg.get("children") or [
            {"title": "Node A", "sub": "Shard 1", "active": False},
            {"title": "Node B", "sub": "Shard 2", "active": True},
            {"title": "Node C", "sub": "Shard 3", "active": False},
            {"title": "Node D", "sub": "Shard 4", "active": False},
        ]

        positions = [[-1.9, -1.05, 0], [1.9, -1.05, 0], [-1.9, -2.55, 0], [1.9, -2.55, 0]]
        child_mobs = VGroup()
        arrows = VGroup()
        active_mob = None

        for idx, ch in enumerate(children_cfg[:4]):
            is_act = bool(ch.get("active", False))
            col = "#10B981" if is_act else "#64748B"
            fill = "#0A201B" if is_act else SURFACE_HEX
            card = _node_card(ch.get("title", f"Node {idx+1}"), ch.get("sub", ""), col, width=3.2, height=1.08, fill=fill).move_to(positions[idx])
            arr = Arrow(mid_pill.get_bottom(), card.get_top(), color=col, stroke_width=3.6 if is_act else 2.2, buff=0.08)
            child_mobs.add(card)
            arrows.add(arr)
            if is_act:
                active_mob = card

        self.play(FadeIn(header), FadeIn(root, scale=0.92), run_time=0.6)
        self.play(FadeIn(mid_pill), FadeIn(mid_txt), run_time=0.45)
        for card, arr in zip(child_mobs, arrows):
            self.play(Create(arr), FadeIn(card, scale=0.92), run_time=0.38)
        if active_mob is not None:
            self.play(Indicate(active_mob, color="#6EE7B7", scale_factor=1.06), run_time=0.55)
        self.pad_to_duration(dur)


class UniversalTransformScene(BaseUniversalScene):
    """Data-driven Before -> After upgrade / optimization morph animation."""

    def construct(self) -> None:
        cfg = _load_cfg()
        dur = _target_duration(5.5)
        accent = _col(cfg.get("accent", "emerald"))

        header = _fit_text(
            Text(str(cfg.get("header", "ARCHITECTURE UPGRADE")), font=FONT_MONO, weight="BOLD", font_size=23, color=accent),
            7.2,
        ).to_edge(UP, buff=0.36)

        l_c = cfg.get("left_node", {"title": "CLIENT", "sub": "Workload", "accent": "cyan"})
        r_c = cfg.get("right_node", {"title": "ENGINE", "sub": "Optimized", "accent": "emerald"})
        b_c = cfg.get("bottom_node", {"title": "BOTTLENECK", "sub": "BYPASSED", "accent": "crimson"})

        left_n = _node_card(l_c.get("title", "LEFT"), l_c.get("sub", ""), _col(l_c.get("accent", "cyan")), width=2.45).move_to([-2.42, 1.30, 0])
        right_n = _node_card(r_c.get("title", "RIGHT"), r_c.get("sub", ""), _col(r_c.get("accent", "emerald")), width=2.45).move_to([2.42, 1.30, 0])
        bot_n = _node_card(b_c.get("title", "LEGACY"), b_c.get("sub", ""), _col(b_c.get("accent", "crimson")), width=2.85, fill="#1F0E18").move_to([0, -1.95, 0])

        old_line = DashedLine(left_n.get_right(), right_n.get_left(), stroke_color="#F43F5E", stroke_width=4.0)
        old_lbl = _fit_text(Text(str(cfg.get("before_label", "LEGACY PATH")), font=FONT_MONO, weight="BOLD", font_size=17, color="#F43F5E"), 2.3).next_to(old_line, UP, buff=0.18)

        new_box = RoundedRectangle(
            corner_radius=0.26,
            width=1.68,
            height=0.86,
            fill_color=accent,
            fill_opacity=0.20,
            stroke_color=accent,
            stroke_width=3.6,
        ).move_to([0, 1.30, 0])
        new_lbl = _fit_text(Text(str(cfg.get("after_label", "UPGRADED")), font=FONT_MONO, weight="BOLD", font_size=17, color=accent), 2.3).next_to(new_box, UP, buff=0.18)
        lock = _shield_icon(accent, scale=0.52).move_to(new_box.get_center())

        link_bot = DashedLine(bot_n.get_top(), new_box.get_bottom(), stroke_color=SLATE_MUTED, stroke_width=2.4)
        badge = _packet_badge(str(cfg.get("badge_text", "OPTIMIZED PATH")), accent, width=3.8, height=0.54).move_to([0, -0.35, 0])

        self.play(FadeIn(header), FadeIn(left_n), FadeIn(right_n), FadeIn(bot_n), run_time=0.55)
        self.play(Create(old_line), FadeIn(old_lbl), run_time=0.45)
        self.play(
            ReplacementTransform(old_line, new_box),
            ReplacementTransform(old_lbl, new_lbl),
            GrowFromCenter(lock),
            run_time=0.75,
        )
        self.play(Create(link_bot), FadeIn(badge, scale=0.9), run_time=0.5)

        dot = Dot(left_n.get_right(), color="#6EE7B7", radius=0.13)
        self.play(dot.animate.move_to(right_n.get_left()), run_time=0.6)
        self.play(dot.animate.move_to(left_n.get_right()), run_time=0.55)
        self.play(FadeOut(dot), Indicate(new_box, color="#A7F3D0", scale_factor=1.08), run_time=0.45)
        self.pad_to_duration(dur)
