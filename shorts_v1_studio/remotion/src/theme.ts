import { loadFont as loadInter } from "@remotion/google-fonts/Inter";
import { loadFont as loadJetBrainsMono } from "@remotion/google-fonts/JetBrainsMono";

const inter = loadInter("normal", {
  weights: ["500", "600", "700", "800", "900"],
  subsets: ["latin"],
});

const jetbrains = loadJetBrainsMono("normal", {
  weights: ["500", "600", "700"],
  subsets: ["latin"],
});

export const FONTS = {
  sans: `${inter.fontFamily}, "Segoe UI", system-ui, sans-serif`,
  mono: `${jetbrains.fontFamily}, "Consolas", monospace`,
};

export const COLORS = {
  bg: "#070B14",
  bgElevated: "#0D1526",
  surface: "#111B2E",
  surfaceGlass: "rgba(15, 23, 42, 0.82)",
  border: "rgba(148, 163, 184, 0.18)",
  borderStrong: "rgba(148, 163, 184, 0.34)",
  text: "#F8FAFC",
  textMuted: "#94A3B8",
  cyan: "#38BDF8",
  emerald: "#10B981",
  crimson: "#F43F5E",
  amber: "#F59E0B",
  violet: "#A78BFA",
};

export const ARC_ACCENT: Record<string, string> = {
  hook: COLORS.crimson,
  agitation: COLORS.amber,
  mechanism: COLORS.crimson,
  payoff: COLORS.emerald,
  cta_loop: COLORS.cyan,
};
