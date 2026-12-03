import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ARC_ACCENT, COLORS, FONTS } from "../theme";
import { CaptionPhrase } from "../types";

interface Props {
  phrases: CaptionPhrase[];
  arc: string;
}

export const DynamicCaptions: React.FC<Props> = ({ phrases, arc }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const accent = ARC_ACCENT[arc] ?? COLORS.cyan;

  // Find active phrase (with tiny 0.08s trail so transitions feel fluid)
  const activePhrase = phrases.find((p) => t >= p.start - 0.04 && t <= p.end + 0.14);
  if (!activePhrase) return null;

  const phraseEnterFrame = Math.max(0, Math.round(activePhrase.start * fps));
  const enterSpring = spring({
    frame: frame - phraseEnterFrame,
    fps,
    config: { damping: 16, stiffness: 260, mass: 0.7 },
  });

  return (
    <div
      style={{
        position: "absolute",
        left: 56,
        right: 56,
        bottom: 290,
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        zIndex: 40,
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          alignItems: "center",
          gap: "10px 14px",
          padding: "20px 28px",
          borderRadius: 24,
          backgroundColor: "rgba(7, 11, 20, 0.84)",
          border: `1.5px solid rgba(148, 163, 184, 0.22)`,
          boxShadow: "0 18px 46px rgba(0, 0, 0, 0.65)",
          transform: `translateY(${(1 - enterSpring) * 18}px) scale(${0.95 + enterSpring * 0.05})`,
          opacity: Math.min(1, enterSpring * 1.4),
          maxWidth: 960,
        }}
      >
        {activePhrase.words.map((w, idx) => {
          const isSpoken = t >= w.start - 0.03 && t <= w.end + 0.06;
          const isPast = t > w.end + 0.06;
          const wordStartFrame = Math.round(w.start * fps);
          const pop = isSpoken
            ? spring({
                frame: Math.max(0, frame - wordStartFrame),
                fps,
                config: { damping: 12, stiffness: 340, mass: 0.55 },
              })
            : 0;

          const activeColor = w.highlight ? accent : "#FFFFFF";
          const bgPill = isSpoken
            ? w.highlight
              ? `${accent}30`
              : "rgba(56, 189, 248, 0.18)"
            : "transparent";

          return (
            <span
              key={`${w.start}-${idx}`}
              style={{
                fontFamily: FONTS.sans,
                fontSize: 52,
                fontWeight: 900,
                lineHeight: 1.15,
                letterSpacing: "-0.02em",
                padding: "4px 12px",
                borderRadius: 14,
                backgroundColor: bgPill,
                color: isSpoken ? activeColor : isPast ? "#E2E8F0" : "#94A3B8",
                textShadow: isSpoken
                  ? `0 0 24px ${w.highlight ? accent : "#38BDF8"}88, 0 4px 12px rgba(0,0,0,0.95)`
                  : "0 4px 10px rgba(0, 0, 0, 0.9)",
                transform: `scale(${1 + pop * 0.09})`,
                display: "inline-block",
              }}
            >
              {w.word}
            </span>
          );
        })}
      </div>
    </div>
  );
};
