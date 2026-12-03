import React from "react";
import { AbsoluteFill } from "remotion";
import { Eye, Lock, ShieldAlert } from "lucide-react";
import { COLORS, FONTS } from "../theme";
import { TimelineData } from "../types";

export type EpisodeThumbnailProps = {
  timeline?: TimelineData;
};

export const EpisodeThumbnail: React.FC<EpisodeThumbnailProps> = ({ timeline }) => {
  const spec = timeline?.thumbnail ?? {
    badge: "TLS 1.3 · SNI & ECH",
    headline_lines: ["HTTPS", "DOESN'T", "HIDE IT."],
    accent_line_index: 1,
    subheadline: "WHAT YOUR ISP STILL SEES → + THE FIX",
    top_card_text: "https://bank-login.com",
    bottom_card_title: "ISP WIRE CAPTURE",
    bottom_card_line1: "DNS :53 → bank-login.com",
    bottom_card_line2: "TLS SNI → PLAIN ASCII",
  };

  return (
    <AbsoluteFill
      style={{
        background:
          "radial-gradient(circle at 22% 25%, rgba(244,63,94,0.34) 0%, transparent 48%), radial-gradient(circle at 80% 78%, rgba(16,185,129,0.28) 0%, transparent 50%), linear-gradient(135deg, #050810 0%, #0A1122 60%, #070B14 100%)",
        padding: 58,
        display: "flex",
        flexDirection: "row",
        alignItems: "center",
        justifyContent: "space-between",
        gap: 44,
        overflow: "hidden",
      }}
    >
      <div
        style={{
          position: "absolute",
          inset: 0,
          backgroundImage:
            "linear-gradient(rgba(148,163,184,0.06) 1px, transparent 1px), linear-gradient(90deg, rgba(148,163,184,0.06) 1px, transparent 1px)",
          backgroundSize: "48px 48px",
        }}
      />

      <div style={{ position: "relative", zIndex: 2, flex: 1.15, display: "flex", flexDirection: "column", gap: 20 }}>
        <div
          style={{
            display: "inline-flex",
            alignSelf: "flex-start",
            alignItems: "center",
            gap: 10,
            padding: "10px 20px",
            borderRadius: 999,
            backgroundColor: "rgba(244,63,94,0.22)",
            border: `2px solid ${COLORS.crimson}`,
            fontFamily: FONTS.mono,
            fontSize: 21,
            fontWeight: 800,
            color: "#FFE4E6",
            letterSpacing: "0.08em",
          }}
        >
          <ShieldAlert size={24} color={COLORS.crimson} />
          {spec.badge}
        </div>

        <div
          style={{
            fontFamily: FONTS.sans,
            fontSize: 90,
            fontWeight: 900,
            lineHeight: 0.96,
            letterSpacing: "-0.03em",
            color: "#FFFFFF",
            textShadow: "0 10px 30px rgba(0,0,0,0.8)",
          }}
        >
          {spec.headline_lines.slice(0, 3).map((ln, idx) => (
            <div key={`${ln}-${idx}`} style={{ color: idx === spec.accent_line_index ? COLORS.crimson : "#FFFFFF" }}>
              {ln}
            </div>
          ))}
        </div>

        <div style={{ fontFamily: FONTS.mono, fontSize: 24, fontWeight: 700, color: COLORS.cyan }}>
          {spec.subheadline}
        </div>
      </div>

      <div style={{ position: "relative", zIndex: 2, flex: 0.92, display: "flex", flexDirection: "column", gap: 22 }}>
        <div
          style={{
            padding: "24px 26px",
            borderRadius: 24,
            backgroundColor: "rgba(15, 23, 42, 0.95)",
            border: `3px solid ${COLORS.emerald}`,
            display: "flex",
            alignItems: "center",
            gap: 16,
            boxShadow: "0 20px 46px rgba(0,0,0,0.65)",
          }}
        >
          <Lock size={36} color={COLORS.emerald} style={{ flexShrink: 0 }} />
          <div style={{ fontFamily: FONTS.mono, fontSize: 25, fontWeight: 800, color: COLORS.text, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
            {spec.top_card_text}
          </div>
        </div>

        <div
          style={{
            padding: "28px 28px",
            borderRadius: 26,
            backgroundColor: "rgba(38, 12, 24, 0.96)",
            border: `3.5px solid ${COLORS.crimson}`,
            boxShadow: "0 22px 58px rgba(244, 63, 94, 0.36)",
            display: "flex",
            flexDirection: "column",
            gap: 14,
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <Eye size={32} color={COLORS.crimson} />
            <span style={{ fontFamily: FONTS.mono, fontSize: 23, fontWeight: 900, color: COLORS.crimson }}>
              {spec.bottom_card_title}
            </span>
          </div>
          <div style={{ fontFamily: FONTS.mono, fontSize: 21, color: COLORS.amber, fontWeight: 700 }}>
            {spec.bottom_card_line1}
          </div>
          <div
            style={{
              fontFamily: FONTS.mono,
              fontSize: 22,
              fontWeight: 900,
              color: "#FFFFFF",
              backgroundColor: "rgba(244, 63, 94, 0.28)",
              padding: "12px 16px",
              borderRadius: 12,
              border: `1.5px solid ${COLORS.crimson}`,
            }}
          >
            {spec.bottom_card_line2}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
