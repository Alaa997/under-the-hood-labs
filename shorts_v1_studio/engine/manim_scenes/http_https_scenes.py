"""Bespoke 60 FPS Manim Vector Architecture Scenes for Episode 01: HTTP vs HTTPS (TLS 1.3, SNI & ECH).

Rendered at 1080x1080 @ 60 FPS on deep obsidian (#070B14) to composite cleanly into
both 9:16 Short-Form and 16:9 Long-Form Remotion compositions.
"""

from __future__ import annotations

import os
from manim import (
    BLUE_C,
    DOWN,
    DR,
    LEFT,
    ORIGIN,
    RIGHT,
    UL,
    UP,
    UR,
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
    Polygon,
    Rectangle,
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

# Lock Manim 1:1 square world coordinates [-4.0, +4.0] x [-4.0, +4.0] for 1080x1080 renders
config.frame_width = 8.0
config.frame_height = 8.0

# Studio palette (matches Remotion design tokens)
BG_HEX = "#070B14"
SURFACE_HEX = "#0F172A"
SURFACE_ALT = "#162033"
BORDER_HEX = "#26354F"
CYAN = "#38BDF8"
EMERALD = "#10B981"
CRIMSON = "#F43F5E"
AMBER = "#F59E0B"
VIOLET = "#A78BFA"
SLATE_LIGHT = "#E2E8F0"
SLATE_MUTED = "#94A3B8"

FONT_SANS = "Segoe UI"
FONT_MONO = "Consolas"


def _target_duration(default_sec: float) -> float:
    return float(os.environ.get("SCENE_DURATION", str(default_sec)))


def _build_grid_bg() -> VGroup:
    """Subtle technical blueprint grid so the canvas has studio depth."""
    lines = VGroup()
    for x in range(-4, 5):
        lines.add(Line([x * 1.0, -4.2, 0], [x * 1.0, 4.2, 0], stroke_width=1.0, stroke_color="#111C30", stroke_opacity=0.65))
    for y in range(-4, 5):
        lines.add(Line([-4.2, y * 1.0, 0], [4.2, y * 1.0, 0], stroke_width=1.0, stroke_color="#111C30", stroke_opacity=0.65))
    return lines


def _fit_text(mob: Text, max_width: float) -> Text:
    if mob.width > max_width:
        mob.scale(max_width / mob.width)
    return mob


def _node_card(title: str, subtitle: str, accent: str, width: float = 2.75, height: float = 1.15) -> VGroup:
    bg = RoundedRectangle(
        corner_radius=0.22,
        width=width,
        height=height,
        fill_color=SURFACE_HEX,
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
    t1 = _fit_text(Text(title, font=FONT_SANS, weight="BOLD", font_size=26, color=SLATE_LIGHT), width - 0.32)
    t2 = _fit_text(Text(subtitle, font=FONT_MONO, font_size=18, color=accent), width - 0.32)
    label = VGroup(t1, t2).arrange(DOWN, buff=0.10)
    label.move_to(bg.get_center())
    return VGroup(glow, bg, label)


def _padlock_icon(color: str = EMERALD, scale: float = 0.55) -> VGroup:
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


def _packet_badge(text: str, accent: str, width: float = 3.2, height: float = 0.58) -> VGroup:
    box = RoundedRectangle(
        corner_radius=0.14,
        width=width,
        height=height,
        fill_color="#121C2E",
        fill_opacity=0.98,
        stroke_color=accent,
        stroke_width=2.6,
    )
    lbl = Text(text, font=FONT_MONO, weight="BOLD", font_size=21, color=SLATE_LIGHT)
    if lbl.width > width - 0.3:
        lbl.scale((width - 0.3) / lbl.width)
    lbl.move_to(box.get_center())
    return VGroup(box, lbl)


def _isp_eye_badge(width: float = 2.45, height: float = 1.12) -> VGroup:
    outer = RoundedRectangle(
        corner_radius=0.22,
        width=width,
        height=height,
        fill_color="#1F0E18",
        fill_opacity=0.96,
        stroke_color=CRIMSON,
        stroke_width=3.5,
    )
    title = _fit_text(Text("ISP ROUTER", font=FONT_SANS, weight="BOLD", font_size=24, color=CRIMSON), width - 0.28)
    sub = _fit_text(Text("PASSIVE WIRETAP", font=FONT_MONO, font_size=16, color="#FDA4AF"), width - 0.28)
    grp = VGroup(title, sub).arrange(DOWN, buff=0.09).move_to(outer.get_center())
    return VGroup(outer, grp)


class BaseSquareScene(Scene):
    def setup(self) -> None:
        self.camera.background_color = BG_HEX
        self.add(_build_grid_bg())

    def pad_to_duration(self, target_sec: float) -> None:
        elapsed = self.renderer.time
        rem = target_sec - elapsed
        if rem > 0.04:
            self.wait(rem)


class ManimHttpPlaintext(BaseSquareScene):
    """Beat 03: Plain HTTP on Port 80 — naked URL path, cookies & passwords intercepted by ISP."""

    def construct(self) -> None:
        dur = _target_duration(6.0)
        header = Text("HTTP · TCP PORT 80 · PLAINTEXT", font=FONT_MONO, weight="BOLD", font_size=24, color=CRIMSON)
        header.to_edge(UP, buff=0.38)

        browser = _node_card("BROWSER", "Client · 192.168.1.4", CYAN, width=3.1).move_to([0, 2.38, 0])
        isp = _isp_eye_badge(width=2.30).move_to([-2.42, 0.0, 0])
        server = _node_card("WEB SERVER", "TCP :80 (HTTP)", AMBER, width=3.1).move_to([0, -2.55, 0])

        wire_top = Line(browser.get_bottom(), [0, 0.0, 0], stroke_color=CRIMSON, stroke_width=4.0)
        wire_bot = Line([0, 0.0, 0], server.get_top(), stroke_color=CRIMSON, stroke_width=4.0)
        tap_line = DashedLine(isp.get_right(), [0, 0.0, 0], stroke_color=CRIMSON, stroke_width=3.2)

        # ISP Capture Log Card on the right (clean clearance from center wire)
        log_box = RoundedRectangle(
            corner_radius=0.18,
            width=2.85,
            height=2.35,
            fill_color="#1D0B14",
            fill_opacity=0.95,
            stroke_color=CRIMSON,
            stroke_width=2.6,
        ).move_to([2.28, 0.0, 0])
        log_hdr = _fit_text(Text("ISP WIRE CAPTURE", font=FONT_MONO, weight="BOLD", font_size=18, color=CRIMSON), 2.55)
        log_hdr.next_to(log_box.get_top(), DOWN, buff=0.18)

        self.play(
            FadeIn(header, shift=DOWN * 0.2),
            FadeIn(browser, scale=0.92),
            FadeIn(server, scale=0.92),
            Create(wire_top),
            Create(wire_bot),
            run_time=0.65,
        )
        self.play(FadeIn(isp, shift=RIGHT * 0.3), Create(tap_line), FadeIn(log_box), FadeIn(log_hdr), run_time=0.55)

        payloads = [
            ("GET /account/login", "#FDA4AF"),
            ("Cookie: sid=9f8a2c", AMBER),
            ("pass=S3cur3!2026", CRIMSON),
        ]
        log_lines = VGroup()
        path = Line(browser.get_bottom() + DOWN * 0.15, server.get_top() + UP * 0.15)
        step_time = max(0.85, (dur - 1.5) / len(payloads))

        for idx, (text_str, col) in enumerate(payloads):
            pkt = _packet_badge(text_str, col, width=1.62, height=0.44).move_to(path.get_start())
            scan_dot = Dot([0, 0, 0], color=CRIMSON, radius=0.14)
            captured = Text(f"> {text_str}", font=FONT_MONO, font_size=17, color=col)
            if captured.width > 2.55:
                captured.scale(2.55 / captured.width)
            captured.move_to(log_box.get_top() + DOWN * (0.68 + idx * 0.48))

            self.play(FadeIn(pkt, scale=0.8), run_time=0.16)
            self.play(
                MoveAlongPath(pkt, path, rate_func=rate_functions.ease_in_out_sine),
                FadeIn(scan_dot, scale=1.6),
                FadeIn(captured, shift=RIGHT * 0.25),
                run_time=step_time * 0.72,
            )
            log_lines.add(captured)
            self.play(FadeOut(pkt), FadeOut(scan_dot), run_time=0.15)

        self.play(Indicate(log_box, color=CRIMSON, scale_factor=1.04), run_time=0.4)
        self.pad_to_duration(dur)


class ManimTlsTunnel(BaseSquareScene):
    """Beat 04: HTTPS + TLS 1.3 locks payload inside authenticated AES-256-GCM tunnel."""

    def construct(self) -> None:
        dur = _target_duration(5.8)
        header = Text("HTTPS · TLS 1.3 · AEAD ENCRYPTED", font=FONT_MONO, weight="BOLD", font_size=24, color=EMERALD)
        header.to_edge(UP, buff=0.38)

        browser = _node_card("BROWSER", "X25519 Ephemeral Key", CYAN, width=3.2).move_to([0, 2.45, 0])
        server = _node_card("WEB SERVER", "TCP :443 · TLS 1.3", EMERALD, width=3.2).move_to([0, -2.55, 0])
        isp = _isp_eye_badge(width=2.25).move_to([-2.52, -0.05, 0])

        tunnel = RoundedRectangle(
            corner_radius=0.35,
            width=1.40,
            height=3.65,
            fill_color=EMERALD,
            fill_opacity=0.14,
            stroke_color=EMERALD,
            stroke_width=4.0,
        ).move_to([0, -0.05, 0])

        lock = _padlock_icon(EMERALD, scale=0.72).move_to([0, -0.05, 0])

        cipher_badge = RoundedRectangle(
            corner_radius=0.16,
            width=2.55,
            height=1.65,
            fill_color="#0A1F1A",
            fill_opacity=0.95,
            stroke_color=EMERALD,
            stroke_width=2.5,
        ).move_to([2.42, -0.05, 0])
        c_title = _fit_text(Text("AES-256-GCM", font=FONT_MONO, weight="BOLD", font_size=20, color=EMERALD), 2.25)
        c_sub1 = _fit_text(Text("0x8f3c...a91b", font=FONT_MONO, font_size=17, color=SLATE_LIGHT), 2.25)
        c_sub2 = _fit_text(Text("ISP SEES: NOISE", font=FONT_MONO, weight="BOLD", font_size=16, color="#6EE7B7"), 2.25)
        c_grp = VGroup(c_title, c_sub1, c_sub2).arrange(DOWN, buff=0.14).move_to(cipher_badge.get_center())

        self.play(FadeIn(header, shift=DOWN * 0.2), FadeIn(browser), FadeIn(server), FadeIn(isp), run_time=0.6)

        # Key exchange pulses meet in center
        k1 = Dot(browser.get_bottom(), color=CYAN, radius=0.14)
        k2 = Dot(server.get_top(), color=EMERALD, radius=0.14)
        self.play(k1.animate.move_to([0, -0.05, 0]), k2.animate.move_to([0, -0.05, 0]), run_time=0.55)
        self.play(FadeOut(k1), FadeOut(k2), Create(tunnel), GrowFromCenter(lock), run_time=0.65)

        # ISP probe bounces off emerald shield
        probe = Arrow(isp.get_right(), tunnel.get_left() + LEFT * 0.04, color=CRIMSON, stroke_width=4.5, buff=0.06)
        blocked = _fit_text(Text("BLOCKED", font=FONT_MONO, weight="BOLD", font_size=14, color=CRIMSON), 0.72).next_to(probe, UP, buff=0.12)
        self.play(Create(probe), FadeIn(blocked), FadeIn(cipher_badge), FadeIn(c_grp), run_time=0.65)

        # Encrypted packets glide safely down the armored conduit
        path = Line([0, 1.55, 0], [0, -1.65, 0])
        for hex_str in ["0x9e4a..f1c8", "0x3b7d..04e2", "0xc12f..88ab"]:
            pkt = _packet_badge(hex_str, EMERALD, width=1.30, height=0.42).move_to(path.get_start())
            self.play(MoveAlongPath(pkt, path, rate_func=rate_functions.linear), run_time=0.72)
            self.remove(pkt)

        self.play(Indicate(lock, color="#A7F3D0", scale_factor=1.18), run_time=0.45)
        self.pad_to_duration(dur)


class ManimDnsLeak(BaseSquareScene):
    """Beat 07: Leak #1 — Plaintext UDP Port 53 DNS lookup before TLS begins."""

    def construct(self) -> None:
        dur = _target_duration(6.4)
        header = Text("LEAK 1 · PLAINTEXT DNS (UDP :53)", font=FONT_MONO, weight="BOLD", font_size=24, color=AMBER)
        header.to_edge(UP, buff=0.38)

        phase_pill = RoundedRectangle(
            corner_radius=0.22,
            width=4.5,
            height=0.52,
            fill_color="#2A1C08",
            fill_opacity=0.95,
            stroke_color=AMBER,
            stroke_width=2.2,
        ).move_to([0, 2.75, 0])
        phase_txt = Text("PHASE 0: BEFORE TLS EVEN STARTS", font=FONT_MONO, weight="BOLD", font_size=18, color=AMBER)
        phase_txt.move_to(phase_pill.get_center())

        browser = _node_card("BROWSER", "Needs IP Address", CYAN, width=2.75).move_to([-2.15, 0.75, 0])
        isp_dns = _node_card("ISP DNS", "UDP Port 53", AMBER, width=2.75).move_to([2.15, 0.75, 0])

        q_arrow = Arrow(browser.get_right(), isp_dns.get_left(), color=AMBER, stroke_width=4.5, buff=0.14).shift(UP * 0.25)
        r_arrow = Arrow(isp_dns.get_left(), browser.get_right(), color=CYAN, stroke_width=4.0, buff=0.14).shift(DOWN * 0.25)

        pkt_q = _packet_badge("A? bank-login.com", AMBER, width=3.15, height=0.52).next_to(q_arrow, UP, buff=0.18)
        pkt_r = _packet_badge("93.184.216.34", CYAN, width=2.65, height=0.48).next_to(r_arrow, DOWN, buff=0.18)

        # Exposed ISP Log Panel at bottom
        isp_panel = RoundedRectangle(
            corner_radius=0.20,
            width=6.9,
            height=2.15,
            fill_color="#1D0C14",
            fill_opacity=0.96,
            stroke_color=CRIMSON,
            stroke_width=3.0,
        ).move_to([0, -2.0, 0])
        p_hdr = _fit_text(Text("ISP DNS LOG · CLEARTEXT RECORDED", font=FONT_MONO, weight="BOLD", font_size=19, color=CRIMSON), 6.3)
        p_hdr.next_to(isp_panel.get_top(), DOWN, buff=0.22)
        p_l1 = _fit_text(Text("17:42:01  SRC=192.168.1.4  PROTO=UDP/53", font=FONT_MONO, font_size=17, color=SLATE_MUTED), 6.3)
        p_l2 = _fit_text(Text("QUERY:    bank-login.com   [UNENCRYPTED]", font=FONT_MONO, weight="BOLD", font_size=19, color=AMBER), 6.3)
        p_l3 = _fit_text(Text("ANSWER:   93.184.216.34    TTL=300", font=FONT_MONO, font_size=17, color=SLATE_LIGHT), 6.3)
        p_body = VGroup(p_l1, p_l2, p_l3).arrange(DOWN, aligned_edge=LEFT, buff=0.16).next_to(p_hdr, DOWN, buff=0.22)

        self.play(FadeIn(header), FadeIn(phase_pill), FadeIn(phase_txt), run_time=0.55)
        self.play(FadeIn(browser, shift=RIGHT * 0.2), FadeIn(isp_dns, shift=LEFT * 0.2), run_time=0.5)
        self.play(Create(q_arrow), FadeIn(pkt_q, scale=0.88), run_time=0.7)

        # Broadcast wave rings from ISP DNS
        ring1 = Circle(radius=0.4, stroke_color=AMBER, stroke_width=3.0).move_to(isp_dns.get_center())
        self.play(ring1.animate.scale(3.6).set_stroke(opacity=0.0), run_time=0.65)
        self.remove(ring1)

        self.play(Create(r_arrow), FadeIn(pkt_r, scale=0.88), run_time=0.65)
        self.play(FadeIn(isp_panel, shift=UP * 0.25), FadeIn(p_hdr), run_time=0.5)
        self.play(Write(p_l1), run_time=0.45)
        self.play(Write(p_l2), run_time=0.6)
        self.play(Write(p_l3), run_time=0.45)
        self.play(Indicate(p_l2, color=CRIMSON, scale_factor=1.06), run_time=0.5)
        self.pad_to_duration(dur)


class ManimSniLeak(BaseSquareScene):
    """Beat 08: Leak #2 — Unencrypted TLS ClientHello packet exposing SNI extension."""

    def construct(self) -> None:
        dur = _target_duration(5.8)
        header = Text("LEAK 2 · UNENCRYPTED TLS CLIENTHELLO", font=FONT_MONO, weight="BOLD", font_size=23, color=CRIMSON)
        header.to_edge(UP, buff=0.38)

        # Exploded Packet Blueprint
        frame_box = RoundedRectangle(
            corner_radius=0.24,
            width=7.0,
            height=4.45,
            fill_color=SURFACE_HEX,
            fill_opacity=0.96,
            stroke_color=BORDER_HEX,
            stroke_width=3.0,
        ).move_to([0, 0.35, 0])

        pkt_title = Text("TLS 1.3 HANDSHAKE · PACKET #1 (CLEARTEXT)", font=FONT_MONO, weight="BOLD", font_size=19, color=CYAN)
        pkt_title.next_to(frame_box.get_top(), DOWN, buff=0.24)

        rows_data = [
            ("TCP Header", "SRC:51942 -> DST:443", SLATE_MUTED, False),
            ("TLS Version", "0x0303 (TLS 1.3 compat)", SLATE_MUTED, False),
            ("Cipher Suites", "AES_256_GCM · CHACHA20", CYAN, False),
            ("Key Share", "X25519 Public Nonce", EMERALD, False),
            ("EXT: SNI (0x0000)", "bank-login.com  [ASCII]", CRIMSON, True),
        ]

        row_mobs = VGroup()
        sni_row = None
        for idx, (k, v, col, is_sni) in enumerate(rows_data):
            rb = RoundedRectangle(
                corner_radius=0.12,
                width=6.35,
                height=0.62,
                fill_color="#2A0E19" if is_sni else SURFACE_ALT,
                fill_opacity=0.98,
                stroke_color=CRIMSON if is_sni else BORDER_HEX,
                stroke_width=3.4 if is_sni else 1.8,
            )
            tk = Text(k, font=FONT_MONO, weight="BOLD", font_size=18, color=col)
            tv = Text(v, font=FONT_MONO, weight="BOLD" if is_sni else "NORMAL", font_size=18, color=SLATE_LIGHT if not is_sni else "#FFE4E6")
            tk.move_to(rb.get_left() + RIGHT * (tk.width / 2 + 0.25))
            tv.move_to(rb.get_right() + LEFT * (tv.width / 2 + 0.25))
            grp = VGroup(rb, tk, tv)
            grp.move_to(frame_box.get_top() + DOWN * (0.95 + idx * 0.74))
            row_mobs.add(grp)
            if is_sni:
                sni_row = grp

        warn_pill = RoundedRectangle(
            corner_radius=0.20,
            width=6.6,
            height=0.88,
            fill_color="#290D17",
            fill_opacity=0.96,
            stroke_color=CRIMSON,
            stroke_width=3.0,
        ).move_to([0, -2.75, 0])
        warn_txt = _fit_text(Text("NO KEYS YET -> HOSTNAME VISIBLE TO EVERY HOP", font=FONT_MONO, weight="BOLD", font_size=18, color="#FDA4AF"), 6.1)
        warn_txt.move_to(warn_pill.get_center())

        self.play(FadeIn(header), FadeIn(frame_box), FadeIn(pkt_title), run_time=0.6)
        for row in row_mobs[:-1]:
            self.play(FadeIn(row, shift=RIGHT * 0.2), run_time=0.35)

        # Dramatic highlight on the SNI row
        assert sni_row is not None
        self.play(FadeIn(sni_row, scale=1.08), run_time=0.55)
        hl = SurroundingRectangle(sni_row, color=CRIMSON, buff=0.07, stroke_width=4.0, corner_radius=0.14)
        self.play(Create(hl), FadeIn(warn_pill, shift=UP * 0.2), FadeIn(warn_txt), run_time=0.65)
        self.play(Indicate(sni_row, color="#FB7185", scale_factor=1.05), run_time=0.55)
        self.pad_to_duration(dur)


class ManimDohFix(BaseSquareScene):
    """Beat 12: Upgrade 1 — DNS over HTTPS (DoH) closes the Port 53 lookup leak."""

    def construct(self) -> None:
        dur = _target_duration(5.2)
        header = Text("UPGRADE 1 · DNS OVER HTTPS (DoH)", font=FONT_MONO, weight="BOLD", font_size=24, color=EMERALD)
        header.to_edge(UP, buff=0.38)

        browser = _node_card("BROWSER", "DoH Enabled", CYAN, width=2.45).move_to([-2.42, 1.3, 0])
        resolver = _node_card("DoH RESOLVER", "1.1.1.1 · :443", EMERALD, width=2.50).move_to([2.40, 1.3, 0])
        router = _isp_eye_badge(width=2.65).move_to([0, -1.95, 0])

        # Old plaintext DNS line gets crossed out and replaced by encrypted tunnel
        old_line = DashedLine(browser.get_right(), resolver.get_left(), stroke_color=CRIMSON, stroke_width=4.0)
        old_lbl = _fit_text(Text("UDP :53 PLAINTEXT", font=FONT_MONO, weight="BOLD", font_size=17, color=CRIMSON), 2.1).next_to(old_line, UP, buff=0.18)

        doh_tunnel = RoundedRectangle(
            corner_radius=0.26,
            width=1.65,
            height=0.86,
            fill_color=EMERALD,
            fill_opacity=0.20,
            stroke_color=EMERALD,
            stroke_width=3.6,
        ).move_to([0, 1.3, 0])
        doh_lbl = Text("HTTPS :443", font=FONT_MONO, weight="BOLD", font_size=18, color=EMERALD).next_to(doh_tunnel, UP, buff=0.18)
        lock = _padlock_icon(EMERALD, scale=0.55).move_to(doh_tunnel.get_center())

        blind_line = DashedLine(router.get_top(), doh_tunnel.get_bottom(), stroke_color=SLATE_MUTED, stroke_width=2.5)
        blind_badge = _packet_badge("DNS QUERY: ENCRYPTED", EMERALD, width=3.65, height=0.55).move_to([0, -0.35, 0])

        self.play(FadeIn(header), FadeIn(browser), FadeIn(resolver), FadeIn(router), run_time=0.55)
        self.play(Create(old_line), FadeIn(old_lbl), run_time=0.5)
        self.play(
            ReplacementTransform(old_line, doh_tunnel),
            ReplacementTransform(old_lbl, doh_lbl),
            GrowFromCenter(lock),
            run_time=0.75,
        )
        self.play(Create(blind_line), FadeIn(blind_badge, scale=0.9), run_time=0.55)

        # Animated encrypted DNS dot flowing through tunnel
        dot = Dot(browser.get_right(), color="#6EE7B7", radius=0.13)
        self.play(dot.animate.move_to(resolver.get_left()), run_time=0.65)
        self.play(dot.animate.move_to(browser.get_right()), run_time=0.55)
        self.play(FadeOut(dot), Indicate(doh_tunnel, color="#A7F3D0", scale_factor=1.08), run_time=0.45)
        self.pad_to_duration(dur)


class ManimEchFix(BaseSquareScene):
    """Beat 13: Upgrade 2 — TLS 1.3 Encrypted Client Hello (ECH) seals the real SNI."""

    def construct(self) -> None:
        dur = _target_duration(6.6)
        header = Text("UPGRADE 2 · TLS 1.3 + ECH (RFC 9460)", font=FONT_MONO, weight="BOLD", font_size=23, color=VIOLET)
        header.to_edge(UP, buff=0.38)

        # Step 1: DNS HTTPS RR provides ECH Public Key
        key_card = RoundedRectangle(
            corner_radius=0.16,
            width=6.6,
            height=0.82,
            fill_color="#1A1333",
            fill_opacity=0.96,
            stroke_color=VIOLET,
            stroke_width=2.8,
        ).move_to([0, 2.35, 0])
        key_txt = _fit_text(Text("DoH HTTPS RR -> ECHConfig Public Key (HPKE)", font=FONT_MONO, weight="BOLD", font_size=18, color="#DDD6FE"), 6.1)
        key_txt.move_to(key_card.get_center())

        # Step 2: Nested Envelope — Outer ClientHello vs Sealed Inner ClientHello
        outer_box = RoundedRectangle(
            corner_radius=0.26,
            width=6.8,
            height=3.65,
            fill_color="#0F172A",
            fill_opacity=0.95,
            stroke_color=CYAN,
            stroke_width=3.2,
        ).move_to([0, -0.45, 0])
        outer_hdr = _fit_text(Text("ClientHelloOuter  (Visible to ISP)", font=FONT_MONO, weight="BOLD", font_size=19, color=CYAN), 6.2)
        outer_hdr.next_to(outer_box.get_top(), DOWN, buff=0.22)
        outer_sni = _fit_text(Text("outer_sni: cloudflare-ech.com  (Generic CDN)", font=FONT_MONO, font_size=17, color=SLATE_MUTED), 6.2)
        outer_sni.next_to(outer_hdr, DOWN, buff=0.16)

        # Inner Vault
        inner_box = RoundedRectangle(
            corner_radius=0.20,
            width=5.85,
            height=1.78,
            fill_color="#0B221D",
            fill_opacity=0.98,
            stroke_color=EMERALD,
            stroke_width=3.6,
        ).move_to([0, -1.12, 0])

        real_sni = _fit_text(Text("inner_sni: bank-login.com", font=FONT_MONO, weight="BOLD", font_size=22, color=AMBER), 4.4)
        real_sni.move_to(inner_box.get_center() + UP * 0.25 + LEFT * 0.35)
        sealed_lbl = _fit_text(Text("HPKE ENCRYPTED · ONLY EDGE SERVER CAN UNLOCK", font=FONT_MONO, weight="BOLD", font_size=15, color=EMERALD), 5.3)
        sealed_lbl.move_to(inner_box.get_center() + DOWN * 0.40)

        lock = _padlock_icon(EMERALD, scale=0.60).move_to(inner_box.get_right() + LEFT * 0.62 + UP * 0.20)
        key_arrow = Arrow(key_card.get_bottom(), outer_box.get_top(), color=VIOLET, stroke_width=3.5, buff=0.08)

        self.play(FadeIn(header), FadeIn(key_card, shift=DOWN * 0.2), FadeIn(key_txt), run_time=0.65)
        self.play(Create(outer_box), FadeIn(outer_hdr), FadeIn(outer_sni), run_time=0.75)
        self.play(Create(key_arrow), FadeIn(inner_box, scale=0.9), FadeIn(real_sni), run_time=0.75)

        # Encrypt transformation: real_sni turns emerald ciphertext + padlock snaps shut
        cipher_sni = _fit_text(Text("ech_payload: 0x7a9f...4d2e [SEALED]", font=FONT_MONO, weight="BOLD", font_size=19, color="#6EE7B7"), 4.4)
        cipher_sni.move_to(real_sni.get_center())

        self.play(
            ReplacementTransform(real_sni, cipher_sni),
            GrowFromCenter(lock),
            FadeIn(sealed_lbl),
            run_time=0.95,
        )
        self.play(Indicate(inner_box, color=EMERALD, scale_factor=1.04), run_time=0.55)
        self.pad_to_duration(dur)
