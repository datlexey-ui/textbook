#!/usr/bin/env node
// Generate a voiceover with the ElevenLabs API.
// Usage: node tools/scripts/tts-elevenlabs.mjs <project> <text-file> [--voice ID] [--model ID]
// Needs ELEVENLABS_API_KEY (and ELEVENLABS_VOICE_ID unless --voice) in .env.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const envFile = path.join(root, ".env");
if (fs.existsSync(envFile)) {
  for (const line of fs.readFileSync(envFile, "utf8").split("\n")) {
    const m = line.match(/^\s*([A-Z0-9_]+)\s*=\s*(.*)\s*$/);
    if (m && !process.env[m[1]]) process.env[m[1]] = m[2].replace(/^["']|["']$/g, "");
  }
}
const args = process.argv.slice(2);
const opt = (k) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : undefined; };
const voice = opt("--voice") || process.env.ELEVENLABS_VOICE_ID;
const model = opt("--model") || process.env.ELEVENLABS_MODEL_ID || "eleven_multilingual_v2";
const [proj, textFile] = args;
const die = (m) => { console.error("Error: " + m); process.exit(1); };
if (!proj || !textFile) die("usage: tts-elevenlabs.mjs <project> <text-file> [--voice ID] [--model ID]");
const key = process.env.ELEVENLABS_API_KEY;
if (!key) die("ELEVENLABS_API_KEY not set (.env)");
if (!voice) die("ELEVENLABS_VOICE_ID not set (.env) and no --voice given");

let pdir = fs.existsSync(path.join(proj, "PROJECT.md")) ? proj : path.join(root, "projects", proj);
if (!fs.existsSync(pdir)) {
  const hit = fs.readdirSync(path.join(root, "projects")).filter((d) => d.endsWith("_" + proj)).pop();
  if (!hit) die("project not found: " + proj);
  pdir = path.join(root, "projects", hit);
}
const cfg = JSON.parse(fs.readFileSync(path.join(pdir, "04-edit-project/project.config.json"), "utf8"));
const text = fs.readFileSync(textFile, "utf8").trim();
const outDir = path.join(pdir, "02-audio/voiceover");
const prefix = `${cfg.date}_${cfg.slug}_voiceover`;
const n = fs.readdirSync(outDir).map((f) => f.match(new RegExp(`^${prefix}_v(\\d+)\\.mp3$`))).filter(Boolean)
  .reduce((m, x) => Math.max(m, +x[1]), 0) + 1;
const out = path.join(outDir, `${prefix}_v${String(n).padStart(2, "0")}.mp3`);

console.log(`chars=${text.length} model=${model} -> ${path.relative(root, out)}`);
const res = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${voice}?output_format=mp3_44100_128`, {
  method: "POST",
  headers: { "xi-api-key": key, "Content-Type": "application/json", Accept: "audio/mpeg" },
  body: JSON.stringify({ text, model_id: model }),
});
if (!res.ok) die(`API ${res.status}: ${await res.text()}`);
fs.writeFileSync(out, Buffer.from(await res.arrayBuffer()));
console.log("OK " + path.relative(root, out));
