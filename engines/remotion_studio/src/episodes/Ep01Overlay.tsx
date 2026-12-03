import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { COLORS, SAFE_ZONES, SPRING_CONFIG } from "../brand";
import { CodeDiffWindow } from "../components/CodeDiffWindow";
import { GlassCtaCard } from "../components/GlassCtaCard";
import { KineticCaptions, WordTimestamp } from "../components/KineticCaptions";

export type Ep01OverlayProps = {
  words: WordTimestamp[];
  toolsListStartSec: number;
  schemasStartSec: number;
  toolsCallStartSec: number;
  structuredStartSec: number;
  nuanceStartSec: number;
  payoffStartSec: number;
  ctaStartSec: number;
  durationSec: number;
};

const TOOLS_LIST_JSON = `{
  "jsonrpc": "2.0",
  "method": "tools/list",
  "result": { "tools": ["query_postgres", "github_pr"] }
}`;

const TOOLS_CALL_JSON = `{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "params": { "name": "query_postgres", "args": { "limit": 5 } }
}`;

export const Ep01Overlay: React.FC<Ep01OverlayProps> = ({
  words,
  toolsListStartSec,
  schemasStartSec,
  toolsCallStartSec,
  structuredStartSec,
  nuanceStartSec,
  payoffStartSec,
  ctaStartSec,
  durationSec,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const nowSec = frame / fps;
  const pv = SAFE_ZONES.primary_visual_canvas;

  const showToolsList = nowSec >= toolsListStartSec - 0.15 && nowSec < toolsCallStartSec - 0.1;
  const showToolsCall = nowSec >= toolsCallStartSec - 0.1 && nowSec < nuanceStartSec - 0.15;
  const showPayoffBadge = nowSec >= payoffStartSec - 0.1 && nowSec < durationSec;
  const showCta = nowSec >= ctaStartSec - 0.1 && nowSec < durationSec;

  // Dynamic line-by-line spotlight for tools/list
  const listActiveLines =
    nowSec < toolsListStartSec + 1.0
      ? [2, 3]
      : nowSec < schemasStartSec
        ? [3]
        : [];
  const listAddedLines = nowSec >= schemasStartSec ? [4] : [];

  // Dynamic line-by-line spotlight for tools/call
  const callActiveLines =
    nowSec < toolsCallStartSec + 1.4
      ? [3]
      : nowSec < structuredStartSec
        ? [4]
        : [];
  const callAddedLines = nowSec >= structuredStartSec ? [3, 4] : [];

  const payoffSpring = showPayoffBadge
    ? spring({
        frame: Math.max(0, frame - Math.round(payoffStartSec * fps)),
        fps,
        config: SPRING_CONFIG,
      })
    : 0;

  // Gentle fade-out on JSON panel right before nuance beat
  const callExitFade =
    nowSec > nuanceStartSec - 0.55
      ? interpolate(nowSec, [nuanceStartSec - 0.55, nuanceStartSec - 0.15], [1, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      : 1;

  return (
    <AbsoluteFill style={{ backgroundColor: "transparent" }}>
      {/* Beat 3B: JSON-RPC tools/list live code card inside safe canvas lower-mid */}
      {showToolsList && (
        <div
          style={{
            position: "absolute",
            left: pv.x_min,
            top: 860,
            width: pv.width,
          }}
        >
          <CodeDiffWindow
            filename="mcp-wire :: tools/list"
            language="json"
            code={TOOLS_LIST_JSON}
            activeLines={listActiveLines}
            addedLines={listAddedLines}
            badgeText={nowSec >= schemasStartSec ? "LIVE JSON SCHEMA" : "JSON-RPC 2.0"}
            badgeVariant={nowSec >= schemasStartSec ? "emerald" : "cyan"}
            enterFrame={Math.round((toolsListStartSec - 0.15) * fps)}
          />
        </div>
      )}

      {/* Beat 3C: JSON-RPC tools/call live execution payload */}
      {showToolsCall && (
        <div
          style={{
            position: "absolute",
            left: pv.x_min,
            top: 860,
            width: pv.width,
            opacity: callExitFade,
          }}
        >
          <CodeDiffWindow
            filename="mcp-wire :: tools/call"
            language="json"
            code={TOOLS_CALL_JSON}
            activeLines={callActiveLines}
            addedLines={callAddedLines}
            badgeText={nowSec >= structuredStartSec ? "200 STRUCTURED" : "VALIDATED CALL"}
            badgeVariant={nowSec >= structuredStartSec ? "emerald" : "amber"}
            enterFrame={Math.round((toolsCallStartSec - 0.1) * fps)}
          />
        </div>
      )}

      {/* Beat 4: Speed / Scale Comparison Badge */}
      {showPayoffBadge && (
        <div
          style={{
            position: "absolute",
            left: pv.x_min,
            top: 855,
            width: pv.width,
            padding: "18px 26px",
            borderRadius: 18,
            backgroundColor: "rgba(19, 27, 46, 0.94)",
            border: `2px solid ${COLORS.accent_success_emerald}`,
            boxShadow: `0 18px 46px rgba(0, 0, 0, 0.65), 0 0 32px ${COLORS.accent_success_emerald}2A`,
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            opacity: payoffSpring,
            transform: `translateY(${(1 - payoffSpring) * 24}px) scale(${0.96 + payoffSpring * 0.04})`,
          }}
        >
          <span
            style={{
              fontFamily: '"Space Grotesk", sans-serif',
              fontWeight: 800,
              fontSize: 30,
              color: COLORS.text_primary,
            }}
          >
            1 Standard Protocol
          </span>
          <span
            style={{
              fontFamily: '"JetBrains Mono", monospace',
              fontWeight: 700,
              fontSize: 28,
              color: COLORS.accent_success_emerald,
            }}
          >
            → Infinite Tools
          </span>
        </div>
      )}

      {/* Beat 4: Glassmorphic Lead Magnet CTA Card (3.5s duration cleanly above captions) */}
      {showCta && (
        <GlassCtaCard
          kicker="FREE PINNED GITHUB REPO"
          headline="MCP Starter Server"
          subtext="Python + TypeScript JSON-RPC 2.0 Template"
          accentColor={COLORS.accent_primary_cyan}
          enterSec={ctaStartSec}
          exitSec={Math.min(durationSec - 0.1, ctaStartSec + 4.2)}
          transparent={true}
        />
      )}

      {/* Word-synced Safe-Zone Kinetic Captions */}
      <KineticCaptions words={words} maxWordsPerChunk={3} transparent={true} />
    </AbsoluteFill>
  );
};
