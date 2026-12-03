import React, { useMemo } from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CAPTION_STYLE, COLORS, SAFE_ZONES, SPRING_CONFIG } from "../brand";

export type WordTimestamp = {
  word: string;
  start: number;
  end: number;
  highlight?: "amber" | "cyan" | "emerald" | "crimson";
};

export type KineticCaptionsProps = {
  words: WordTimestamp[];
  maxWordsPerChunk?: number;
  transparent?: boolean;
};

interface CaptionChunk {
  words: WordTimestamp[];
  start: number;
  end: number;
}

export const KineticCaptions: React.FC<KineticCaptionsProps> = ({
  words,
  maxWordsPerChunk = 3,
  transparent = true,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentSec = frame / fps;

  const chunks = useMemo<CaptionChunk[]>(() => {
    const out: CaptionChunk[] = [];
    let buf: WordTimestamp[] = [];
    for (let i = 0; i < words.length; i++) {
      const w = words[i];
      buf.push(w);
      const endsPunct = /[.!?;:—]$/.test(w.word.trim());
      const charLen = buf.map((b) => b.word).join(" ").length;
      if (buf.length >= maxWordsPerChunk || endsPunct || charLen >= 22 || i === words.length - 1) {
        out.push({
          words: buf,
          start: buf[0].start,
          end: buf[buf.length - 1].end + 0.08,
        });
        buf = [];
      }
    }
    return out;
  }, [words, maxWordsPerChunk]);

  const activeChunk = chunks.find((c) => currentSec >= c.start - 0.04 && currentSec <= c.end);
  const zone = SAFE_ZONES.kinetic_caption_zone;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: transparent ? "transparent" : COLORS.background_deep,
        pointerEvents: "none",
      }}
    >
      {activeChunk && (
        <div
          style={{
            position: "absolute",
            left: zone.x_min,
            top: zone.y_min,
            width: zone.max_width,
            height: zone.y_max - zone.y_min,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            flexWrap: "wrap",
            columnGap: "24px",
            rowGap: "10px",
            textAlign: "center",
          }}
        >
          {activeChunk.words.map((w, idx) => {
            const isActive = currentSec >= w.start - 0.03 && currentSec <= w.end + 0.04;
            const wordStartFrame = Math.max(0, Math.round(w.start * fps));
            const popSpring = isActive
              ? spring({
                  frame: Math.max(0, frame - wordStartFrame),
                  fps,
                  config: SPRING_CONFIG,
                })
              : 0;
            const scale = interpolate(popSpring, [0, 1], [1.0, CAPTION_STYLE.active_word_scale]);

            let activeColor = CAPTION_STYLE.active_word_fill;
            if (w.highlight === "cyan") activeColor = COLORS.accent_primary_cyan;
            if (w.highlight === "emerald") activeColor = COLORS.accent_success_emerald;
            if (w.highlight === "crimson") activeColor = COLORS.accent_error_crimson;

            return (
              <span
                key={`${w.start}-${idx}`}
                style={{
                  display: "inline-block",
                  padding: "0 4px",
                  fontFamily: `"${CAPTION_STYLE.font_family}", sans-serif`,
                  fontWeight: CAPTION_STYLE.font_weight,
                  fontSize: CAPTION_STYLE.font_size_px,
                  lineHeight: 1.12,
                  letterSpacing: "-0.015em",
                  color: isActive ? activeColor : CAPTION_STYLE.default_fill,
                  transform: `scale(${scale.toFixed(4)})`,
                  WebkitTextStroke: `${CAPTION_STYLE.stroke_width_px}px ${CAPTION_STYLE.stroke_color}`,
                  paintOrder: "stroke fill",
                  textShadow: CAPTION_STYLE.drop_shadow,
                }}
              >
                {w.word}
              </span>
            );
          })}
        </div>
      )}
    </AbsoluteFill>
  );
};
