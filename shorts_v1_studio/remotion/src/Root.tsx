import React from "react";
import { Composition, Still } from "remotion";
import timelineJson from "./data/timeline.json";
import { EpisodeLong, EpisodeShort } from "./compositions/EpisodeShort";
import { EpisodeThumbnail } from "./compositions/EpisodeThumbnail";
import { TimelineData } from "./types";

const timeline = timelineJson as unknown as TimelineData;

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="EpisodeShort"
        component={EpisodeShort}
        durationInFrames={timeline.total_frames}
        fps={timeline.target_fps}
        width={1080}
        height={1920}
        defaultProps={{ timeline }}
      />
      <Composition
        id="EpisodeLong"
        component={EpisodeLong}
        durationInFrames={timeline.total_frames}
        fps={timeline.target_fps}
        width={1920}
        height={1080}
        defaultProps={{ timeline }}
      />
      <Still
        id="EpisodeThumbnail"
        component={EpisodeThumbnail}
        width={1280}
        height={720}
        defaultProps={{ timeline }}
      />
    </>
  );
};
