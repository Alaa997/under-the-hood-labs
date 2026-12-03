import React from "react";
import { Composition } from "remotion";
import { CANVAS } from "./brand";
import { KineticCaptions } from "./components/KineticCaptions";
import { ThumbnailCard } from "./components/ThumbnailCard";
import { BrowserDevTools } from "./components/BrowserDevTools";
import { GlassCtaCard } from "./components/GlassCtaCard";
import { StudioBackdropLoop } from "./components/StudioBackdropLoop";
import { Ep01Overlay } from "./episodes/Ep01Overlay";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="KineticCaptionOverlay"
        component={KineticCaptions}
        durationInFrames={CANVAS.fps * 75}
        fps={CANVAS.fps}
        width={CANVAS.width}
        height={CANVAS.height}
        defaultProps={{
          words: [
            { word: "MCP", start: 0.1, end: 0.5, highlight: "cyan" as const },
            { word: "replaces", start: 0.5, end: 0.9 },
            { word: "fragile", start: 0.9, end: 1.3, highlight: "crimson" as const },
            { word: "API", start: 1.3, end: 1.6 },
            { word: "wrappers.", start: 1.6, end: 2.1, highlight: "amber" as const },
          ],
          maxWordsPerChunk: 3,
          transparent: true,
        }}
      />

      <Composition
        id="ThumbnailVertical"
        component={ThumbnailCard}
        durationInFrames={1}
        fps={CANVAS.fps}
        width={1080}
        height={1920}
        defaultProps={{
          episodeId: "EP-01",
          seriesTag: "AI AGENTS & PROTOCOLS",
          headlineTop: "MCP vs. APIs",
          headlineAccent: "THE N+M SHIFT",
          metricBadge: "N×M Wrappers → 1 Protocol",
        }}
      />

      <Composition
        id="ThumbnailLandscape"
        component={ThumbnailCard}
        durationInFrames={1}
        fps={CANVAS.fps}
        width={1280}
        height={720}
        defaultProps={{
          episodeId: "EP-01",
          seriesTag: "AI AGENTS & PROTOCOLS",
          headlineTop: "MCP vs. APIs",
          headlineAccent: "THE N+M SHIFT",
          metricBadge: "N×M Wrappers → 1 Protocol",
        }}
      />

      <Composition
        id="BrowserDevToolsOverlay"
        component={BrowserDevTools}
        durationInFrames={CANVAS.fps * 10}
        fps={CANVAS.fps}
        width={CANVAS.width}
        height={CANVAS.height}
        defaultProps={{
          url: "https://secret-site.com/private",
          padlockStatus: "secure" as const,
          panelTitle: "Network & TLS Inspector",
          rows: [
            { key: "DNS Query", value: "secret-site.com (PLAINTEXT)", state: "danger" as const },
            { key: "TLS SNI", value: "secret-site.com (VISIBLE)", state: "warning" as const },
            { key: "HTTP Path", value: "/private (ENCRYPTED)", state: "safe" as const },
          ],
        }}
      />

      <Composition
        id="GlassCtaCardOverlay"
        component={GlassCtaCard}
        durationInFrames={CANVAS.fps * 4}
        fps={CANVAS.fps}
        width={CANVAS.width}
        height={CANVAS.height}
        defaultProps={{
          kicker: "FREE PINNED REPO",
          headline: "MCP Starter Server",
          subtext: "Python + TypeScript JSON-RPC template in pinned comment",
          enterSec: 0,
          exitSec: 3.5,
          transparent: true,
        }}
      />

      <Composition
        id="StudioBackdropLoop"
        component={StudioBackdropLoop}
        durationInFrames={CANVAS.fps * 4}
        fps={CANVAS.fps}
        width={CANVAS.width}
        height={CANVAS.height}
      />

      <Composition
        id="Ep01Overlay"
        component={Ep01Overlay}
        durationInFrames={CANVAS.fps * 76}
        fps={CANVAS.fps}
        width={CANVAS.width}
        height={CANVAS.height}
        defaultProps={{
          words: [],
          toolsListStartSec: 30,
          schemasStartSec: 36,
          toolsCallStartSec: 44,
          structuredStartSec: 52,
          nuanceStartSec: 56,
          payoffStartSec: 63,
          ctaStartSec: 67,
          durationSec: 75,
        }}
      />
    </>
  );
};
