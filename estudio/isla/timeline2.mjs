// Línea de tiempo para episodios narrados de una sola toma (narration_plan.json + sfx.json + música).
//   node isla/timeline2.mjs isla/projects/<video> [--preview]
// sfx.json: [{ "s": "clang", "w": 295, "dt": 0.0, "gain": -2, "dur": 2.0, "lead": false }, ...]   (w = palabra; o "t": segundos)
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const proj = process.argv[2];
const preview = process.argv.includes("--preview");
const FPS = 30;
const name = path.basename(path.resolve(proj));
const studio = path.resolve(path.dirname(new URL(import.meta.url).pathname.replace(/^\/(\w:)/, "$1")), "..");
const plan = JSON.parse(fs.readFileSync(path.join(proj, "narration_plan.json"), "utf8"));
const cfg = fs.existsSync(path.join(proj, "edit.json")) ? JSON.parse(fs.readFileSync(path.join(proj, "edit.json"), "utf8")) : {};
const sfxList = fs.existsSync(path.join(proj, "sfx.json")) ? JSON.parse(fs.readFileSync(path.join(proj, "sfx.json"), "utf8")) : [];
const pub = path.join(studio, "public", "isla", name);
fs.mkdirSync(path.join(pub, "audio"), { recursive: true });
fs.mkdirSync(path.join(studio, "public", "isla", "sfx"), { recursive: true });
const fr = (t) => Math.round(t * FPS);
const db = (g) => Math.pow(10, (g ?? 0) / 20);
const ffprobe = (() => {
  const base = path.join(studio, "node_modules", "@remotion");
  const dirs = fs.readdirSync(base).filter((d) => d.startsWith("compositor-"));
  return path.join(base, dirs[0], "ffprobe.exe");
})();
const durOf = (f) => +execFileSync(ffprobe, ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).toString().trim();

const audio = [];
// narración: tramos recortados
fs.copyFileSync(path.join(proj, "audio", "narration_0.mp3"), path.join(pub, "audio", "narration_0.mp3"));
for (const s of plan.segments) {
  audio.push({ src: `isla/${name}/audio/narration_${s.part}.mp3`, from: fr(s.at), trimBefore: fr(s.from), trimAfter: fr(s.to) + 1, volume: db(cfg.voiceGain ?? 0) });
}
// música de fondo
const duration = plan.duration + (cfg.tail ?? 1.0);
if (fs.existsSync(path.join(proj, "audio", "musica.mp3"))) {
  fs.copyFileSync(path.join(proj, "audio", "musica.mp3"), path.join(pub, "audio", "musica.mp3"));
  audio.push({ src: `isla/${name}/audio/musica.mp3`, from: 0, volume: db(cfg.musicGain ?? -15), fadeIn: 15, fadeOut: 45, durationInFrames: fr(duration), kind: "musica" });
}
// efectos
const W = (i) => plan.words[i].start;
const warnings = [];
for (const s of sfxList) {
  const file = ["wav", "mp3"].map((e) => path.join(studio, "sfx", `${s.s}.${e}`)).find((f) => fs.existsSync(f));
  if (!file) { warnings.push(`no existe sfx/${s.s}`); continue; }
  const ext = path.extname(file);
  fs.copyFileSync(file, path.join(studio, "public", "isla", "sfx", s.s + ext));
  const t0 = (s.w !== undefined ? W(s.w) : s.t) + (s.dt ?? 0);
  const start = s.lead ? t0 - durOf(file) : t0;
  audio.push({ src: `isla/sfx/${s.s}${ext}`, from: Math.max(0, fr(start)), volume: 0.6 * db(s.gain), ...(s.dur ? { durationInFrames: fr(s.dur) } : {}), kind: "efecto" });
}

// subtítulos: una palabra (o dos muy cortas) a la vez
const yellow = new Set((cfg.yellow ?? []).map((x) => x.toLowerCase()));
const clean = (w) => w.replace(/^[¡¿"“]+/u, "").replace(/[.,;:!?"”]+$/u, "").replace(/…$/u, "...");
const groups = [];
const words = plan.words;
for (let i = 0; i < words.length; i++) {
  let t = clean(words[i].w);
  if (!t) continue;
  const g = { t, f: fr(words[i].start), end: 0 };
  const nxt = words[i + 1];
  if (t.length <= 3 && nxt && clean(nxt.w).length <= 5 && !/[.!?,]$/.test(words[i].w) && nxt.start - words[i].end < 0.15) {
    g.t += " " + clean(nxt.w);
    i++;
  }
  const key = g.t.toLowerCase().replace(/[^\p{L} ]/gu, "");
  if ([...yellow].some((y) => key.split(" ").includes(y))) g.yellow = true;
  if (/^(clin|clang|priiiii|vete)$/i.test(key)) g.sfx = true;
  groups.push(g);
}
for (let k = 0; k < groups.length; k++) {
  const nextF = k + 1 < groups.length ? groups[k + 1].f : groups[k].f + 30;
  groups[k].end = Math.min(nextF, groups[k].f + 45);
}
for (const r of cfg.caption_y ?? []) for (const g of groups) if (g.f >= fr(W(r.from)) && g.f < fr(W(r.to))) g.y = r.y;

const tl = {
  fps: FPS, width: preview ? 540 : 1080, height: preview ? 960 : 1920, durationInFrames: fr(duration),
  framesDir: `isla/${name}/${preview ? "frames_preview" : "frames"}`, ext: "jpg", captions: [], groups, audio, style: "word",
};
fs.writeFileSync(path.join(proj, "timeline.json"), JSON.stringify(tl, null, 1));
console.log(`timeline: ${tl.durationInFrames} frames (${duration.toFixed(1)} s), ${plan.segments.length} tramos de voz, ${sfxList.length} efectos, ${groups.length} subtítulos`);
for (const w of warnings) console.log("AVISO " + w);
