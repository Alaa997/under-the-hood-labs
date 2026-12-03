"""EP-01: MCP (Model Context Protocol) vs. Traditional APIs — 60 FPS Manim Broadcast Engine."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from manim import (
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    Create,
    DashedLine,
    FadeIn,
    FadeOut,
    Flash,
    GrowFromCenter,
    Indicate,
    Line,
    MathTex,
    MoveAlongPath,
    RegularPolygon,
    ReplacementTransform,
    RoundedRectangle,
    ShowPassingFlash,
    Text,
    VGroup,
    Write,
    rate_functions,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from engines.manim_lib import (
    COLORS,
    SAFE_CANVAS_CENTER,
    DataPacket,
    EdgeBeam,
    MetricCounter,
    StudioScene,
    TechNode,
    TimelineSync,
)

EP_DIR = Path(__file__).resolve().parent
TIMESTAMPS_PATH = EP_DIR / "timestamps.json"


class Ep01McpVsApisScene(StudioScene):
    """Frame-accurate 1080x1920 @ 60 FPS vector architecture animation for EP-01."""

    def _safe_wait_until(self, target_sec: float, ambient_mobs: list | None = None) -> None:
        """Advance scene cleanly to target_sec (continuous 60FPS micro-motion runs on backdrop + captions)."""
        cur = float(self.renderer.time)
        delta = target_sec - cur
        if delta > 0.03:
            self.wait(delta)

    def construct(self) -> None:
        sync = TimelineSync(TIMESTAMPS_PATH)
        total_dur = max(65.0, sync.duration_sec if sync.duration_sec > 10 else 74.0)

        # Resolve exact millisecond word anchors from timestamps.json
        t_mcp_1 = sync.word_start("MCP", 1, default=2.6)
        t_think = sync.word_start("Think", 1, default=4.8)
        t_twenty = sync.word_start("twenty", 1, default=9.2)
        t_hundred = sync.word_start("hundred", 1, default=13.0)
        t_breaks = sync.word_start("breaks", 1, default=15.6)
        t_enter = sync.word_start("Enter", 1, default=17.5)
        t_plus = sync.word_start("plus", 1, default=23.5)
        t_jsonrpc = sync.word_start("JSON-RPC", 1, default=27.2)
        t_wire = sync.word_start("wire", 1, default=31.0)
        t_list = sync.word_start("list", 1, default=34.5)
        t_schemas = sync.word_start("schemas", 1, default=38.0)
        t_next = sync.word_start("Next", 1, default=43.5)
        t_call = sync.word_start("call", 1, default=46.8)
        t_postgres = sync.word_start("Postgres", 1, default=50.5)
        t_github = sync.word_start("GitHub", 1, default=51.8)
        t_filesystem = sync.word_start("filesystem", 1, default=53.4)
        t_structured = sync.word_start("structured", 1, default=55.5)
        t_and_no = sync.word_start("REST", 1, default=58.2)
        t_one = sync.word_start("standard", 1, default=65.5)
        t_infinite = sync.word_start("infinite", 1, default=67.5)

        # Header micro-tag inside top safe zone
        header_pill_txt = Text("ARCHITECTURE // MCP vs. APIs", font="JetBrains Mono", weight="BOLD", font_size=16, color=COLORS["accent_primary_cyan"])
        header_pill_bg = RoundedRectangle(
            width=header_pill_txt.width + 0.45,
            height=0.42,
            corner_radius=0.21,
            fill_color=COLORS["surface_elevated"],
            fill_opacity=0.92,
            stroke_color=COLORS["accent_primary_cyan"],
            stroke_width=1.4,
        )
        header_pill = VGroup(header_pill_bg, header_pill_txt).move_to(self.safe_point(0.0, 0.94))
        self.add(header_pill)

        # =====================================================================
        # BEAT 1: CHAOTIC N x M CRIMSON SPAGHETTI -> GLOWING CYAN MCP HUB SLAM
        # =====================================================================
        llm_names = ["Claude", "GPT", "Gemini", "Cursor", "VS Code", "Agent"]
        tool_names = ["Postgres", "GitHub", "Slack", "Files", "Stripe", "Linear"]

        top_nodes = VGroup()
        bot_nodes = VGroup()
        x_coords = np.linspace(-0.84, 0.84, 6)
        for i, name in enumerate(llm_names):
            n = TechNode(name, accent_color=COLORS["accent_error_crimson"], width=1.06, height=0.62, corner_radius=0.1)
            n.move_to(self.safe_point(x_coords[i], 0.62))
            top_nodes.add(n)

        for i, name in enumerate(tool_names):
            n = TechNode(name, accent_color=COLORS["accent_error_crimson"], width=1.06, height=0.62, corner_radius=0.1)
            n.move_to(self.safe_point(x_coords[i], -0.42))
            bot_nodes.add(n)

        spaghetti_edges = VGroup()
        for tn in top_nodes:
            for bn in bot_nodes:
                edge = Line(
                    tn.get_bottom(),
                    bn.get_top(),
                    stroke_color=COLORS["accent_error_crimson"],
                    stroke_width=1.6,
                    stroke_opacity=0.58,
                )
                spaghetti_edges.add(edge)

        err_badge_1 = TechNode("401 ERROR", accent_color=COLORS["accent_error_crimson"], width=1.95, height=0.56, mono_title=True).move_to(self.safe_point(-0.46, 0.14))
        err_badge_2 = TechNode("SCHEMA BROKEN", accent_color=COLORS["accent_error_crimson"], width=2.4, height=0.56, mono_title=True).move_to(self.safe_point(0.38, -0.04))

        # Frame 0 immediate visual impact (zero dead start)
        self.add(spaghetti_edges, top_nodes, bot_nodes)
        self.play(
            FadeIn(err_badge_1, scale=1.18),
            FadeIn(err_badge_2, scale=1.18),
            ShowPassingFlash(spaghetti_edges.copy().set_stroke(color="#FF8888", width=3.0), time_width=0.45),
            run_time=min(1.0, max(0.4, t_mcp_1 - 0.8)),
        )
        self._safe_wait_until(max(float(self.renderer.time) + 0.05, t_mcp_1 - 0.12), [err_badge_1])

        # MCP Hexagonal USB-C Hub slams into center frame on "MCP"
        hex_outer = RegularPolygon(n=6, radius=1.22, fill_color=COLORS["accent_primary_cyan"], fill_opacity=0.14, stroke_color=COLORS["accent_primary_cyan"], stroke_width=2.0, stroke_opacity=0.45)
        hex_core = RegularPolygon(n=6, radius=0.98, fill_color=COLORS["surface_elevated"], fill_opacity=0.98, stroke_color=COLORS["accent_primary_cyan"], stroke_width=4.0)
        hub_title = Text("MCP", font="Space Grotesk", weight="BOLD", font_size=38, color=COLORS["accent_primary_cyan"])
        hub_sub = Text("STANDARD HUB", font="JetBrains Mono", weight="BOLD", font_size=13, color=COLORS["text_primary"]).next_to(hub_title, DOWN, buff=0.06)
        mcp_hub = VGroup(hex_outer, hex_core, VGroup(hub_title, hub_sub).move_to(hex_core.get_center())).move_to(self.safe_point(0.0, 0.10))

        self.play(
            FadeOut(err_badge_1, scale=0.8),
            FadeOut(err_badge_2, scale=0.8),
            GrowFromCenter(mcp_hub, rate_func=rate_functions.ease_out_back),
            Flash(mcp_hub.get_center(), color=COLORS["accent_primary_cyan"], line_length=0.55, num_lines=14),
            self.camera.frame.animate.scale(0.95),
            run_time=0.55,
        )
        self.play(self.camera.frame.animate.scale(1.0 / 0.95), run_time=0.35)

        # =====================================================================
        # BEAT 2: AGITATION — N x M COMPLEXITY EXPLOSION COUNTER
        # =====================================================================
        self._safe_wait_until(t_think, [mcp_hub])

        nxm_eq = MathTex(r"N \times M", color=COLORS["accent_error_crimson"]).scale(1.15).move_to(self.safe_point(-0.56, -0.78))
        wrapper_counter = MetricCounter(
            label="Custom API Wrappers",
            initial_value=4,
            decimals=0,
            accent_color=COLORS["accent_warning_amber"],
            width=3.15,
        ).move_to(self.safe_point(0.42, -0.78))

        self.play(
            mcp_hub.animate.set_opacity(0.28).scale(0.72),
            Write(nxm_eq),
            FadeIn(wrapper_counter, shift=UP * 0.25),
            run_time=0.65,
        )

        # Tick 4 x 5 = 20 on "twenty"
        self._safe_wait_until(max(float(self.renderer.time) + 0.05, t_twenty - 0.3), [nxm_eq])
        eq_4x5 = MathTex(r"4 \times 5 = 20", color=COLORS["accent_warning_amber"]).scale(0.88).move_to(nxm_eq.get_center())
        self.play(
            ReplacementTransform(nxm_eq, eq_4x5),
            wrapper_counter.tracker.animate.set_value(20),
            ShowPassingFlash(spaghetti_edges.copy().set_stroke(color=COLORS["accent_warning_amber"], width=2.8), time_width=0.5),
            run_time=0.9,
        )

        # Tick 10 x 10 = 100 on "hundred"
        self._safe_wait_until(max(float(self.renderer.time) + 0.05, t_hundred - 0.3), [eq_4x5])
        eq_10x10 = MathTex(r"10 \times 10 = 100", color=COLORS["accent_error_crimson"]).scale(0.78).move_to(eq_4x5.get_center())
        wrapper_counter.bg.set_stroke(COLORS["accent_error_crimson"], width=2.5)
        self.play(
            ReplacementTransform(eq_4x5, eq_10x10),
            wrapper_counter.tracker.animate.set_value(100),
            spaghetti_edges.animate.set_stroke(color=COLORS["accent_error_crimson"], width=2.4, opacity=0.85),
            run_time=0.95,
        )

        # Cascade schema breakage on "breaks"
        self._safe_wait_until(max(float(self.renderer.time) + 0.05, t_breaks - 0.2), [eq_10x10])
        break_stamp = TechNode("SCHEMA DRIFT // 50% DOWN", accent_color=COLORS["accent_error_crimson"], width=5.6, height=0.68, mono_title=True).move_to(self.safe_point(0.0, 0.10))
        self.play(
            FadeIn(break_stamp, scale=1.15),
            Indicate(top_nodes, color=COLORS["accent_error_crimson"], scale_factor=1.06),
            Indicate(bot_nodes, color=COLORS["accent_error_crimson"], scale_factor=1.06),
            run_time=0.75,
        )

        # =====================================================================
        # BEAT 3A: MAGNETIC VAPORIZE -> CLEAN O(N + M) MCP PROTOCOL ARCHITECTURE
        # =====================================================================
        self._safe_wait_until(max(float(self.renderer.time) + 0.05, t_enter - 0.15))
        hex_outer.clear_updaters()

        # Build clean N + M topology
        hosts = VGroup(
            TechNode("Claude", subtitle="MCP Client", accent_color=COLORS["accent_primary_cyan"], width=1.95, height=0.84),
            TechNode("Cursor IDE", subtitle="MCP Client", accent_color=COLORS["accent_primary_cyan"], width=1.95, height=0.84),
            TechNode("Custom Agent", subtitle="MCP Client", accent_color=COLORS["accent_primary_cyan"], width=1.95, height=0.84),
        ).arrange(RIGHT, buff=0.28).move_to(self.safe_point(0.0, 0.62))

        bus_box = TechNode(
            "MCP PROTOCOL BUS",
            subtitle="JSON-RPC 2.0  ·  USB-C FOR AI",
            accent_color=COLORS["accent_primary_cyan"],
            width=6.4,
            height=0.92,
            badge="OPEN STD",
        ).move_to(self.safe_point(0.0, 0.14))

        servers = VGroup(
            TechNode("Postgres", subtitle="MCP Server", accent_color=COLORS["accent_success_emerald"], width=1.52, height=0.82),
            TechNode("GitHub", subtitle="MCP Server", accent_color=COLORS["accent_success_emerald"], width=1.52, height=0.82),
            TechNode("Slack", subtitle="MCP Server", accent_color=COLORS["accent_success_emerald"], width=1.52, height=0.82),
            TechNode("Filesystem", subtitle="MCP Server", accent_color=COLORS["accent_success_emerald"], width=1.52, height=0.82),
        ).arrange(RIGHT, buff=0.16).move_to(self.safe_point(0.0, -0.34))

        top_beams = VGroup(*[
            EdgeBeam(h.get_bottom(), np.array([h.get_center()[0], bus_box.get_top()[1], 0.0]), color=COLORS["accent_primary_cyan"], stroke_width=2.8)
            for h in hosts
        ])
        bot_beams = VGroup(*[
            EdgeBeam(np.array([s.get_center()[0], bus_box.get_bottom()[1], 0.0]), s.get_top(), color=COLORS["accent_success_emerald"], stroke_width=2.8)
            for s in servers
        ])

        self.play(
            FadeOut(spaghetti_edges, run_time=0.45),
            FadeOut(top_nodes, shift=UP * 0.3),
            FadeOut(bot_nodes, shift=DOWN * 0.3),
            FadeOut(break_stamp, scale=0.7),
            FadeOut(mcp_hub, scale=1.4),
            FadeOut(wrapper_counter, shift=DOWN * 0.25),
            run_time=0.65,
        )
        self.play(
            GrowFromCenter(bus_box, rate_func=rate_functions.ease_out_back),
            FadeIn(hosts, shift=DOWN * 0.25),
            FadeIn(servers, shift=UP * 0.25),
            run_time=0.75,
        )
        self.play(Create(top_beams), Create(bot_beams), run_time=0.65)

        # Morph complexity math to O(N + M) on "plus"
        self._safe_wait_until(max(float(self.renderer.time) + 0.05, t_plus - 0.35), [bus_box])
        n_plus_m = MathTex(r"O(N \times M)\;\longrightarrow\;O(N + M)", color=COLORS["accent_success_emerald"]).scale(1.05).move_to(self.safe_point(0.0, -0.78))
        self.play(
            ReplacementTransform(eq_10x10, n_plus_m),
            Flash(n_plus_m.get_center(), color=COLORS["accent_success_emerald"], line_length=0.35),
            run_time=0.75,
        )

        # Stream JSON-RPC packets across clean beams on "JSON-RPC"
        self._safe_wait_until(max(float(self.renderer.time) + 0.05, t_jsonrpc - 0.15), [bus_box])
        pkts_1 = [DataPacket(color=COLORS["accent_primary_cyan"], radius=0.09) for _ in range(3)]
        pkts_2 = [DataPacket(color=COLORS["accent_success_emerald"], radius=0.09) for _ in range(4)]
        self.play(
            *[top_beams[i].packet_animation(pkts_1[i], run_time=0.75) for i in range(3)],
            *[bot_beams[i].packet_animation(pkts_2[i], run_time=0.75) for i in range(4)],
        )
        self.play(*[FadeOut(p) for p in (*pkts_1, *pkts_2)], run_time=0.2)

        # =====================================================================
        # BEAT 3B: TOOLS/LIST DYNAMIC DISCOVERY (SHIFT GRAPH UP FOR REMOTION JSON)
        # =====================================================================
        self._safe_wait_until(max(float(self.renderer.time) + 0.05, t_wire - 0.3), [bus_box])
        arch_group = VGroup(hosts, top_beams, bus_box, bot_beams, servers)
        self.play(
            FadeOut(n_plus_m, shift=DOWN * 0.2),
            arch_group.animate.scale(0.78).move_to(self.safe_point(0.0, 0.34)),
            run_time=0.75,
            rate_func=rate_functions.ease_out_expo,
        )

        # Recompute crisp endpoints after shift/scale for exact packet flight
        # On "list": fire tools/list discovery packet from Cursor -> Bus -> Postgres & GitHub
        print(f"[EP01] Entering Beat 3B tools/list t={self.renderer.time:.2f}s (target={t_list:.2f}s)", flush=True)
        self._safe_wait_until(max(float(self.renderer.time) + 0.05, t_list - 0.15), [bus_box])
        req_line_1 = Line(hosts[1].get_bottom(), np.array([hosts[1].get_center()[0], bus_box.get_top()[1], 0.0]))
        req_line_2 = Line(np.array([servers[0].get_center()[0], bus_box.get_bottom()[1], 0.0]), servers[0].get_top())
        req_line_3 = Line(np.array([servers[1].get_center()[0], bus_box.get_bottom()[1], 0.0]), servers[1].get_top())
        pkt_list = DataPacket(color=COLORS["accent_warning_amber"], radius=0.10, label="tools/list")
        self.play(MoveAlongPath(pkt_list, req_line_1), Indicate(hosts[1], color=COLORS["accent_warning_amber"]), run_time=0.65)
        self.remove(pkt_list)
        pkt_l_a = DataPacket(color=COLORS["accent_primary_cyan"], radius=0.09)
        pkt_l_b = DataPacket(color=COLORS["accent_primary_cyan"], radius=0.09)
        self.play(
            MoveAlongPath(pkt_l_a, req_line_2),
            MoveAlongPath(pkt_l_b, req_line_3),
            run_time=0.6,
        )
        self.remove(pkt_l_a, pkt_l_b)

        # On "schemas": emerald schema responses bounce upward to AI Host
        print(f"[EP01] Entering schemas t={self.renderer.time:.2f}s (target={t_schemas:.2f}s)", flush=True)
        self._safe_wait_until(max(float(self.renderer.time) + 0.05, t_schemas - 0.15), [servers[0], servers[1]])
        ret_a = Line(servers[0].get_top(), np.array([servers[0].get_center()[0], bus_box.get_bottom()[1], 0.0]))
        ret_b = Line(servers[1].get_top(), np.array([servers[1].get_center()[0], bus_box.get_bottom()[1], 0.0]))
        ret_up = Line(np.array([hosts[1].get_center()[0], bus_box.get_top()[1], 0.0]), hosts[1].get_bottom())
        p_s1 = DataPacket(color=COLORS["accent_success_emerald"], radius=0.09)
        p_s2 = DataPacket(color=COLORS["accent_success_emerald"], radius=0.09)
        self.play(
            Indicate(servers[0], color=COLORS["accent_success_emerald"]),
            Indicate(servers[1], color=COLORS["accent_success_emerald"]),
            MoveAlongPath(p_s1, ret_a),
            MoveAlongPath(p_s2, ret_b),
            run_time=0.65,
        )
        self.remove(p_s1, p_s2)
        p_up = DataPacket(color=COLORS["accent_success_emerald"], radius=0.10, label="JSON Schema")
        self.play(MoveAlongPath(p_up, ret_up), run_time=0.65)
        self.remove(p_up)
        self.play(Flash(hosts[1].get_center(), color=COLORS["accent_success_emerald"], line_length=0.3), run_time=0.35)

        # =====================================================================
        # BEAT 3C: TOOLS/CALL VALIDATED EXECUTION ACROSS POSTGRES, GITHUB, FILESYSTEM
        # =====================================================================
        print(f"[EP01] Entering Beat 3C tools/call t={self.renderer.time:.2f}s (target={t_call:.2f}s)", flush=True)
        self._safe_wait_until(max(float(self.renderer.time) + 0.05, t_call - 0.15), [hosts[0]])
        c_down = Line(hosts[0].get_bottom(), np.array([hosts[0].get_center()[0], bus_box.get_top()[1], 0.0]))
        p_call = DataPacket(color=COLORS["accent_warning_amber"], radius=0.10, label="tools/call")
        self.play(Indicate(hosts[0], color=COLORS["accent_warning_amber"]), MoveAlongPath(p_call, c_down), run_time=0.65)
        self.remove(p_call)
        self.play(Indicate(bus_box, color=COLORS["accent_primary_cyan"], scale_factor=1.03), run_time=0.3)

        # Sequential tool hits synchronized to "Postgres", "GitHub", "filesystem"
        for idx, t_word in [(0, t_postgres), (1, t_github), (3, t_filesystem)]:
            self._safe_wait_until(max(float(self.renderer.time) + 0.05, t_word - 0.1), [bus_box])
            target_srv = servers[idx]
            path_srv = Line(np.array([target_srv.get_center()[0], bus_box.get_bottom()[1], 0.0]), target_srv.get_top())
            pk = DataPacket(color=COLORS["accent_primary_cyan"], radius=0.09)
            self.play(MoveAlongPath(pk, path_srv), Indicate(target_srv, color=COLORS["accent_primary_cyan"], scale_factor=1.08), run_time=0.45)
            self.remove(pk)

        # On "structured": clean emerald payload returns to Claude
        print(f"[EP01] Entering structured t={self.renderer.time:.2f}s (target={t_structured:.2f}s)", flush=True)
        self._safe_wait_until(max(float(self.renderer.time) + 0.05, t_structured - 0.15), [servers[0]])
        p_res = DataPacket(color=COLORS["accent_success_emerald"], radius=0.10, label="200 OK")
        r_srv = Line(servers[0].get_top(), np.array([servers[0].get_center()[0], bus_box.get_bottom()[1], 0.0]))
        r_host = Line(np.array([hosts[0].get_center()[0], bus_box.get_top()[1], 0.0]), hosts[0].get_bottom())
        self.play(MoveAlongPath(p_res, r_srv), run_time=0.45)
        self.play(MoveAlongPath(p_res, r_host), run_time=0.45)
        self.remove(p_res)
        self.play(Flash(hosts[0].get_center(), color=COLORS["accent_success_emerald"], line_length=0.35), run_time=0.35)

        # =====================================================================
        # BEAT 3D: SENIOR-ENGINEER NUANCE — UNDERLYING REST / SQL BACKENDS STAY
        # =====================================================================
        print(f"[EP01] Entering Beat 3D REST/SQL nuance t={self.renderer.time:.2f}s (target={t_and_no:.2f}s)", flush=True)
        self._safe_wait_until(max(float(self.renderer.time) + 0.05, t_and_no - 0.35), [bus_box])
        backend_layer = VGroup(
            TechNode("SQL Engine", accent_color=COLORS["accent_warning_amber"], width=1.95, height=0.64, mono_title=True),
            TechNode("REST / GraphQL", accent_color=COLORS["accent_warning_amber"], width=2.15, height=0.64, mono_title=True),
            TechNode("OS Syscalls", accent_color=COLORS["accent_warning_amber"], width=1.95, height=0.64, mono_title=True),
        ).arrange(RIGHT, buff=0.22).move_to(self.safe_point(0.0, -0.32))

        backend_links = VGroup(
            DashedLine(servers[0].get_bottom(), backend_layer[0].get_top(), stroke_color=COLORS["accent_warning_amber"], stroke_width=2.2),
            DashedLine(servers[1].get_bottom(), backend_layer[1].get_top(), stroke_color=COLORS["accent_warning_amber"], stroke_width=2.2),
            DashedLine(servers[3].get_bottom(), backend_layer[2].get_top(), stroke_color=COLORS["accent_warning_amber"], stroke_width=2.2),
        )
        nuance_caption = Text("MCP wraps REST & SQL once — never per AI client", font="Inter", weight="SEMIBOLD", font_size=20, color=COLORS["text_secondary"]).next_to(backend_layer, DOWN, buff=0.28)

        self.play(
            FadeIn(backend_layer, shift=UP * 0.25),
            Create(backend_links),
            FadeIn(nuance_caption, shift=UP * 0.15),
            run_time=0.75,
        )

        # Pulse backend arrows while explaining nuance
        self._safe_wait_until(max(float(self.renderer.time) + 0.05, t_one - 0.4), [backend_layer])

        # =====================================================================
        # BEAT 4: PAYOFF, UNIFIED GLOW & CONTINUOUS MOTION UNTIL LOOP POINT
        # =====================================================================
        print(f"[EP01] Entering Beat 4 Payoff t={self.renderer.time:.2f}s (target={total_dur:.2f}s)", flush=True)
        self.play(
            FadeOut(backend_layer, shift=DOWN * 0.2),
            FadeOut(backend_links),
            FadeOut(nuance_caption),
            arch_group.animate.move_to(self.safe_point(0.0, 0.34)),
            run_time=0.65,
        )

        # Continuous live packet traffic across entire N + M bus through the final frame (zero static frames!)
        bus_box.set_state_color(COLORS["accent_success_emerald"])
        self.play(
            Flash(bus_box.get_center(), color=COLORS["accent_success_emerald"], line_length=0.5, num_lines=16),
            Indicate(bus_box, color=COLORS["accent_success_emerald"], scale_factor=1.04),
            run_time=0.55,
        )

        # Stream continuous alternating data packets until total_dur + 0.2s headroom (bounded safety cap!)
        wave = 0
        while float(self.renderer.time) < total_dur + 0.15 and wave < 24:
            rem = (total_dur + 0.2) - float(self.renderer.time)
            step_t = min(0.85, max(0.35, rem))
            h_idx = wave % len(hosts)
            s_idx = wave % len(servers)
            p_top = DataPacket(color=COLORS["accent_primary_cyan"], radius=0.085)
            p_bot = DataPacket(color=COLORS["accent_success_emerald"], radius=0.085)
            l_top = Line(hosts[h_idx].get_bottom(), np.array([hosts[h_idx].get_center()[0], bus_box.get_top()[1], 0.0]))
            l_bot = Line(np.array([servers[s_idx].get_center()[0], bus_box.get_bottom()[1], 0.0]), servers[s_idx].get_top())
            self.play(
                MoveAlongPath(p_top, l_top),
                MoveAlongPath(p_bot, l_bot),
                run_time=step_t,
            )
            self.remove(p_top, p_bot)
            wave += 1
        print(f"[EP01] Scene finished cleanly at t={self.renderer.time:.2f}s (waves={wave})", flush=True)
