import type { Config } from "tailwindcss";

// Strict Non-Blue Palette per UIUX.md & UIUX_Recommended.md
const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          50: "#EEFBF3",
          100: "#D5F5E1",
          200: "#AEEAC5",
          300: "#79D9A2",
          400: "#42BE7B",
          500: "#1F9D5D",
          600: "#15803D",
          700: "#166534",
          800: "#14532D",
          900: "#0F3F22",
        },
        ivory: {
          50: "#FDFCF9",
          100: "#FAF7F2",
          200: "#F3EDE2",
          300: "#E8DEC9",
        },
        accent: {
          50: "#FFFBEB",
          100: "#FEF3C7",
          200: "#FDE68A",
          400: "#F59E0B",
          500: "#D97706",
          600: "#B45309",
          700: "#92400E",
        },
        ink: {
          DEFAULT: "#1F2933",
          muted: "#52606D",
          subtle: "#7B8794",
        },
        border: {
          subtle: "#E4E0D8",
          strong: "#CBD2D9",
        },
        danger: {
          50: "#FEF2F2",
          600: "#DC2626",
          700: "#B91C1C",
        },
      },
      fontFamily: {
        sans: ["var(--font-inter)", "var(--font-bengali)", "system-ui", "sans-serif"],
        bengali: ["var(--font-bengali)", "var(--font-inter)", "sans-serif"],
      },
    },
  },
  plugins: [],
};

export default config;
