import React from "react";
import { interpolate, spring, useVideoConfig } from "remotion";
import {
  AlertTriangle,
  ArrowUpRight,
  BookOpen,
  CheckCircle2,
  Eye,
  Globe,
  Lock,
  Radio,
  Search,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  Terminal as TerminalIcon,
} from "lucide-react";
import { COLORS, FONTS } from "../../theme";
import { EpisodeBeat } from "../../types";

export interface UniversalSceneProps {
  beat: EpisodeBeat;
  localFrame: number;
  globalTimeSec: number;
  isLong?: boolean;
}

const ACCENT_HEX: Record<string, string> = {
  cyan: COLORS.cyan,
  emerald: COLORS.emerald,
  crimson: COLORS.crimson,
  amber: COLORS.amber,
  violet: COLORS.violet,
};

const pickAccent = (name?: string, fallback: string = COLORS.cyan) =>
  (name && ACCENT_HEX[name.toLowerCase()]) || (name?.startsWith("#") ? name : fallback);

export const TitleHookTemplate: React.FC<UniversalSceneProps> = ({ beat, localFrame, globalTimeSec }) => {
  const { fps } = useVideoConfig();
  const d = beat.visual_data ?? {};

  const triggerToken = String(d.trigger_word ?? "").toLowerCase();
  const matchedWord = triggerToken
    ? beat.words.find((w) => w.word.toLowerCase().includes(triggerToken))
    : undefined;
  const impactTime = matchedWord ? matchedWord.start : beat.start_sec + beat.speech_duration_sec * 0.65;
  const isImpacted = globalTimeSec >= impactTime - 0.04;
  const impactFrame = Math.max(0, Math.round((globalTimeSec - impactTime) * fps));

  const cardEnter = spring({ frame: localFrame, fps, config: { damping: 14, stiffness: 200 } });
  const slam = isImpacted ? spring({ frame: impactFrame, fps, config: { damping: 11, stiffness: 320, mass: 0.7 } }) : 0;
  const shakeX = isImpacted && impactFrame < 14 ? Math.sin(impactFrame * 2.9) * (14 - impactFrame) * 1.4 : 0;

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        alignItems: "center",
        padding: 42,
        gap: 30,
        transform: `translateX(${shakeX}px)`,
      }}
    >
      <div
        style={{
          fontFamily: FONTS.mono,
          fontSize: 21,
          fontWeight: 700,
          letterSpacing: "0.12em",
          color: isImpacted ? COLORS.crimson : COLORS.emerald,
          textTransform: "uppercase",
          padding: "8px 20px",
          borderRadius: 999,
          border: `1.5px solid ${isImpacted ? COLORS.crimson : COLORS.emerald}66`,
          backgroundColor: isImpacted ? "rgba(244,63,94,0.14)" : "rgba(16,185,129,0.12)",
          transform: `scale(${0.92 + cardEnter * 0.08})`,
        }}
      >
        {isImpacted ? d.eyebrow_after ?? "⚠ REALITY CHECK" : d.eyebrow_before ?? "COMMON ASSUMPTION"}
      </div>

      <div
        style={{
          width: "100%",
          maxWidth: 920,
          borderRadius: 28,
          padding: "32px 32px",
          backgroundColor: "rgba(15, 23, 42, 0.94)",
          border: `2.5px solid ${isImpacted ? COLORS.crimson : COLORS.emerald}`,
          boxShadow: isImpacted
            ? "0 24px 60px rgba(244, 63, 94, 0.28)"
            : "0 24px 60px rgba(16, 185, 129, 0.22)",
          transform: `scale(${0.9 + cardEnter * 0.1}) rotate(${isImpacted ? -1.2 * slam : 0}deg)`,
          display: "flex",
          flexDirection: "column",
          gap: 24,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          <div style={{ display: "flex", gap: 10 }}>
            {["#F43F5E", "#F59E0B", "#10B981"].map((c) => (
              <span key={c} style={{ width: 14, height: 14, borderRadius: "50%", backgroundColor: c }} />
            ))}
          </div>
          <span style={{ fontFamily: FONTS.mono, fontSize: 18, color: COLORS.textMuted }}>
            {d.meta_right ?? beat.chapter.toUpperCase()}
          </span>
        </div>

        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 18,
            padding: "22px 24px",
            borderRadius: 18,
            backgroundColor: "#070B14",
            border: `2px solid ${isImpacted ? COLORS.crimson : COLORS.emerald}88`,
          }}
        >
          <div
            style={{
              width: 56,
              height: 56,
              borderRadius: 15,
              backgroundColor: isImpacted ? "rgba(244,63,94,0.18)" : "rgba(16,185,129,0.18)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              flexShrink: 0,
            }}
          >
            {isImpacted ? <ShieldAlert size={32} color={COLORS.crimson} /> : <Lock size={32} color={COLORS.emerald} />}
          </div>
          <div style={{ fontFamily: FONTS.mono, fontSize: 32, fontWeight: 700, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
            <span style={{ color: isImpacted ? COLORS.crimson : COLORS.emerald }}>{d.bar_prefix ?? "sys://"}</span>
            <span style={{ color: COLORS.text }}>{d.bar_text ?? "architecture-trace"}</span>
          </div>
        </div>

        <div style={{ display: "flex", gap: 18 }}>
          <div
            style={{
              flex: 1,
              padding: "18px 20px",
              borderRadius: 16,
              backgroundColor: "rgba(16, 185, 129, 0.10)",
              border: "1px solid rgba(16, 185, 129, 0.35)",
            }}
          >
            <div style={{ fontFamily: FONTS.mono, fontSize: 16, color: COLORS.emerald, fontWeight: 700 }}>
              {d.left_label ?? "SURFACE MODEL"}
            </div>
            <div style={{ fontFamily: FONTS.sans, fontSize: 23, color: COLORS.text, fontWeight: 800, marginTop: 4 }}>
              {d.left_value ?? "Abstracted"}
            </div>
          </div>
          <div
            style={{
              flex: 1,
              padding: "18px 20px",
              borderRadius: 16,
              backgroundColor: isImpacted ? "rgba(244, 63, 94, 0.18)" : "rgba(148, 163, 184, 0.08)",
              border: `1.5px solid ${isImpacted ? COLORS.crimson : "rgba(148, 163, 184, 0.2)"}`,
            }}
          >
            <div style={{ fontFamily: FONTS.mono, fontSize: 16, color: isImpacted ? COLORS.crimson : COLORS.textMuted, fontWeight: 700 }}>
              {d.right_label ?? "UNDER THE HOOD"}
            </div>
            <div style={{ fontFamily: FONTS.sans, fontSize: 23, color: isImpacted ? "#FFE4E6" : COLORS.textMuted, fontWeight: 800, marginTop: 4 }}>
              {isImpacted ? d.right_after ?? "EXPOSED" : d.right_before ?? "Hidden... right?"}
            </div>
          </div>
        </div>
      </div>

      {isImpacted && (
        <div
          style={{
            padding: "16px 32px",
            borderRadius: 16,
            backgroundColor: COLORS.crimson,
            color: "#FFFFFF",
            fontFamily: FONTS.sans,
            fontSize: 34,
            fontWeight: 900,
            letterSpacing: "0.03em",
            boxShadow: "0 16px 45px rgba(244, 63, 94, 0.55)",
            transform: `scale(${interpolate(slam, [0, 1], [1.6, 1])}) rotate(-1.5deg)`,
            opacity: Math.min(1, slam * 2),
          }}
        >
          {d.stamp_text ?? "LOOK UNDER THE HOOD"}
        </div>
      )}
    </div>
  );
};

