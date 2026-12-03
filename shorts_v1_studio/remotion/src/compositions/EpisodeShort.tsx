import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { DynamicCaptions } from "../components/DynamicCaptions";
import { StudioBackdrop } from "../components/StudioBackdrop";
import { TopHud } from "../components/TopHud";
import { VisualStage } from "../components/VisualStage";
import { COLORS, FONTS } from "../theme";
import { TimelineData } from "../types";

export type EpisodeShortProps = {
  timeline: TimelineData;
};

export const EpisodeShort: React.FC<EpisodeShortProps> = ({ timeline }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  const currentBeat =
    timeline.beats.find((b) => t >= b.start_sec && t < b.end_sec) ??
    timeline.beats[timeline.beats.length - 1];

  return (
    <AbsoluteFill style={{ backgroundColor: COLORS.bg }}>
      <Audio src={staticFile("episode/master_audio.wav")} />
      <StudioBackdrop arc={currentBeat.arc} />
      <TopHud
        beats={timeline.beats}
        currentBeat={currentBeat}
        totalDurationSec={timeline.total_duration_sec}
      />

      {timeline.beats.map((beat, idx) => {
        const from = idx === 0 ? 0 : Math.round(beat.start_sec * fps);
        const nextBeat = timeline.beats[idx + 1];
        const endFrame = nextBeat ? Math.round(nextBeat.start_sec * fps) : timeline.total_frames;
        const durationInFrames = Math.max(1, endFrame - from);

        return (
          <Sequence key={beat.id} from={from} durationInFrames={durationInFrames} premountFor={20}>
            <BeatStageWrapper beat={beat} beatDurationFrames={durationInFrames} beatStartFrame={from} layout="short" />
          </Sequence>
        );
      })}

      <DynamicCaptions phrases={timeline.phrases} arc={currentBeat.arc} />

      <div
        style={{
          position: "absolute",
          bottom: 118,
          left: 0,
          right: 0,
          display: "flex",
          justifyContent: "center",
          pointerEvents: "none",
          zIndex: 25,
        }}
      >
        <div
          style={{
            fontFamily: FONTS.mono,
            fontSize: 17,
            fontWeight: 600,
            letterSpacing: "0.12em",
            color: "rgba(148, 163, 184, 0.55)",
            textTransform: "uppercase",
          }}
        >
          {timeline.series.toUpperCase()}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const EpisodeLong: React.FC<EpisodeShortProps> = ({ timeline }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  const currentBeat =
    timeline.beats.find((b) => t >= b.start_sec && t < b.end_sec) ??
    timeline.beats[timeline.beats.length - 1];

  return (
    <AbsoluteFill style={{ backgroundColor: COLORS.bg }}>
      <Audio src={staticFile("episode/master_audio.wav")} />
      <StudioBackdrop arc={currentBeat.arc} />
      <TopHud
        beats={timeline.beats}
        currentBeat={currentBeat}
        totalDurationSec={timeline.total_duration_sec}
      />

      {timeline.beats.map((beat, idx) => {
        const from = idx === 0 ? 0 : Math.round(beat.start_sec * fps);
        const nextBeat = timeline.beats[idx + 1];
        const endFrame = nextBeat ? Math.round(nextBeat.start_sec * fps) : timeline.total_frames;
        const durationInFrames = Math.max(1, endFrame - from);

        return (
          <Sequence key={beat.id} from={from} durationInFrames={durationInFrames} premountFor={20}>
            <BeatStageWrapper beat={beat} beatDurationFrames={durationInFrames} beatStartFrame={from} layout="long" />
          </Sequence>
        );
      })}

      {/* Clean Lower-Third Captions for 16:9 Long-Form */}
      <div style={{ position: "absolute", left: 0, right: 0, bottom: -240, transform: "scale(0.84)" }}>
        <DynamicCaptions phrases={timeline.phrases} arc={currentBeat.arc} />
      </div>
    </AbsoluteFill>
  );
};

const BeatStageWrapper: React.FC<{
  beat: TimelineData["beats"][number];
  beatDurationFrames: number;
  beatStartFrame: number;
  layout: "short" | "long";
}> = ({ beat, beatDurationFrames, beatStartFrame, layout }) => {
  const localFrame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const globalTimeSec = (beatStartFrame + localFrame) / fps;

  return (
    <VisualStage
      beat={beat}
      localFrame={localFrame}
      beatDurationFrames={beatDurationFrames}
      globalTimeSec={globalTimeSec}
      layout={layout}
    />
  );
};
