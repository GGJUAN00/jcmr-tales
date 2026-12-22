// Revisa los efectos de un episodio ya armado (timeline.json): volumen real de cada efecto frente a la voz que suena
// a la vez, repeticiones seguidas del mismo sonido y huecos largos sin ningún efecto.
//   node isla/tools/sfx_check.mjs isla/projects/bruma-largo
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const proj = path.resolve(process.argv[2]);
const studio = path.resolve(path.dirname(new URL(import.meta.url).pathname.replace(/^\/(\w:)/, "$1")), "..", "..");
const ff = path.join(studio, "node_modules", "@remotion", "compositor-win32-x64-msvc", "ffmpeg.exe");
const tmp = path.join(process.env.TEMP || ".", "sfx_check");
fs.mkdirSync(tmp, { recursive: true });
const tl = JSON.parse(fs.readFileSync(path.join(proj, "timeline.json"), "utf8"));
const plan = JSON.parse(fs.readFileSync(path.join(proj, "narration_plan.json"), "utf8"));
const sfxList = JSON.parse(fs.readFileSync(path.join(proj, "sfx.json"), "utf8"));
const FPS = tl.fps, SR = 8000;

const cache = {};
function pcm(src) {
  if (cache[src]) return cache[src];
  const file = path.join(studio, "public", src);
  const out = path.join(tmp, src.replace(/[\\/]/g, "_") + ".wav");
  execFileSync(ff, ["-v", "error", "-y", "-i", file, "-ac", "1", "-ar", String(SR), "-c:a", "pcm_s16le", out]);
  const b = fs.readFileSync(out);
  const off = b.indexOf("data") + 8;
  const n = Math.floor((b.length - off) / 2);
  const a = new Float32Array(n);
  for (let i = 0; i < n; i++) a[i] = b.readInt16LE(off + i * 2) / 32768;
  return (cache[src] = a);
}
const db = (x) => 20 * Math.log10(Math.max(x, 1e-6));
const rmsOf = (a, i0, i1) => { let s = 0; i1 = Math.min(i1, a.length); for (let i = i0; i < i1; i++) s += a[i] * a[i]; return Math.sqrt(s / Math.max(1, i1 - i0)); };

// pista de voz en la línea de tiempo
const total = Math.ceil((tl.durationInFrames / FPS) * SR);
const voice = new Float32Array(total);
for (const it of tl.audio.filter((x) => !x.kind)) {
  const a = pcm(it.src);
  const s0 = Math.round((it.trimBefore / FPS) * SR), s1 = Math.round((it.trimAfter / FPS) * SR), at = Math.round((it.from / FPS) * SR);
  for (let i = s0; i < s1 && at + i - s0 < total; i++) voice[at + i - s0] += a[i] * it.volume;
}
const voiceRms = db(rmsOf(voice, 0, total));

const fx = tl.audio.filter((x) => x.kind === "efecto");
const rows = fx.map((it, k) => {
  const a = pcm(it.src);
  const len = it.durationInFrames ? Math.min(a.length, Math.round((it.durationInFrames / FPS) * SR)) : a.length;
  // nivel "activo" del efecto: rms de la parte con sonido (descarta silencio)
  let s = 0, c = 0, pk = 0;
  for (let i = 0; i < len; i += 80) { const r = rmsOf(a, i, i + 80); if (r > 0.01) { s += r * r; c++; } }
  for (let i = 0; i < len; i++) pk = Math.max(pk, Math.abs(a[i]));
  const lvl = db(Math.sqrt(s / Math.max(1, c))) + db(it.volume);
  const t0 = it.from / FPS, t1 = t0 + len / SR;
  const v = db(rmsOf(voice, Math.round(t0 * SR), Math.round(t1 * SR)));
  const sp = sfxList[k] ?? {};
  const word = sp.w !== undefined ? plan.words[sp.w]?.w : "";
  return { k, s: path.basename(it.src).replace(/\.\w+$/, ""), t0: +t0.toFixed(2), dur: +(t1 - t0).toFixed(2), nivel: +lvl.toFixed(1), pico: +(db(pk) + db(it.volume)).toFixed(1), voz: +v.toFixed(1), palabra: word };
});
console.log(`voz media ${voiceRms.toFixed(1)} dB · ${rows.length} efectos`);
for (const r of rows) {
  const flags = [];
  if (r.voz > -45 && r.nivel > r.voz - 3) flags.push("TAPA LA VOZ");
  if (r.nivel > voiceRms + 2) flags.push("MUY FUERTE");
  if (r.nivel < voiceRms - 22) flags.push("casi inaudible");
  console.log(`${String(r.k).padStart(2)} ${r.t0.toFixed(2).padStart(6)}s ${r.s.padEnd(15)} ${String(r.dur).padStart(5)}s nivel ${String(r.nivel).padStart(6)} pico ${String(r.pico).padStart(6)} voz ${String(r.voz).padStart(6)}  «${r.palabra}» ${flags.join(" ")}`);
}
// repeticiones: mismo sonido 3+ veces en menos de 12 s
const by = {};
for (const r of rows) (by[r.s] ??= []).push(r.t0);
for (const [s, ts] of Object.entries(by)) for (let i = 0; i + 2 < ts.length; i++) if (ts[i + 2] - ts[i] < 12) console.log(`REPETIDO ${s}: ${ts.slice(i, i + 3).join(", ")} s`);
// huecos
const starts = rows.map((r) => r.t0).sort((a, b) => a - b);
for (let i = 1; i < starts.length; i++) if (starts[i] - starts[i - 1] > 7) console.log(`HUECO ${starts[i - 1]}–${starts[i]} s`);