export const LiveFeedTemplate: React.FC<UniversalSceneProps> = ({ beat, localFrame }) => {
  const { fps } = useVideoConfig();
  const d = beat.visual_data ?? {};
  const enter = spring({ frame: localFrame, fps, config: { damping: 15, stiffness: 210 } });
  const scanPos = (localFrame * 5.2) % 100;
  const rows: Array<{ primary: string; meta: string; tag: string; alert?: boolean }> = d.rows ?? [];

  return (
    <div style={{ width: "100%", height: "100%", display: "flex", flexDirection: "column", justifyContent: "center", padding: 42, gap: 24 }}>
      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          padding: "20px 26px",
          borderRadius: 22,
          backgroundColor: "rgba(31, 14, 24, 0.94)",
          border: `2px solid ${COLORS.crimson}`,
          transform: `translateY(${(1 - enter) * -22}px)`,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
          <div style={{ width: 54, height: 54, borderRadius: 14, backgroundColor: "rgba(244,63,94,0.2)", display: "flex", alignItems: "center", justifyContent: "center" }}>
            <Eye size={30} color={COLORS.crimson} />
          </div>
          <div>
            <div style={{ fontFamily: FONTS.sans, fontSize: 28, fontWeight: 900, color: COLORS.text }}>
              {d.header_title ?? "LIVE RUNTIME MONITOR"}
            </div>
            <div style={{ fontFamily: FONTS.mono, fontSize: 17, color: "#FDA4AF" }}>
              {d.header_sub ?? "SYSTEM TELEMETRY STREAM"}
            </div>
          </div>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 8, color: COLORS.crimson }}>
          <Radio size={22} />
          <span style={{ fontFamily: FONTS.mono, fontSize: 18, fontWeight: 700 }}>{d.status_tag ?? "LIVE"}</span>
        </div>
      </div>

      <div
        style={{
          position: "relative",
          borderRadius: 24,
          padding: 26,
          backgroundColor: "rgba(11, 18, 32, 0.94)",
          border: `1.5px solid ${COLORS.borderStrong}`,
          overflow: "hidden",
          display: "flex",
          flexDirection: "column",
          gap: 15,
        }}
      >
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            top: `${scanPos}%`,
            height: 3,
            background: `linear-gradient(90deg, transparent, ${COLORS.crimson}, transparent)`,
            boxShadow: `0 0 18px ${COLORS.crimson}`,
            opacity: 0.75,
          }}
        />
        {rows.map((row, idx) => {
          const rs = spring({ frame: Math.max(0, localFrame - idx * 12), fps, config: { damping: 14, stiffness: 240 } });
          return (
            <div
              key={`${row.primary}-${idx}`}
              style={{
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                padding: "18px 20px",
                borderRadius: 16,
                backgroundColor: row.alert ? "rgba(244, 63, 94, 0.16)" : "rgba(15, 23, 42, 0.85)",
                border: `1.5px solid ${row.alert ? COLORS.crimson : COLORS.border}`,
                transform: `translateX(${(1 - rs) * 40}px)`,
                opacity: rs,
                gap: 14,
              }}
            >
              <div style={{ display: "flex", alignItems: "center", gap: 14, minWidth: 0 }}>
                <Globe size={22} color={row.alert ? COLORS.crimson : COLORS.cyan} style={{ flexShrink: 0 }} />
                <div style={{ minWidth: 0 }}>
                  <div style={{ fontFamily: FONTS.mono, fontSize: 22, fontWeight: 700, color: COLORS.text, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                    {row.primary}
                  </div>
                  <div style={{ fontFamily: FONTS.mono, fontSize: 15, color: COLORS.textMuted }}>{row.meta}</div>
                </div>
              </div>
              <span
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 15,
                  fontWeight: 700,
                  padding: "6px 12px",
                  borderRadius: 10,
                  backgroundColor: "rgba(244, 63, 94, 0.22)",
                  color: "#FDA4AF",
                  border: "1px solid rgba(244, 63, 94, 0.45)",
                  flexShrink: 0,
                }}
              >
                {row.tag}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export const CodeDiffTemplate: React.FC<UniversalSceneProps> = ({ beat, localFrame }) => {
  const { fps } = useVideoConfig();
  const d = beat.visual_data ?? {};
  const rows: Array<{ label: string; before: string; after: string; tag?: string }> = d.rows ?? [];

  return (
    <div style={{ width: "100%", height: "100%", display: "flex", flexDirection: "column", justifyContent: "center", padding: 42, gap: 22 }}>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
          <Lock size={32} color={COLORS.emerald} />
          <span style={{ fontFamily: FONTS.sans, fontSize: 32, fontWeight: 900, color: COLORS.text }}>
            {d.title ?? beat.chapter.toUpperCase()}
          </span>
        </div>
        <span
          style={{
            fontFamily: FONTS.mono,
            fontSize: 17,
            fontWeight: 700,
            color: COLORS.emerald,
            padding: "8px 14px",
            borderRadius: 12,
            backgroundColor: "rgba(16,185,129,0.16)",
            border: "1px solid rgba(16,185,129,0.45)",
          }}
        >
          {d.badge ?? "DIFF · VERIFIED"}
        </span>
      </div>

      {rows.slice(0, 3).map((r, idx) => {
        const delay = 5 + idx * 16;
        const enter = spring({ frame: Math.max(0, localFrame - delay), fps, config: { damping: 14, stiffness: 220 } });
        const flipped = localFrame > delay + 20;
        return (
          <div
            key={`${r.label}-${idx}`}
            style={{
              padding: "22px 24px",
              borderRadius: 20,
              backgroundColor: flipped ? "rgba(10, 31, 26, 0.94)" : "rgba(15, 23, 42, 0.92)",
              border: `2px solid ${flipped ? COLORS.emerald : COLORS.borderStrong}`,
              transform: `translateY(${(1 - enter) * 24}px)`,
              opacity: enter,
              display: "flex",
              flexDirection: "column",
              gap: 10,
            }}
          >
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <span style={{ fontFamily: FONTS.mono, fontSize: 17, fontWeight: 700, color: COLORS.cyan }}>{r.label}</span>
              <span style={{ display: "inline-flex", alignItems: "center", gap: 6, fontFamily: FONTS.mono, fontSize: 15, fontWeight: 700, color: COLORS.emerald }}>
                <CheckCircle2 size={17} />
                {r.tag ?? "OPTIMIZED"}
              </span>
            </div>
            <div style={{ fontFamily: FONTS.mono, fontSize: 20, color: COLORS.textMuted, textDecoration: flipped ? "line-through" : "none", opacity: flipped ? 0.45 : 0.95 }}>
              {r.before}
            </div>
            <div style={{ fontFamily: FONTS.mono, fontSize: 23, fontWeight: 700, color: "#6EE7B7", backgroundColor: "rgba(16, 185, 129, 0.12)", padding: "11px 16px", borderRadius: 12 }}>
              {r.after}
            </div>
          </div>
        );
      })}
    </div>
  );
};

export const SplitContrastTemplate: React.FC<UniversalSceneProps> = ({ beat, localFrame }) => {
  const { fps } = useVideoConfig();
  const d = beat.visual_data ?? {};
  const s1 = spring({ frame: localFrame, fps, config: { damping: 14, stiffness: 220 } });
  const s2 = spring({ frame: Math.max(0, localFrame - 14), fps, config: { damping: 12, stiffness: 260 } });
  const pills: string[] = d.pills ?? ["Core Primitive 1", "Core Primitive 2"];

  return (
    <div style={{ width: "100%", height: "100%", display: "flex", flexDirection: "column", justifyContent: "center", padding: 44, gap: 26 }}>
      <div
        style={{
          padding: "32px 30px",
          borderRadius: 26,
          backgroundColor: "rgba(10, 31, 26, 0.92)",
          border: `2px solid ${COLORS.emerald}`,
          transform: `scale(${0.92 + s1 * 0.08})`,
          display: "flex",
          alignItems: "center",
          gap: 22,
        }}
      >
        <Lock size={48} color={COLORS.emerald} style={{ flexShrink: 0 }} />
        <div>
          <div style={{ fontFamily: FONTS.mono, fontSize: 18, color: COLORS.emerald, fontWeight: 700 }}>
            {d.top_label ?? "SURFACE VIEW"}
          </div>
          <div style={{ fontFamily: FONTS.sans, fontSize: 36, fontWeight: 900, color: COLORS.text }}>
            {d.top_title ?? "WHAT YOU EXPECT"}
          </div>
        </div>
      </div>

      <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
        <div style={{ flex: 1, height: 2, backgroundColor: `${COLORS.crimson}66` }} />
        <span
          style={{
            fontFamily: FONTS.mono,
            fontSize: 20,
            fontWeight: 900,
            color: COLORS.crimson,
            padding: "8px 20px",
            borderRadius: 999,
            backgroundColor: "rgba(244,63,94,0.18)",
            border: `1.5px solid ${COLORS.crimson}`,
          }}
        >
          {d.divider_text ?? "UNDER THE HOOD"}
        </span>
        <div style={{ flex: 1, height: 2, backgroundColor: `${COLORS.crimson}66` }} />
      </div>

      <div
        style={{
          padding: "34px 30px",
          borderRadius: 26,
          backgroundColor: "rgba(38, 12, 23, 0.95)",
          border: `3px solid ${COLORS.crimson}`,
          boxShadow: "0 20px 60px rgba(244, 63, 94, 0.32)",
          transform: `scale(${0.88 + s2 * 0.12})`,
          opacity: s2,
          display: "flex",
          flexDirection: "column",
          gap: 18,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
          <AlertTriangle size={46} color={COLORS.crimson} style={{ flexShrink: 0 }} />
          <div>
            <div style={{ fontFamily: FONTS.mono, fontSize: 19, color: "#FDA4AF", fontWeight: 700 }}>
              {d.bottom_label ?? beat.chapter.toUpperCase()}
            </div>
            <div style={{ fontFamily: FONTS.sans, fontSize: 36, fontWeight: 900, color: "#FFFFFF" }}>
              {d.bottom_title ?? "REAL MECHANISM"}
            </div>
          </div>
        </div>
        <div style={{ display: "flex", gap: 14 }}>
          {pills.slice(0, 3).map((item) => (
            <div
              key={item}
              style={{
                flex: 1,
                fontFamily: FONTS.mono,
                fontSize: 19,
                fontWeight: 700,
                color: "#FFE4E6",
                backgroundColor: "rgba(244, 63, 94, 0.22)",
                border: "1px solid rgba(244, 63, 94, 0.55)",
                padding: "14px 16px",
                borderRadius: 14,
                textAlign: "center",
              }}
            >
              {item}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export const InspectorTemplate: React.FC<UniversalSceneProps> = ({ beat, localFrame }) => {
  const { fps } = useVideoConfig();
  const d = beat.visual_data ?? {};
  const enter = spring({ frame: localFrame, fps, config: { damping: 15, stiffness: 210 } });
  const pulse = 0.72 + 0.28 * Math.sin(localFrame * 0.22);
  const tree: string[] = d.tree ?? ["▼ System Context", "▼ Kernel Subsystem", "▼ Active State"];
  const rawLines: Array<{ prefix: string; match: string; suffix: string }> = d.raw_lines ?? [];

  return (
    <div style={{ width: "100%", height: "100%", display: "flex", flexDirection: "column", justifyContent: "center", padding: 38, gap: 20, transform: `scale(${0.94 + enter * 0.06})` }}>
      <div style={{ borderRadius: 22, overflow: "hidden", border: `2px solid ${COLORS.borderStrong}`, backgroundColor: "#0A101D", boxShadow: "0 24px 60px rgba(0,0,0,0.65)" }}>
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", padding: "16px 24px", backgroundColor: "#121C30", borderBottom: `1px solid ${COLORS.border}` }}>
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <Search size={22} color={COLORS.cyan} />
            <span style={{ fontFamily: FONTS.mono, fontSize: 19, fontWeight: 700, color: COLORS.text }}>
              {d.window_title ?? "System Inspector"}
            </span>
          </div>
          <span style={{ fontFamily: FONTS.mono, fontSize: 16, color: COLORS.crimson, fontWeight: 700 }}>
            {d.spec_badge ?? "SPEC"}
          </span>
        </div>

        <div style={{ padding: "20px 24px", display: "flex", flexDirection: "column", gap: 10 }}>
          {tree.map((line, i) => (
            <div key={line} style={{ paddingLeft: i * 20, fontFamily: FONTS.mono, fontSize: 20, fontWeight: 600, color: i === 0 ? COLORS.textMuted : i === 1 ? COLORS.cyan : COLORS.amber }}>
              {line}
            </div>
          ))}
          <div
            style={{
              marginLeft: 48,
              marginTop: 6,
              padding: "13px 18px",
              borderRadius: 14,
              backgroundColor: "rgba(244, 63, 94, 0.22)",
              border: `2px solid ${COLORS.crimson}`,
              boxShadow: `0 0 24px rgba(244, 63, 94, ${0.42 * pulse})`,
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
            }}
          >
            <span style={{ fontFamily: FONTS.mono, fontSize: 22, fontWeight: 800, color: "#FFFFFF" }}>
              {d.highlight_label ?? "Active Field"}
            </span>
            <span style={{ fontFamily: FONTS.mono, fontSize: 15, fontWeight: 800, color: COLORS.crimson, backgroundColor: "#070B14", padding: "5px 11px", borderRadius: 8 }}>
              {d.highlight_tag ?? "ACTIVE"}
            </span>
          </div>
        </div>

        <div style={{ borderTop: `1px solid ${COLORS.border}`, backgroundColor: "#060A13", padding: "20px 24px", fontFamily: FONTS.mono, fontSize: 19, lineHeight: 1.7, color: COLORS.textMuted }}>
          <div style={{ color: COLORS.cyan, fontSize: 15, fontWeight: 700, marginBottom: 6 }}>
            {d.raw_title ?? "RAW KERNEL / WIRE VIEW"}
          </div>
          {rawLines.map((rl, idx) => (
            <div key={idx}>
              <span>{rl.prefix}</span>
              <span style={{ color: COLORS.crimson, fontWeight: 800, backgroundColor: "rgba(244,63,94,0.22)", padding: "1px 6px", borderRadius: 4 }}>
                {rl.match}
              </span>
              <span>{rl.suffix}</span>
            </div>
          ))}
        </div>
      </div>

      <div style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 10, fontFamily: FONTS.mono, fontSize: 19, fontWeight: 700, color: "#FDA4AF", textAlign: "center" }}>
        <ShieldAlert size={22} color={COLORS.crimson} style={{ flexShrink: 0 }} />
        <span>{d.footer ?? beat.chapter.toUpperCase()}</span>
      </div>
    </div>
  );
};

export const TerminalTemplate: React.FC<UniversalSceneProps> = ({ beat, localFrame }) => {
  const { fps } = useVideoConfig();
  const d = beat.visual_data ?? {};
  const cmd: string = d.command ?? "inspect --trace";
  const charsShown = Math.min(cmd.length, Math.floor(localFrame * 1.25));
  const typedCmd = cmd.slice(0, charsShown);
  const showOutput = charsShown >= cmd.length;
  const outFrame = Math.max(0, localFrame - Math.ceil(cmd.length / 1.25));
  const lines: Array<{ text: string; highlight?: boolean }> = d.output_lines ?? [];

  const badgeSpring = spring({
    frame: Math.max(0, outFrame - (lines.length * 8 + 8)),
    fps,
    config: { damping: 13, stiffness: 250 },
  });

  return (
    <div style={{ width: "100%", height: "100%", display: "flex", flexDirection: "column", justifyContent: "center", padding: 38, gap: 22 }}>
      <div style={{ borderRadius: 22, overflow: "hidden", border: `2px solid ${COLORS.borderStrong}`, backgroundColor: "#060A13", boxShadow: "0 28px 65px rgba(0,0,0,0.75)" }}>
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", padding: "15px 22px", backgroundColor: "#111A2C", borderBottom: `1px solid ${COLORS.border}` }}>
          <div style={{ display: "flex", gap: 10 }}>
            {["#F43F5E", "#F59E0B", "#10B981"].map((c) => (
              <span key={c} style={{ width: 13, height: 13, borderRadius: "50%", backgroundColor: c }} />
            ))}
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: 8, color: COLORS.textMuted }}>
            <TerminalIcon size={18} />
            <span style={{ fontFamily: FONTS.mono, fontSize: 17 }}>{d.title ?? "zsh — live-verify"}</span>
          </div>
          <span style={{ width: 42 }} />
        </div>

        <div style={{ padding: "26px 26px", minHeight: 390, display: "flex", flexDirection: "column", gap: 12 }}>
          <div style={{ fontFamily: FONTS.mono, fontSize: 23, lineHeight: 1.48, color: COLORS.text, wordBreak: "break-word" }}>
            <span style={{ color: COLORS.emerald, fontWeight: 800 }}>❯ </span>
            <span style={{ color: COLORS.cyan }}>{typedCmd}</span>
            {!showOutput && (
              <span style={{ display: "inline-block", width: 13, height: 26, backgroundColor: COLORS.cyan, marginLeft: 4, verticalAlign: "middle", opacity: Math.floor(localFrame / 12) % 2 === 0 ? 1 : 0 }} />
            )}
          </div>

          {showOutput && (
            <div style={{ marginTop: 10, display: "flex", flexDirection: "column", gap: 9 }}>
              {lines.map((line, idx) => {
                if (outFrame < idx * 8 + 4) return null;
                return (
                  <div
                    key={`${line.text}-${idx}`}
                    style={{
                      fontFamily: FONTS.mono,
                      fontSize: line.highlight ? 24 : 20,
                      fontWeight: line.highlight ? 800 : 500,
                      color: line.highlight ? "#6EE7B7" : COLORS.textMuted,
                      backgroundColor: line.highlight ? "rgba(16, 185, 129, 0.18)" : "transparent",
                      border: line.highlight ? `1.5px solid ${COLORS.emerald}` : "none",
                      padding: line.highlight ? "11px 16px" : "2px 6px",
                      borderRadius: 12,
                      display: "flex",
                      justifyContent: "space-between",
                      alignItems: "center",
                      gap: 12,
                    }}
                  >
                    <span>{line.text}</span>
                    {line.highlight && <CheckCircle2 size={24} color={COLORS.emerald} style={{ flexShrink: 0 }} />}
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </div>

      {badgeSpring > 0.05 && (
        <div
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            gap: 12,
            padding: "15px 24px",
            borderRadius: 16,
            backgroundColor: "rgba(16, 185, 129, 0.16)",
            border: `2px solid ${COLORS.emerald}`,
            color: "#A7F3D0",
            fontFamily: FONTS.mono,
            fontSize: 20,
            fontWeight: 800,
            transform: `scale(${0.9 + badgeSpring * 0.1})`,
            opacity: badgeSpring,
          }}
        >
          <ShieldCheck size={26} color={COLORS.emerald} />
          {d.verified_banner ?? "VERIFIED LIVE"}
        </div>
      )}
    </div>
  );
};

export const StepsRoadmapTemplate: React.FC<UniversalSceneProps> = ({ beat, localFrame }) => {
  const { fps } = useVideoConfig();
  const d = beat.visual_data ?? {};
  const s1 = spring({ frame: localFrame, fps, config: { damping: 13, stiffness: 230 } });
  const steps: Array<{ num: string; title: string; sub: string; accent?: string }> = d.steps ?? [];

  return (
    <div style={{ width: "100%", height: "100%", display: "flex", flexDirection: "column", justifyContent: "center", padding: 44, gap: 22 }}>
      <div style={{ display: "flex", alignItems: "center", gap: 16, transform: `scale(${0.9 + s1 * 0.1})` }}>
        <ShieldCheck size={48} color={COLORS.emerald} />
        <div>
          <div style={{ fontFamily: FONTS.mono, fontSize: 19, fontWeight: 700, color: COLORS.emerald }}>
            {d.eyebrow ?? "ARCHITECTURE PILLARS"}
          </div>
          <div style={{ fontFamily: FONTS.sans, fontSize: 40, fontWeight: 900, color: COLORS.text }}>
            {d.title ?? beat.chapter.toUpperCase()}
          </div>
        </div>
      </div>

      {steps.slice(0, 3).map((step, idx) => {
        const anim = spring({ frame: Math.max(0, localFrame - (idx + 1) * 14), fps, config: { damping: 14, stiffness: 220 } });
        const acc = pickAccent(step.accent, idx === 0 ? COLORS.emerald : idx === 1 ? COLORS.violet : COLORS.cyan);
        return (
          <div
            key={`${step.num}-${idx}`}
            style={{
              display: "flex",
              alignItems: "center",
              gap: 22,
              padding: "24px 26px",
              borderRadius: 24,
              backgroundColor: "rgba(15, 23, 42, 0.94)",
              border: `2.5px solid ${acc}`,
              boxShadow: `0 16px 42px ${acc}24`,
              transform: `translateX(${(1 - anim) * 44}px)`,
              opacity: anim,
            }}
          >
            <div
              style={{
                width: 66,
                height: 66,
                borderRadius: 18,
                backgroundColor: `${acc}24`,
                border: `2px solid ${acc}`,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                fontFamily: FONTS.mono,
                fontSize: 28,
                fontWeight: 900,
                color: acc,
                flexShrink: 0,
              }}
            >
              {step.num}
            </div>
            <div style={{ minWidth: 0 }}>
              <div style={{ fontFamily: FONTS.sans, fontSize: 29, fontWeight: 900, color: COLORS.text }}>{step.title}</div>
              <div style={{ fontFamily: FONTS.mono, fontSize: 18, color: COLORS.textMuted, marginTop: 4 }}>{step.sub}</div>
            </div>
          </div>
        );
      })}
    </div>
  );
};

export const CtaCardTemplate: React.FC<UniversalSceneProps> = ({ beat, localFrame }) => {
  const { fps } = useVideoConfig();
  const d = beat.visual_data ?? {};
  const enter = spring({ frame: localFrame, fps, config: { damping: 14, stiffness: 200 } });
  const bullets: string[] = d.bullets ?? [];

  return (
    <div style={{ width: "100%", height: "100%", display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "center", padding: 44, gap: 24, transform: `scale(${0.92 + enter * 0.08})` }}>
      <div
        style={{
          width: "100%",
          maxWidth: 920,
          padding: "34px 32px",
          borderRadius: 28,
          background: "linear-gradient(145deg, rgba(15,23,42,0.96) 0%, rgba(12,28,48,0.96) 100%)",
          border: `2.5px solid ${COLORS.cyan}`,
          boxShadow: "0 24px 64px rgba(56, 189, 248, 0.25)",
          display: "flex",
          flexDirection: "column",
          gap: 20,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <Sparkles size={26} color={COLORS.cyan} />
            <span style={{ fontFamily: FONTS.mono, fontSize: 19, fontWeight: 700, color: COLORS.cyan }}>
              {d.eyebrow ?? "COMPANION DEVELOPER LAB"}
            </span>
          </div>
          <ArrowUpRight size={28} color={COLORS.cyan} />
        </div>

        <div style={{ fontFamily: FONTS.sans, fontSize: 36, fontWeight: 900, color: COLORS.text, lineHeight: 1.15 }}>
          {d.title ?? "Full Lab & Architecture Cheat Sheet"}
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          {bullets.map((b) => (
            <div key={b} style={{ display: "flex", alignItems: "center", gap: 12, fontFamily: FONTS.sans, fontSize: 22, color: "#CBD5E1", fontWeight: 600 }}>
              <CheckCircle2 size={22} color={COLORS.emerald} style={{ flexShrink: 0 }} />
              <span>{b}</span>
            </div>
          ))}
        </div>

        <div
          style={{
            marginTop: 6,
            padding: "16px 22px",
            borderRadius: 16,
            backgroundColor: "rgba(56, 189, 248, 0.16)",
            border: `1.5px solid ${COLORS.cyan}88`,
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <BookOpen size={24} color={COLORS.cyan} />
            <span style={{ fontFamily: FONTS.mono, fontSize: 19, fontWeight: 800, color: COLORS.text }}>
              {d.playlist_label ?? "ENGINEERING PLAYLIST"}
            </span>
          </div>
          <span style={{ fontFamily: FONTS.mono, fontSize: 18, color: COLORS.emerald, fontWeight: 800 }}>
            {d.cta_tag ?? "FREE REPO →"}
          </span>
        </div>
      </div>

      <div style={{ fontFamily: FONTS.mono, fontSize: 21, fontWeight: 700, color: COLORS.textMuted, letterSpacing: "0.06em" }}>
        {d.loop_text ?? "↻ FULL PLAYLIST IN DESCRIPTION"}
      </div>
    </div>
  );
};
