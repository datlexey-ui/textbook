#!/usr/bin/env node
// Convert an .srt file to captions JSON for Remotion: [{text,startMs,endMs}]
// Usage: node tools/scripts/srt-to-captions.mjs <in.srt> [out.json]
import fs from "node:fs";
const [inp, out = inp.replace(/\.srt$/i, ".captions.json")] = process.argv.slice(2);
if (!inp) { console.error("usage: srt-to-captions.mjs <in.srt> [out.json]"); process.exit(1); }
const ms = (t) => { const [h, m, s] = t.replace(",", ".").split(":"); return Math.round((+h * 3600 + +m * 60 + +s) * 1000); };
const caps = fs.readFileSync(inp, "utf8").replace(/\r/g, "").split(/\n\n+/).map((b) => {
  const l = b.trim().split("\n"); const i = l.findIndex((x) => x.includes("-->")); if (i < 0) return null;
  const [a, z] = l[i].split("-->").map((x) => x.trim());
  return { text: l.slice(i + 1).join(" ").trim(), startMs: ms(a), endMs: ms(z) };
}).filter(Boolean);
fs.writeFileSync(out, JSON.stringify(caps, null, 2));
console.log(`OK ${caps.length} captions -> ${out}`);
