import React from "react";
import { AbsoluteFill } from "remotion";
import { COLORS } from "../brand";

export type ThumbnailCardProps = {
  episodeId: string;
  seriesTag: string;
  headlineTop: string;
  headlineAccent: string;
  metricBadge: string;
  accentColor?: string;
};

export const ThumbnailCard: React.FC<ThumbnailCardProps> = ({
  episodeId,
  seriesTag,
  headlineTop,
  headlineAccent,
  metricBadge,
  accentColor = COLORS.accent_primary_cyan,
}) => {
  return (
    <AbsoluteFill
      style={{
        backgroundColor: COLORS.background_deep,
        backgroundImage: `radial-gradient(circle at 50% 38%, ${accentColor}26 0%, ${COLORS.background_deep} 68%)`,
        padding: 72,
        display: "flex",
        flexDirection: "column",
        justifyContent: "space-between",
        overflow: "hidden",
      }}
    >
      {/* Subtle Grid Backdrop */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          backgroundImage:
            "linear-gradient(to right, rgba(30,41,59,0.22) 1px, transparent 1px), linear-gradient(to bottom, rgba(30,41,59,0.22) 1px, transparent 1px)",
          backgroundSize: "54px 54px",
        }}
      />

      {/* Top Series Pill */}
      <div style={{ position: "relative", zIndex: 2, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div
          style={{
            padding: "10px 22px",
            borderRadius: 999,
            backgroundColor: COLORS.surface_elevated,
            border: `2px solid ${accentColor}`,
            fontFamily: '"JetBrains Mono", monospace',
            fontWeight: 700,
            fontSize: 24,
            color: accentColor,
            letterSpacing: "0.04em",
          }}
        >
          {seriesTag}
        </div>
        <div
          style={{
            fontFamily: '"JetBrains Mono", monospace',
            fontWeight: 700,
            fontSize: 24,
            color: COLORS.text_secondary,
          }}
        >
          {episodeId}
        </div>
      </div>

      {/* Main High-CTR Display Typography */}
      <div style={{ position: "relative", zIndex: 2, marginTop: "auto", marginBottom: "auto" }}>
        <div
          style={{
            fontFamily: '"Space Grotesk", sans-serif',
            fontWeight: 800,
            fontSize: 96,
            lineHeight: 1.02,
            letterSpacing: "-0.03em",
            color: COLORS.text_primary,
            textShadow: "0 10px 30px rgba(0,0,0,0.8)",
          }}
        >
          {headlineTop}
        </div>
        <div
          style={{
            marginTop: 18,
            fontFamily: '"Space Grotesk", sans-serif',
            fontWeight: 800,
            fontSize: 102,
            lineHeight: 1.0,
            letterSpacing: "-0.03em",
            color: accentColor,
            textShadow: `0 0 42px ${accentColor}55`,
          }}
        >
          {headlineAccent}
        </div>
      </div>

      {/* Bottom Metric Strip */}
      <div
        style={{
          position: "relative",
          zIndex: 2,
          padding: "20px 28px",
          borderRadius: 18,
          backgroundColor: COLORS.surface_elevated,
          border: `1.5px solid ${COLORS.surface_border}`,
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
        }}
      >
        <span
          style={{
            fontFamily: '"JetBrains Mono", monospace',
            fontWeight: 700,
            fontSize: 30,
            color: COLORS.text_primary,
          }}
        >
          {metricBadge}
        </span>
        <span
          style={{
            padding: "8px 18px",
            borderRadius: 10,
            backgroundColor: accentColor,
            color: COLORS.background_deep,
            fontFamily: '"Space Grotesk", sans-serif',
            fontWeight: 800,
            fontSize: 24,
          }}
        >
          60s DEEP DIVE
        </span>
      </div>
    </AbsoluteFill>
  );
};
