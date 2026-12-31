import { Inter, Noto_Naskh_Arabic, Noto_Nastaliq_Urdu, Space_Grotesk } from "next/font/google";

const spaceGrotesk = Space_Grotesk({
  subsets: ["latin"],
  variable: "--font-family-space-grotesk",
});

const inter = Inter({ subsets: ["latin"], variable: "--font-family-inter" });

// Not preloaded: browsers fetch these only on pages that contain Urdu text.
const notoNastaliqUrdu = Noto_Nastaliq_Urdu({
  subsets: ["arabic"],
  variable: "--font-family-noto-nastaliq-urdu",
  preload: false,
});

const notoNaskhArabic = Noto_Naskh_Arabic({
  subsets: ["arabic"],
  variable: "--font-family-noto-naskh-arabic",
  preload: false,
});

export const fontVariables = [spaceGrotesk, inter, notoNastaliqUrdu, notoNaskhArabic]
  .map((font) => font.variable)
  .join(" ");
