import config from "../project.config.json";

const SIZES: Record<string, { width: number; height: number }> = {
  "9x16": { width: 1080, height: 1920 },
  "16x9": { width: 1920, height: 1080 },
  "1x1": { width: 1080, height: 1080 },
};

export const FPS: number = config.fps;
export const SIZE = SIZES[config.format] ?? SIZES["9x16"];
export const PROJECT = config;
