import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ArrowUpRight } from "lucide-react";
import { COLORS, SAFE_ZONES, SPRING_CONFIG } from "../brand";

export type GlassCtaCardProps = {
  kicker: string;
  headline: string;
  subtext: string;
  accentColor?: string;
  enterSec?: number;
  exitSec?: number;
  transparent?: boolean;
};

export const GlassCtaCard: React.FC<GlassCtaCardProps> = ({
  kicker,
  headline,
  subtext,
  accentColor = COLORS.accent_primary_cyan,
  enterSec = 0,
  exitSec = 3.5,
  transparent = true,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const nowSec = frame / fps;
  const pv = SAFE_ZONES.primary_visual_canvas;

  const enterFrame = Math.round(enterSec * fps);
  const exitFrame = Math.round(exitSec * fps);

  const enterProg = spring({
    frame: Math.max(0, frame - enterFrame),
    fps,
    config: SPRING_CONFIG,
  });
  const exitOpacity =
    nowSec > exitSec - 0.35
      ? interpolate(frame, [Math.max(0, exitFrame - Math.round(0.35 * fps)), exitFrame], [1, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      : 1;

  const opacity = nowSec < enterSec ? 0 : enterProg * exitOpacity;

  return (
    <AbsoluteFill style={{ backgroundColor: transparent ? "transparent" : COLORS.background_deep, pointerEvents: "none" }}>
      <div
        style={{
          position: "absolute",
          left: pv.x_min,
          top: pv.y_max - 230,
          width: pv.width,
          padding: "24px 28px",
          borderRadius: 22,
          backgroundColor: "rgba(19, 27, 46, 0.90)",
          backdropFilter: "blur(16px)",
          border: `2px solid ${accentColor}`,
          boxShadow: `0 22px 60px rgba(0, 0, 0, 0.72), 0 0 36px ${accentColor}33`,
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          gap: 18,
          opacity,
          transform: `translateY(${(1 - enterProg) * 44}px) scale(${0.95 + enterProg * 0.05})`,
        }}
      >
        <div style={{ flex: 1 }}>
          <div
            style={{
              fontFamily: '"JetBrains Mono", monospace',
              fontWeight: 700,
              fontSize: 18,
              color: accentColor,
              letterSpacing: "0.06em",
              textTransform: "uppercase",
              marginBottom: 6,
            }}
          >
            {kicker}
          </div>
          <div
            style={{
              fontFamily: '"Space Grotesk", sans-serif',
              fontWeight: 800,
              fontSize: 34,
              lineHeight: 1.12,
              color: COLORS.text_primary,
              marginBottom: 6,
            }}
          >
            {headline}
          </div>
          <div
            style={{
              fontFamily: '"Inter", sans-serif',
              fontWeight: 600,
              fontSize: 21,
              color: COLORS.text_secondary,
            }}
          >
            {subtext}
          </div>
        </div>
        <div
          style={{
            width: 64,
            height: 64,
            borderRadius: 16,
            backgroundColor: `${accentColor}22`,
            border: `1.5px solid ${accentColor}`,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            flexShrink: 0,
          }}
        >
          <ArrowUpRight size={34} color={accentColor} />
        </div>
      </div>
    </AbsoluteFill>
  );
};
