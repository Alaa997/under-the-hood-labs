import React from "react";
import { Highlight, themes } from "prism-react-renderer";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";
import { COLORS, SPRING_CONFIG } from "../brand";

export interface CodeDiffWindowProps {
  filename: string;
  language: string;
  code: string;
  activeLines?: number[];
  errorLines?: number[];
  addedLines?: number[];
  badgeText?: string;
  badgeVariant?: "cyan" | "emerald" | "crimson" | "amber";
  enterFrame?: number;
}

const BADGE_COLORS = {
  cyan: COLORS.accent_primary_cyan,
  emerald: COLORS.accent_success_emerald,
  crimson: COLORS.accent_error_crimson,
  amber: COLORS.accent_warning_amber,
};

export const CodeDiffWindow: React.FC<CodeDiffWindowProps> = ({
  filename,
  language,
  code,
  activeLines = [],
  errorLines = [],
  addedLines = [],
  badgeText,
  badgeVariant = "cyan",
  enterFrame = 0,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const progress = spring({
    frame: Math.max(0, frame - enterFrame),
    fps,
    config: SPRING_CONFIG,
  });

  const accent = BADGE_COLORS[badgeVariant];

  return (
    <div
      style={{
        width: "100%",
        backgroundColor: COLORS.surface_elevated,
        borderRadius: 18,
        border: `1.5px solid ${COLORS.surface_border}`,
        boxShadow: `0 22px 60px rgba(0, 0, 0, 0.65), 0 0 28px ${accent}22`,
        overflow: "hidden",
        transform: `translateY(${(1 - progress) * 28}px) scale(${0.96 + progress * 0.04})`,
        opacity: progress,
      }}
    >
      {/* Window Chrome Header */}
      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          padding: "14px 20px",
          backgroundColor: "#0F1627",
          borderBottom: `1px solid ${COLORS.surface_border}`,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <span style={{ width: 12, height: 12, borderRadius: "50%", backgroundColor: "#EF4444" }} />
          <span style={{ width: 12, height: 12, borderRadius: "50%", backgroundColor: "#F59E0B" }} />
          <span style={{ width: 12, height: 12, borderRadius: "50%", backgroundColor: "#10B981" }} />
          <span
            style={{
              marginLeft: 10,
              fontFamily: '"JetBrains Mono", monospace',
              fontWeight: 700,
              fontSize: 20,
              color: COLORS.text_secondary,
            }}
          >
            {filename}
          </span>
        </div>
        {badgeText && (
          <span
            style={{
              padding: "4px 12px",
              borderRadius: 8,
              backgroundColor: `${accent}22`,
              border: `1px solid ${accent}`,
              color: accent,
              fontFamily: '"JetBrains Mono", monospace',
              fontWeight: 700,
              fontSize: 16,
            }}
          >
            {badgeText}
          </span>
        )}
      </div>

      {/* Syntax-Highlighted Code Body */}
      <div style={{ padding: "18px 20px" }}>
        <Highlight theme={themes.nightOwl} code={code.trim()} language={language}>
          {({ tokens, getLineProps, getTokenProps }) => (
            <pre
              style={{
                margin: 0,
                fontFamily: '"JetBrains Mono", monospace',
                fontSize: 22,
                lineHeight: 1.5,
                fontVariantLigatures: "normal",
                whiteSpace: "pre-wrap",
              }}
            >
              {tokens.map((line, i) => {
                const lineNum = i + 1;
                const isErr = errorLines.includes(lineNum);
                const isAdd = addedLines.includes(lineNum);
                const isAct = activeLines.includes(lineNum);

                let bg = "transparent";
                let borderLeft = "3px solid transparent";
                if (isErr) {
                  bg = "rgba(239, 68, 68, 0.20)";
                  borderLeft = `3px solid ${COLORS.accent_error_crimson}`;
                } else if (isAdd) {
                  bg = "rgba(16, 185, 129, 0.18)";
                  borderLeft = `3px solid ${COLORS.accent_success_emerald}`;
                } else if (isAct) {
                  bg = "rgba(0, 229, 255, 0.14)";
                  borderLeft = `3px solid ${COLORS.accent_primary_cyan}`;
                }

                return (
                  <div
                    key={i}
                    {...getLineProps({ line })}
                    style={{
                      display: "flex",
                      padding: "3px 10px",
                      borderRadius: 6,
                      backgroundColor: bg,
                      borderLeft,
                    }}
                  >
                    <span
                      style={{
                        width: 34,
                        userSelect: "none",
                        color: COLORS.text_secondary,
                        opacity: 0.55,
                        marginRight: 10,
                      }}
                    >
                      {lineNum}
                    </span>
                    <span>
                      {line.map((token, key) => (
                        <span key={key} {...getTokenProps({ token })} />
                      ))}
                    </span>
                  </div>
                );
              })}
            </pre>
          )}
        </Highlight>
      </div>
    </div>
  );
};
