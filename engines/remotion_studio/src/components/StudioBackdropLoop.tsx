import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { COLORS } from "../brand";

/**
 * Mathematically seamless 4.0s (240-frame @ 60FPS) dark engineering studio backdrop:
 * - Deep #0B0F19 canvas
 * - Smoothly drifting 60px micro-grid (#1E293B) shifting exactly +60px X and +60px Y per loop
 * - Breathing subtle cyan/navy radial vignette centered on the primary visual canvas
 */
export const StudioBackdropLoop: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const t = frame / durationInFrames; // [0, 1)
  const cell = 60;
  const offsetX = t * cell;
  const offsetY = t * cell;
  const breathe = 0.5 + 0.5 * Math.sin(t * Math.PI * 2);
  const glowOpacity = 0.09 + breathe * 0.05;
  const glowRadius = 52 + breathe * 6;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: COLORS.background_deep,
        overflow: "hidden",
      }}
    >
      {/* Breathing radial vignette behind Active Primary Visual Canvas (center x=480, y=740) */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          backgroundImage: `
            radial-gradient(circle at 44% 38%, rgba(0, 229, 255, ${glowOpacity.toFixed(3)}) 0%, rgba(19, 27, 46, 0.35) ${glowRadius.toFixed(1)}%, rgba(11, 15, 25, 0.96) 85%),
            radial-gradient(circle at 72% 68%, rgba(56, 189, 248, ${(glowOpacity * 0.65).toFixed(3)}) 0%, transparent 55%)
          `,
        }}
      />

      {/* Seamlessly drifting subtle micro-grid */}
      <div
        style={{
          position: "absolute",
          inset: -cell * 2,
          backgroundImage: `
            linear-gradient(to right, rgba(148, 163, 184, 0.065) 1px, transparent 1px),
            linear-gradient(to bottom, rgba(148, 163, 184, 0.065) 1px, transparent 1px)
          `,
          backgroundSize: `${cell}px ${cell}px`,
          transform: `translate3d(${offsetX.toFixed(2)}px, ${offsetY.toFixed(2)}px, 0)`,
        }}
      />

      {/* Subtle corner vignette framing */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          boxShadow: "inset 0 0 180px rgba(0, 0, 0, 0.65)",
        }}
      />
    </AbsoluteFill>
  );
};
