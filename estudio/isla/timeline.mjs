// Línea de tiempo de un proyecto: coloca voces y efectos, arma los subtítulos y avisa de choques.
//   node isla/timeline.mjs isla/projects/piloto [--preview]
// Escribe <proyecto>/timeline.json (lo usan Blender para las bocas y Remotion para la edición final)
// y copia los audios a public/isla/<proyecto>/ para que Remotion los encuentre.
import fs from "node:fs";
import path from "node:path";
// Quita las indicaciones de voz, también las de varias palabras: [fake sick, on the phone]
const sinEtiquetas = (ws) => { let en = false; return ws.filter((w) => { if (w.w.startsWith("[")) en = true; const q = en; if (/\]$/.test(w.w)) en = false; return !q; }); };

const args = process.argv.slice(2);
const proj = args.find((a) => !a.startsWith("--"));
const preview = args.includes("--preview");
const FPS = 30;
const name = path.basename(path.resolve(proj));
const studio = path.resolve(path.dirname(new URL(import.meta.url).pathname.replace(/^\/(\w:)/, "$1")), "..");
const story = JSON.parse(fs.readFileSync(path.join(proj, "story.json"), "utf8"));
const pub = path.join(studio, "public", "isla", name);
fs.mkdirSync(path.join(pub, "audio"), { recursive: true });
fs.mkdirSync(path.join(studio, "public", "isla", "sfx"), { recursive: true });

const wavDuration = (file) => {
  const b = fs.readFileSync(file);
  let i = 12, byteRate = 0;
  while (i < b.length - 8) {
    const id = b.toString("ascii", i, i + 4), size = b.readUInt32LE(i + 4);
    if (id === "fmt ") byteRate = b.readUInt32LE(i + 16);
    if (id === "data") return size / byteRate;
    i += 8 + size + (size % 2);
  }
  return 1;
};
const fr = (t) => Math.round(t * FPS);
const db = (g) => Math.pow(10, (g ?? 0) / 20);

