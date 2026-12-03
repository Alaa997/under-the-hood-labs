import { continueRender, delayRender, staticFile } from "remotion";

const FONT_SPECS: Array<{ family: string; file: string; weight: string }> = [
  { family: "JetBrains Mono", file: "fonts/JetBrainsMono-Medium.ttf", weight: "500" },
  { family: "JetBrains Mono", file: "fonts/JetBrainsMono-Bold.ttf", weight: "700" },
  { family: "Space Grotesk", file: "fonts/SpaceGrotesk-SemiBold.ttf", weight: "600" },
  { family: "Space Grotesk", file: "fonts/SpaceGrotesk-Bold.ttf", weight: "700" },
  { family: "Space Grotesk", file: "fonts/SpaceGrotesk-Bold.ttf", weight: "800" },
  { family: "Inter", file: "fonts/Inter-Medium.ttf", weight: "500" },
  { family: "Inter", file: "fonts/Inter-SemiBold.ttf", weight: "600" },
  { family: "Inter", file: "fonts/Inter-Bold.ttf", weight: "700" },
];

let loaded = false;

export function loadStudioFonts(): void {
  if (loaded || typeof document === "undefined" || typeof FontFace === "undefined") {
    return;
  }
  loaded = true;
  const handle = delayRender("Loading studio fonts (JetBrains Mono, Space Grotesk, Inter)");
  Promise.all(
    FONT_SPECS.map(async ({ family, file, weight }) => {
      const face = new FontFace(family, `url('${staticFile(file)}') format('truetype')`, {
        weight,
        style: "normal",
      });
      await face.load();
      document.fonts.add(face);
    })
  )
    .then(() => continueRender(handle))
    .catch((err) => {
      console.error("Failed loading studio fonts:", err);
      continueRender(handle);
    });
}
