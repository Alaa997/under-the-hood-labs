import React from "react";
import { interpolate, OffthreadVideo, spring, staticFile, useVideoConfig } from "remotion";
import { ARC_ACCENT, COLORS, FONTS } from "../theme";
import { EpisodeBeat } from "../types";
import { HookIspEyeScene, HookMythScene } from "./scenes/HookScenes";
import {
  CdnMultitenantScene,
  PacketDiffEncryptedScene,
  TwistSplitScene,
  WiresharkSniScene,
} from "./scenes/ProtocolScenes";
import {
  CtaLoopCardScene,
  EchEnvelopeDiffScene,
  TerminalVerifyEchScene,
  UpgradeBannerScene,
} from "./scenes/PayoffScenes";
import {
  CodeDiffTemplate,
  CtaCardTemplate,
  InspectorTemplate,
  LiveFeedTemplate,
  SplitContrastTemplate,
  StepsRoadmapTemplate,
  TerminalTemplate,
  TitleHookTemplate,
} from "./universal/UniversalScenes";

interface Props {
  beat: EpisodeBeat;
  localFrame: number;
  beatDurationFrames: number;
  globalTimeSec: number;
  layout?: "short" | "long";
}

const LEGACY_MANIM_SCENES = new Set([
  "manim_http_plaintext",
  "manim_tls_tunnel",
  "manim_dns_leak",
  "manim_sni_leak",
  "manim_doh_fix",
  "manim_ech_fix",
]);