// mismas reglas que los subtítulos del skill: minúsculas, sin puntuación, nombres con mayúscula
const names = story.names ?? [];
const capText = (w) => {
  const bare = w.replace(/[^\p{L}\p{N}'-]/gu, "");
  const low = bare.toLowerCase();
  return names.find((n) => n.toLowerCase() === low) ?? low;
};

const warnings = [];
const audio = [], lines = [], captions = [], groups = [];
let standin = false;
story.lines.forEach((ln, k) => {
  const meta = path.join(proj, "audio", ln.id + ".json");
  if (!fs.existsSync(meta)) throw new Error(`Falta la voz de ${ln.id}: corre isla/voice.mjs primero`);
  const m = JSON.parse(fs.readFileSync(meta, "utf8"));
  m.words = sinEtiquetas(m.words);  // etiquetas de emoción de ElevenLabs ([sad], [crying]...) no van en subtítulos
  standin ||= !!m.standin;
  fs.copyFileSync(path.join(proj, "audio", m.file), path.join(pub, "audio", m.file));
  const f0 = fr(ln.at), f1 = fr(ln.at + m.duration);
  audio.push({ src: `isla/${name}/audio/${m.file}`, from: f0, volume: 1, kind: "voz" });
  lines.push({ id: ln.id, speaker: ln.speaker, f0: f0 + fr(m.words[0]?.start ?? 0), f1: f0 + fr(m.words.at(-1)?.end ?? m.duration) });
  for (const w of m.words) {
    const t = capText(w.w);
    if (t) captions.push({ w: t, f: f0 + fr(w.start) });
  }
  // grupos de 2-3 palabras para los subtítulos grandes (cortan en puntuación)
  let cur = null;
  const flush = (end) => { if (cur) { cur.end = end; groups.push(cur); cur = null; } };
  m.words.forEach((w, i) => {
    const raw = w.w.replace(/[¡¿!?,;:.]+$/u, "").replace(/^[¡¿]+/u, "");
    const keepDots = /\.\.\.|…/.test(w.w);
    const text = (raw + (keepDots ? "..." : "")).trim();
    if (!text) return;
    if (!cur) cur = { t: text, f: f0 + fr(w.start), n: 1 };
    else { cur.t += " " + text; cur.n++; }
    const weak = /^(y|o|de|del|en|la|el|los|las|un|una|a|al|que|con|por|para|se|no|te|mi|tu|su)$/i.test(raw);
    const nm = (x) => names.some((n) => n.toLowerCase() === (x ?? "").toLowerCase().replace(/[^\p{L}]/gu, ""));
    const joinName = nm(raw) && nm(m.words[i + 1]?.w);
    const breakHere = !weak && !joinName && (cur.t.length >= 15 ||/[.!?…,;:]$/u.test(w.w) || cur.n >= 3 || (cur.n >= 2 && (m.words[i + 1]?.w.length ?? 0) > 8));
    const next = m.words[i + 1];
    if (breakHere || !next) flush(next ? f0 + fr(next.start) : f0 + fr(w.end) + 12);
  });
  const SFXW = new Set(story.sound_words ?? []);
  for (const g of groups) {
    const ty = (story.caption_y ?? []).find((r) => g.f >= fr(r.from) && g.f < fr(r.to));
    if (ty) g.y = ty.y;
    if (SFXW.has(g.t.toLowerCase().replace(/[^\p{L}]/gu, ""))) g.sfx = true;
    delete g.n;
  }
  const next = story.lines[k + 1];
  if (next && ln.at + m.duration > next.at + 0.05)
    warnings.push(`${ln.id} dura ${m.duration.toFixed(2)} s y se pisa con ${next.id} por ${(ln.at + m.duration - next.at).toFixed(2)} s`);
  if (ln.at + m.duration > story.duration) warnings.push(`${ln.id} termina después del final del video`);
});
captions.sort((a, b) => a.f - b.f);

for (const s of story.sfx ?? []) {
  const file = ["wav", "mp3"].map((e) => path.join(studio, "sfx", `${s.name}.${e}`)).find((x) => fs.existsSync(x));
  if (!file) { warnings.push(`no existe el efecto sfx/${s.name}`); continue; }
  const ext = path.extname(file);
  fs.copyFileSync(file, path.join(studio, "public", "isla", "sfx", s.name + ext));
  const len = ext === ".wav" ? wavDuration(file) : (s.len ?? 1);
  const start = s.lead ? s.at - len : s.at;
  audio.push({
    src: `isla/sfx/${s.name}${ext}`, from: Math.max(0, fr(start)), volume: 0.55 * db(s.gain),
    ...(s.dur ? { durationInFrames: fr(s.dur) } : {}), kind: "efecto",
  });
}
if (story.music?.pieces) {
  // música reutilizada de la biblioteca (isla/sonido/reusar_musica.mjs): un tramo por sección, con fundidos cortos
  const mu = story.music;
  const duck = mu.duck ? lines.map((l) => [l.f0, l.f1]) : undefined;
  const X = 0.35; // solapado entre tramos (s)
  mu.pieces.forEach((p, i) => {
    const base = path.basename(p.archivo);
    fs.copyFileSync(p.archivo, path.join(pub, "lib_" + base));
    const pre = i === 0 ? 0 : X, post = i === mu.pieces.length - 1 ? 0 : X;
    const start = Math.max(0, p.src - pre);
    audio.push({
      src: `isla/${name}/lib_${base}`, from: fr(p.at - pre), volume: db((mu.gain ?? -16) + (mu.duck ? mu.boost ?? 4 : 0)),
      trimBefore: fr(start), durationInFrames: fr(p.dur + pre + post),
      fadeIn: i === 0 ? 15 : fr(2 * X), fadeOut: i === mu.pieces.length - 1 ? 45 : fr(2 * X), kind: "musica",
      ...(duck ? { duck, duckDb: mu.duckDb ?? -8, duckRamp: mu.duckRamp ?? 8 } : {}),
    });
  });
} else if (story.music) {
  fs.copyFileSync(path.join(proj, story.music.file), path.join(pub, path.basename(story.music.file)));
  const mu = story.music;
  // duck (proyectos nuevos): la música sube "boost" dB donde nadie habla y baja "duckDb" dB bajo cada voz,
  // con rampas suaves; así se siente la emoción de la escena sin tapar nunca la narración.
  const duck = mu.duck ? lines.map((l) => [l.f0, l.f1]) : undefined;
  audio.push({
    src: `isla/${name}/${path.basename(mu.file)}`, from: 0, volume: db((mu.gain ?? -16) + (mu.duck ? mu.boost ?? 4 : 0)),
    fadeIn: 15, fadeOut: 45, durationInFrames: fr(story.duration), kind: "musica",
    ...(duck ? { duck, duckDb: mu.duckDb ?? -8, duckRamp: mu.duckRamp ?? 8 } : {}),
  });
}

// estilo "minimal" (predeterminado): frases cortas (máx. ~34 letras o 6 palabras), cortadas en la puntuación,
// con las palabras clave marcadas para resaltarlas en dorado suave
if (story.style === "minimal") {
  const yellow = new Set((story.yellow ?? []).map((x) => x.toLowerCase()));
  groups.length = 0;
  story.lines.forEach((ln) => {
    const m = JSON.parse(fs.readFileSync(path.join(proj, "audio", ln.id + ".json"), "utf8"));
    const ws = sinEtiquetas(m.words);
    let cur = null;
    const flush = (end) => { if (cur) { cur.end = end; cur.t = cur.parts.map((p) => p.t).join(" "); groups.push(cur); cur = null; } };
    ws.forEach((w, i) => {
      const t = w.w.replace(/^[¡¿"“]+|["”]+$/gu, "");
      if (!t) return;
      if (!cur) cur = { f: fr(ln.at + w.start), parts: [] };
      const key = t.toLowerCase().replace(/[^\p{L}\p{N}]/gu, "");
      cur.parts.push({ t, ...(yellow.has(key) ? { yellow: true } : {}) });
      const len = cur.parts.reduce((n, p) => n + p.t.length + 1, 0);
      const nxt = ws[i + 1];
      const weak = /^(y|o|de|del|en|la|el|los|las|un|una|a|al|que|con|por|para|se|no|su|mi|tu|lo|le|me)$/i.test(key);
      const stop = /[.!?…]$/u.test(t) || (/[,;:]$/u.test(t) && len > 14) || (!weak && (len > 28 || cur.parts.length >= 6)) || len > 38;
      if (!nxt) flush(fr(ln.at + w.end) + 10);
      else if (stop) flush(fr(ln.at + nxt.start) - (nxt.start - w.end > 0.35 ? 0 : 1));
    });
  });
  for (let k = 0; k + 1 < groups.length; k++) groups[k].end = Math.min(groups[k].end, groups[k + 1].f);
  for (const r of story.caption_y ?? []) for (const g of groups) if (g.f >= fr(r.from) && g.f < fr(r.to)) g.y = r.y;
}

// estilo "word" (como Don Bruma): una palabra (o dos muy cortas) a la vez, con palabras clave en amarillo
story.style ??= "pro";
if (story.style === "word" || story.style === "pro") {
  const yellow = new Set((story.yellow ?? []).map((x) => x.toLowerCase()));
  const clean = (w) => w.replace(/^[¡¿"“]+/u, "").replace(/[.,;:!?"”]+$/u, "").replace(/…$/u, "...");
  const all = [];
  story.lines.forEach((ln) => {
    const m = JSON.parse(fs.readFileSync(path.join(proj, "audio", ln.id + ".json"), "utf8"));
    for (const w of sinEtiquetas(m.words)) all.push({ w: w.w, start: ln.at + w.start, end: ln.at + w.end });
  });
  groups.length = 0;
  for (let i = 0; i < all.length; i++) {
    const g = { t: clean(all[i].w), f: fr(all[i].start), end: 0 };
    if (!g.t) continue;
    const nxt = all[i + 1];
    if (g.t.length <= 3 && nxt && clean(nxt.w).length <= 5 && !/[.!?,]$/.test(all[i].w) && nxt.start - all[i].end < 0.15) { g.t += " " + clean(nxt.w); i++; }
    const key = g.t.toLowerCase().replace(/[^\p{L}\p{N} ]/gu, "");
    if ([...yellow].some((y) => key.split(" ").includes(y))) g.yellow = true;
    if ((story.sound_words ?? []).includes(key)) g.sfx = true;
    groups.push(g);
  }
  for (let k = 0; k < groups.length; k++) groups[k].end = Math.min(k + 1 < groups.length ? groups[k + 1].f : groups[k].f + 30, groups[k].f + 45);
  for (const r of story.caption_y ?? []) for (const g of groups) if (g.f >= fr(r.from) && g.f < fr(r.to)) g.y = r.y;
}

const tl = {
  fps: FPS, style: story.style, width: preview ? 540 : 1080, height: preview ? 960 : 1920,
  durationInFrames: fr(story.duration), framesDir: `isla/${name}/${preview ? "frames_preview" : "frames"}`, ext: "jpg",
  standin, lines, captions, groups, audio,
  // gancho visual arriba: story.banners [{from, to, text, sub?, tone?: title|rule|broken|info}]
  banners: (story.banners ?? []).map((b) => ({ f0: fr(b.from), f1: fr(b.to), text: b.text, sub: b.sub, tone: b.tone, y: b.y, scale: b.scale })),
  // marcador fijo arriba: story.hud [{from, to, left, right | c0,c1 (segundos) | n0,n1,total}]
  hud: (story.hud ?? []).map(({ from, to, ...h }) => ({ f0: fr(from), f1: fr(to), ...h })),
  // efectos de pantalla: story.fx [{from, to, type: "rewind"}]
  fx: (story.fx ?? []).map((x) => ({ f0: fr(x.from), f1: fr(x.to), type: x.type })),
};
fs.writeFileSync(path.join(proj, "timeline.json"), JSON.stringify(tl, null, 1));
console.log(`timeline: ${tl.durationInFrames} frames, ${lines.length} voces, ${audio.length - lines.length} efectos, ${captions.length} subtítulos${standin ? " (voz de PRUEBA)" : ""}`);
for (const w of warnings) console.log("AVISO  " + w);
