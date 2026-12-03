import brandTokens from "../../../config/brand_tokens.json";

export const BRAND = brandTokens;
export const COLORS = brandTokens.colors;
export const SAFE_ZONES = brandTokens.safe_zones;
export const CANVAS = brandTokens.canvas;
export const CAPTION_STYLE = brandTokens.captions;
export const MOTION = brandTokens.motion;

export const SPRING_CONFIG = {
  stiffness: brandTokens.motion.spring_default.stiffness,
  damping: brandTokens.motion.spring_default.damping,
  mass: brandTokens.motion.spring_default.mass,
};