export const VisualStage: React.FC<Props> = ({
  beat,
  localFrame,
  beatDurationFrames,
  globalTimeSec,
  layout = "short",
}) => {
  const { fps } = useVideoConfig();
  const accent = ARC_ACCENT[beat.arc] ?? COLORS.cyan;
  const progress = Math.min(1, Math.max(0, localFrame / Math.max(beatDurationFrames, 1)));

  const enter = spring({
    frame: localFrame,
    fps,
    config: { damping: 16, stiffness: 210, mass: 0.8 },
  });

  let camScale = 1.0;
  let camX = 0;
  let camY = 0;
  if (beat.camera_motion === "punch_in") {
    camScale = interpolate(enter, [0, 1], [1.08, 1.01]) + progress * 0.03;
  } else if (beat.camera_motion === "zoom_in") {
    camScale = 1.0 + progress * 0.045;
  } else if (beat.camera_motion === "zoom_out") {
    camScale = 1.05 - progress * 0.045;
  } else if (beat.camera_motion === "pan_right") {
    camScale = 1.03;
    camX = interpolate(progress, [0, 1], [-10, 10]);
  } else {
    camY = Math.sin(progress * Math.PI * 2) * 5;
  }

  const activeHighlightWord = beat.words.find(
    (w) => w.highlight && globalTimeSec >= w.start - 0.06 && globalTimeSec <= w.end + 0.12
  );
  const glowIntensity = activeHighlightWord ? 0.52 : 0.22;

  const isManim =
    Boolean(beat.visual_template?.startsWith("manim_")) ||
    LEGACY_MANIM_SCENES.has(beat.visual_scene);

  const renderContent = () => {
    if (isManim) {
      return (
        <div style={{ width: "100%", height: "100%", position: "relative", overflow: "hidden" }}>
          <OffthreadVideo
            src={staticFile(`episode/manim/${beat.visual_scene}.mp4`)}
            style={{ width: "100%", height: "100%", objectFit: "cover" }}
            muted
          />
          <div
            style={{
              position: "absolute",
              bottom: 20,
              right: 22,
              fontFamily: FONTS.mono,
              fontSize: 15,
              fontWeight: 700,
              color: COLORS.textMuted,
              backgroundColor: "rgba(7, 11, 20, 0.78)",
              padding: "6px 12px",
              borderRadius: 10,
              border: `1px solid ${accent}44`,
            }}
          >
            MANIM VECTOR · 60 FPS
          </div>
        </div>
      );
    }

    const uProps = { beat, localFrame, globalTimeSec, isLong: layout === "long" };
    // 1. Universal Data-Driven Templates (used by generate.py for ANY topic)
    switch (beat.visual_template) {
      case "title_hook":
        return <TitleHookTemplate {...uProps} />;
      case "live_feed":
        return <LiveFeedTemplate {...uProps} />;
      case "code_diff":
        return <CodeDiffTemplate {...uProps} />;
      case "split_contrast":
        return <SplitContrastTemplate {...uProps} />;
      case "inspector":
        return <InspectorTemplate {...uProps} />;
      case "terminal":
        return <TerminalTemplate {...uProps} />;
      case "steps_roadmap":
        return <StepsRoadmapTemplate {...uProps} />;
      case "cta_card":
        return <CtaCardTemplate {...uProps} />;
    }

    // 2. Backwards-compatible legacy Episode 01 bespoke scenes
    switch (beat.visual_scene) {
      case "hook_myth":
        return <HookMythScene {...uProps} />;
      case "hook_isp_eye":
        return <HookIspEyeScene {...uProps} />;
      case "packet_diff_encrypted":
        return <PacketDiffEncryptedScene {...uProps} />;
      case "twist_split":
        return <TwistSplitScene {...uProps} />;
      case "wireshark_sni_inspect":
        return <WiresharkSniScene {...uProps} />;
      case "cdn_multitenant":
        return <CdnMultitenantScene {...uProps} />;
      case "upgrade_banner":
        return <UpgradeBannerScene {...uProps} />;
      case "ech_envelope_diff":
        return <EchEnvelopeDiffScene {...uProps} />;
      case "terminal_verify_ech":
        return <TerminalVerifyEchScene {...uProps} />;
      case "cta_loop_card":
        return <CtaLoopCardScene {...uProps} />;
      default:
        return <TitleHookTemplate {...uProps} />;
    }
  };

  const containerBox: React.CSSProperties =
    layout === "long"
      ? {
          position: "absolute",
          top: 132,
          left: 88,
          right: 88,
          bottom: 168,
          borderRadius: 28,
        }
      : {
          position: "absolute",
          top: 215,
          left: 40,
          right: 40,
          height: 1000,
          borderRadius: 34,
        };

  return (
    <div
      style={{
        ...containerBox,
        overflow: "hidden",
        backgroundColor: "rgba(7, 11, 20, 0.76)",
        border: `2px solid ${activeHighlightWord ? accent : `${accent}55`}`,
        boxShadow: `0 26px 70px rgba(0, 0, 0, 0.7), 0 0 ${activeHighlightWord ? 48 : 26}px ${accent}${Math.round(
          glowIntensity * 255
        )
          .toString(16)
          .padStart(2, "0")}`,
        opacity: Math.min(1, enter * 1.6),
        transform: `translateY(${(1 - enter) * 20}px)`,
      }}
    >
      <div
        style={{
          width: "100%",
          height: "100%",
          transform: `scale(${camScale}) translate(${camX}px, ${camY}px)`,
          transformOrigin: "center center",
        }}
      >
        {renderContent()}
      </div>

      {activeHighlightWord && (
        <div
          style={{
            position: "absolute",
            top: 20,
            right: 22,
            padding: "7px 16px",
            borderRadius: 999,
            backgroundColor: `${accent}28`,
            border: `1.5px solid ${accent}`,
            fontFamily: FONTS.mono,
            fontSize: 17,
            fontWeight: 800,
            color: "#FFFFFF",
            letterSpacing: "0.04em",
            boxShadow: `0 0 18px ${accent}66`,
          }}
        >
          ⚡ {activeHighlightWord.word.replace(/^[.,?!:()]+|[.,?!:()]+$/g, "")}
        </div>
      )}
    </div>
  );
};
