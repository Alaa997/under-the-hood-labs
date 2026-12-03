import React from "react";
import { AbsoluteFill, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Lock, ShieldAlert, ShieldCheck } from "lucide-react";
import { COLORS, SAFE_ZONES, SPRING_CONFIG } from "../brand";

export type InspectorRow = {
  key: string;
  value: string;
  state: "safe" | "warning" | "danger" | "info";
};

export type BrowserDevToolsProps = {
  url: string;
  padlockStatus: "secure" | "warning" | "spoofed";
  panelTitle: string;
  rows: InspectorRow[];
  transparent?: boolean;
};

const STATE_COLOR: Record<InspectorRow["state"], string> = {
  safe: COLORS.accent_success_emerald,
  warning: COLORS.accent_warning_amber,
  danger: COLORS.accent_error_crimson,
  info: COLORS.accent_primary_cyan,
};

export const BrowserDevTools: React.FC<BrowserDevToolsProps> = ({
  url,
  padlockStatus,
  panelTitle,
  rows,
  transparent = true,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pv = SAFE_ZONES.primary_visual_canvas;
  const enter = spring({ frame, fps, config: SPRING_CONFIG });

  const lockColor =
    padlockStatus === "secure"
      ? COLORS.accent_success_emerald
      : padlockStatus === "warning"
        ? COLORS.accent_warning_amber
        : COLORS.accent_error_crimson;

  return (
    <AbsoluteFill style={{ backgroundColor: transparent ? "transparent" : COLORS.background_deep }}>
      <div
        style={{
          position: "absolute",
          left: pv.x_min,
          top: pv.y_min + 40,
          width: pv.width,
          backgroundColor: COLORS.surface_elevated,
          borderRadius: 20,
          border: `1.5px solid ${COLORS.surface_border}`,
          boxShadow: "0 24px 70px rgba(0, 0, 0, 0.72)",
          overflow: "hidden",
          transform: `translateY(${(1 - enter) * 32}px)`,
          opacity: enter,
        }}
      >
        {/* Browser Address Bar */}
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 14,
            padding: "16px 22px",
            backgroundColor: "#0D1322",
            borderBottom: `1px solid ${COLORS.surface_border}`,
          }}
        >
          {padlockStatus === "secure" ? (
            <ShieldCheck size={28} color={lockColor} />
          ) : padlockStatus === "warning" ? (
            <Lock size={28} color={lockColor} />
          ) : (
            <ShieldAlert size={28} color={lockColor} />
          )}
          <div
            style={{
              flex: 1,
              padding: "10px 18px",
              borderRadius: 12,
              backgroundColor: COLORS.background_deep,
              border: `1px solid ${lockColor}66`,
              fontFamily: '"JetBrains Mono", monospace',
              fontSize: 22,
              color: COLORS.text_primary,
              overflow: "hidden",
              textOverflow: "ellipsis",
              whiteSpace: "nowrap",
            }}
          >
            {url}
          </div>
        </div>

        {/* DevTools Panel */}
        <div style={{ padding: "22px 24px" }}>
          <div
            style={{
              fontFamily: '"Space Grotesk", sans-serif',
              fontWeight: 700,
              fontSize: 22,
              color: COLORS.accent_primary_cyan,
              marginBottom: 16,
              letterSpacing: "0.03em",
              textTransform: "uppercase",
            }}
          >
            {panelTitle}
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
            {rows.map((row, i) => {
              const rowSpring = spring({
                frame: Math.max(0, frame - (i + 1) * 8),
                fps,
                config: SPRING_CONFIG,
              });
              const c = STATE_COLOR[row.state];
              return (
                <div
                  key={i}
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                    padding: "14px 18px",
                    borderRadius: 12,
                    backgroundColor: "#0B0F19",
                    borderLeft: `4px solid ${c}`,
                    opacity: rowSpring,
                    transform: `translateX(${(1 - rowSpring) * 18}px)`,
                  }}
                >
                  <span
                    style={{
                      fontFamily: '"JetBrains Mono", monospace',
                      fontSize: 20,
                      color: COLORS.text_secondary,
                    }}
                  >
                    {row.key}
                  </span>
                  <span
                    style={{
                      fontFamily: '"JetBrains Mono", monospace',
                      fontWeight: 700,
                      fontSize: 20,
                      color: c,
                    }}
                  >
                    {row.value}
                  </span>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
