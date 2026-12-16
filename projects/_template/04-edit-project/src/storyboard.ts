// Scene list for the Main composition. The agent rewrites this from the approved script.
// Times are in seconds. Asset paths are relative to public/ (audio/, images/, shared/, fonts/).

export type Scene = {
  id: string;
  start: number;
  duration: number;
  headline: string;
  caption?: string;
  image?: string; // e.g. "images/money-fund_v01.png"
};

export const VOICEOVER: string | null = null; // e.g. "audio/voiceover/<file>.mp3"
export const MUSIC: string | null = null; // e.g. "audio/music/<file>.mp3"

export const SCENES: Scene[] = [
  { id: "hook", start: 0, duration: 3, headline: "__TITLE__", caption: "Hook goes here" },
  { id: "point-1", start: 3, duration: 3, headline: "Point 1", caption: "Subject, action, result" },
];

// Time range (seconds) of the hardest part of the video, used for the test fragment.
export const TEST_FRAGMENT = { from: 0, duration: 6 };

export const totalSeconds = () =>
  SCENES.reduce((m, s) => Math.max(m, s.start + s.duration), 1);
