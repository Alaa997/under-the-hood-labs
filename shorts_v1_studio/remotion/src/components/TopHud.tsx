import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { ARC_ACCENT, COLORS, FONTS } from "../theme";
import { EpisodeBeat } from "../types";

interface Props {
  beats: EpisodeBeat[];
  currentBeat: EpisodeBeat;
  totalDurationSec: number;
}

export const TopHud: React.FC<Props> = ({ beats, currentBeat, totalDurationSec }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const accent = ARC_ACCENT[currentBeat.arc] ?? COLORS.cyan;
  const pulse = 0.65 + 0.35 * Math.sin(t * 7.5);

  return (
    <div
      style={{
        position: "absolute",
        top: 56,
        left: 48,
        right: 48,
        display: "flex",
        flexDirection: "column",
        gap: 18,
        zIndex: 30,
      }}
    >
      {/* Multi-Beat Story Progress Bar */}
      <div style={{ display: "flex", gap: 6, width: "100%" }}>
        {beats.map((b) => {
          const segProgress =
            t <= b.start_sec
              ? 0
              : t >= b.end_sec
              ? 1
              : (t - b.start_sec) / Math.max(b.duration_sec, 0.01);
          const isActive = b.id === currentBeat.id;
          return (
            <div
              key={b.id}
              style={{
                flex: b.duration_sec,
                height: 5,
                borderRadius: 999,
                backgroundColor: "rgba(148, 163, 184, 0.22)",
                overflow: "hidden",
              }}
            >
              <div
                style={{
                  width: `${segProgress * 100}%`,
                  height: "100%",
                  borderRadius: 999,
                  backgroundColor: isActive ? accent : "#E2E8F0",
                  boxShadow: isActive ? `0 0 12px ${accent}` : "none",
                }}
              />
            </div>
          );
        })}
      </div>

      {/* Chapter Badge + Live Protocol Telemetry */}
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
        }}
      >
        <div
          style={{
            display: "inline-flex",
            alignItems: "center",
            gap: 12,
            padding: "10px 20px",
            borderRadius: 999,
            backgroundColor: "rgba(15, 23, 42, 0.86)",
            border: `1.5px solid ${accent}66`,
            boxShadow: `0 6px 24px rgba(0,0,0,0.45), 0 0 20px ${accent}22`,
          }}
        >
          <span
            style={{
              width: 11,
              height: 11,
              borderRadius: "50%",
              backgroundColor: accent,
              opacity: pulse,
              boxShadow: `0 0 10px ${accent}`,
            }}
          />
          <span
            style={{
              fontFamily: FONTS.mono,
              fontSize: 21,
              fontWeight: 700,
              letterSpacing: "0.06em",
              textTransform: "uppercase",
              color: COLORS.text,
            }}
          >
            {currentBeat.chapter}
          </span>
        </div>

        <div
          style={{
            fontFamily: FONTS.mono,
            fontSize: 19,
            fontWeight: 600,
            color: COLORS.textMuted,
            padding: "9px 16px",
            borderRadius: 12,
            backgroundColor: "rgba(15, 23, 42, 0.72)",
            border: `1px solid ${COLORS.border}`,
          }}
        >
          {`${Math.floor(t)}s / ${Math.round(totalDurationSec)}s`}
        </div>
      </div>
    </div>
  );
};
