import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { ARC_ACCENT, COLORS } from "../theme";

interface Props {
  arc: string;
}

export const StudioBackdrop: React.FC<Props> = ({ arc }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const accent = ARC_ACCENT[arc] ?? COLORS.cyan;

  const orb1X = 18 + Math.sin(t * 0.45) * 9;
  const orb1Y = 18 + Math.cos(t * 0.35) * 6;
  const orb2X = 82 + Math.cos(t * 0.4) * 9;
  const orb2Y = 78 + Math.sin(t * 0.32) * 7;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: COLORS.bg,
        overflow: "hidden",
      }}
    >
      {/* Dynamic Dual-Tone Atmospheric Orbs */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: `
            radial-gradient(circle at ${orb1X}% ${orb1Y}%, ${accent}24 0%, transparent 45%),
            radial-gradient(circle at ${orb2X}% ${orb2Y}%, #38BDF81C 0%, transparent 48%),
            linear-gradient(180deg, #050810 0%, #070B14 35%, #090F1D 100%)
          `,
        }}
      />

      {/* Crisp Blueprint Technical Grid */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          backgroundImage: `
            linear-gradient(rgba(148, 163, 184, 0.045) 1px, transparent 1px),
            linear-gradient(90deg, rgba(148, 163, 184, 0.045) 1px, transparent 1px)
          `,
          backgroundSize: "54px 54px",
          transform: `translateY(${(frame * 0.35) % 54}px)`,
        }}
      />

      {/* Subtle Edge Vignette for Broadcast Depth */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          background:
            "radial-gradient(ellipse at 50% 45%, transparent 52%, rgba(2, 6, 14, 0.72) 100%)",
        }}
      />
    </AbsoluteFill>
  );
};
