export const DEFAULT_THEME = {
  name: "Meu tema",
  font_family: "system",
  accent_color: "#8b5cf6",
  background_color: "#0b0b0b",
  surface_color: "#101010",
  text_color: "#f5f5f5",
};

const FONT_STACKS = {
  system: 'system-ui, -apple-system, "Segoe UI", sans-serif',
  sans: 'Arial, "Helvetica Neue", sans-serif',
  serif: 'Georgia, "Times New Roman", serif',
  mono: 'ui-monospace, SFMono-Regular, Menlo, Consolas, monospace',
};

function colorToRgb(color) {
  if (typeof color !== "string" || !/^#[0-9a-f]{6}$/i.test(color)) return null;
  return color.slice(1).match(/.{2}/g).map((part) => parseInt(part, 16));
}

function contrastColor([red, green, blue]) {
  const luminance = [red, green, blue]
    .map((channel) => {
      const normalized = channel / 255;
      return normalized <= 0.03928
        ? normalized / 12.92
        : ((normalized + 0.055) / 1.055) ** 2.4;
    })
    .reduce((total, channel, index) => total + channel * [0.2126, 0.7152, 0.0722][index], 0);

  return luminance > 0.179 ? "#111111" : "#ffffff";
}

export function applyTheme(theme) {
  const safeTheme = { ...DEFAULT_THEME, ...(theme || {}) };
  const root = document.documentElement;
  const accentRgb = colorToRgb(safeTheme.accent_color);
  const backgroundRgb = colorToRgb(safeTheme.background_color);
  const surfaceRgb = colorToRgb(safeTheme.surface_color);
  const textRgb = colorToRgb(safeTheme.text_color);
  const fontStack = FONT_STACKS[safeTheme.font_family];

  if (accentRgb) {
    root.style.setProperty("--app-accent", safeTheme.accent_color);
    root.style.setProperty("--app-accent-rgb", accentRgb.join(", "));
    root.style.setProperty("--app-accent-contrast", contrastColor(accentRgb));
    root.style.setProperty("--bs-primary", safeTheme.accent_color);
    root.style.setProperty("--bs-primary-rgb", accentRgb.join(", "));
    root.style.setProperty("--bs-link-color", safeTheme.accent_color);
    root.style.setProperty("--bs-link-hover-color", safeTheme.accent_color);
  }
  if (backgroundRgb) {
    root.style.setProperty("--app-background", safeTheme.background_color);
    root.style.setProperty("--bs-body-bg", safeTheme.background_color);
  }
  if (surfaceRgb) {
    root.style.setProperty("--app-surface", safeTheme.surface_color);
    root.style.setProperty("--bs-secondary-bg", safeTheme.surface_color);
  }
  if (textRgb) {
    root.style.setProperty("--app-text", safeTheme.text_color);
    root.style.setProperty("--bs-body-color", safeTheme.text_color);
    root.style.setProperty("--bs-body-color-rgb", textRgb.join(", "));
  }
  if (fontStack) {
    root.style.setProperty("--app-font-family", fontStack);
  }
}
