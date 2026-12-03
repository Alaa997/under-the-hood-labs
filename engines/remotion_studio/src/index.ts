import "./styles.css";
import { registerRoot } from "remotion";
import { loadStudioFonts } from "./fonts";
import { RemotionRoot } from "./Root";

loadStudioFonts();
registerRoot(RemotionRoot);
