export interface AlignedWord {
  word: string;
  start: number;
  end: number;
  highlight?: boolean;
  beat_id?: string;
}

export interface CaptionPhrase {
  text: string;
  start: number;
  end: number;
  words: AlignedWord[];
}

export interface ThumbnailSpec {
  badge: string;
  headline_lines: string[];
  accent_line_index: number;
  subheadline: string;
  top_card_text: string;
  bottom_card_title: string;
  bottom_card_line1: string;
  bottom_card_line2: string;
}

export interface EpisodeBeat {
  id: string;
  index: number;
  arc: "hook" | "agitation" | "mechanism" | "payoff" | "cta_loop";
  chapter: string;
  tts_text: string;
  caption_text: string;
  visual_scene: string;
  visual_template?: string;
  visual_data?: Record<string, any>;
  sfx: string;
  camera_motion: "punch_in" | "zoom_in" | "zoom_out" | "pan_right" | "hold_float";
  highlight_terms: string[];
  start_sec: number;
  speech_end_sec: number;
  end_sec: number;
  speech_duration_sec: number;
  duration_sec: number;
  words: AlignedWord[];
  phrases: CaptionPhrase[];
}

export interface TimelineData {
  episode_id: string;
  idea?: string;
  title: string;
  series: string;
  playlist_level: string;
  format: string;
  target_fps: number;
  resolution: [number, number];
  total_duration_sec: number;
  total_frames: number;
  thumbnail?: ThumbnailSpec;
  beats: EpisodeBeat[];
  words: AlignedWord[];
  phrases: CaptionPhrase[];
}
