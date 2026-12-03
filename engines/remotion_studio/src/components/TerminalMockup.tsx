import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { COLORS } from "../brand";

export interface TerminalLine {
  text: string;
  color?: string;
  appearAtSec: number;
  isCommand?: boolean;
}

export interface TerminalMockupProps {
  title?: string;
  lines: TerminalLine[];
}

export const TerminalMockup: React.FC<TerminalMockupProps> = ({
  title = "zsh — studio-prod",
  lines,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const nowSec = frame / fps;
  const cursorVisible = Math.floor(frame / 18) % 2 === 0;

  return (
    <div
      style={{
        width: "100%",
        backgroundColor: "#0A0E17",
        borderRadius: 16,
        border: `1.5px solid ${COLORS.surface_border}`,
        boxShadow: "0 20px 55px rgba(0, 0, 0, 0.7)",
        overflow: "hidden",
      }}
    >
      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: 10,
          padding: "12px 18px",
          backgroundColor: "#131B2E",
          borderBottom: `1px solid ${COLORS.surface_border}`,
        }}
      >
        <span style={{ width: 11, height: 11, borderRadius: "50%", backgroundColor: "#EF4444" }} />
        <span style={{ width: 11, height: 11, borderRadius: "50%", backgroundColor: "#F59E0B" }} />
        <span style={{ width: 11, height: 11, borderRadius: "50%", backgroundColor: "#10B981" }} />
        <span
          style={{
            marginLeft: 8,
            fontFamily: '"JetBrains Mono", monospace',
            fontSize: 18,
            color: COLORS.text_secondary,
          }}
        >
          {title}
        </span>
      </div>
      <div
        style={{
          padding: "18px 20px",
          fontFamily: '"JetBrains Mono", monospace',
          fontSize: 21,
          lineHeight: 1.55,
          minHeight: 220,
        }}
      >
        {lines
          .filter((l) => nowSec >= l.appearAtSec)
          .map((line, idx) => {
            const elapsed = nowSec - line.appearAtSec;
            const visibleText = line.isCommand
              ? line.text.slice(0, Math.max(1, Math.floor(elapsed * 32)))
              : line.text;
            return (
              <div key={idx} style={{ color: line.color || COLORS.text_primary, marginBottom: 6 }}>
                {line.isCommand && (
                  <span style={{ color: COLORS.accent_primary_cyan, marginRight: 10 }}>$</span>
                )}
                {visibleText}
              </div>
            );
          })}
        <span
          style={{
            display: "inline-block",
            width: 12,
            height: 24,
            backgroundColor: COLORS.accent_primary_cyan,
            opacity: cursorVisible ? 1 : 0,
            verticalAlign: "middle",
          }}
        />
      </div>
    </div>
  );
};
