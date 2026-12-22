// Arma la música de un video nuevo con tramos de la biblioteca (sin gastar créditos de ElevenLabs).
//   node isla/sonido/reusar_musica.mjs isla/projects/<slug>
// Lee story.json -> music.sections [{name, from, to, emocion}] y escribe music.pieces: un tramo de la biblioteca por
// sección, con la misma emoción (o la más parecida). timeline.mjs los encadena con fundidos cortos y el ducking.
// Si para alguna emoción no hay nada parecido, lo dice: entonces (y solo entonces) se compone música nueva.
import fs from "fs";
import path from "path";

const LIB = "isla/sonido/musica_biblioteca.json";
const proj = process.argv[2];
const slug = path.basename(proj);
const story = JSON.parse(fs.readFileSync(path.join(proj, "story.json"), "utf8"));
const secs = story.music?.sections;
if (!secs?.length) throw new Error("story.json necesita music.sections con emoción");
const lib = JSON.parse(fs.readFileSync(LIB, "utf8")).tramos.filter((t) => t.proyecto !== slug);

// emociones parecidas, en orden de preferencia
const NEAR = {
  intriga: ["tension", "miedo", "calma"], miedo: ["tension", "intriga", "persecucion"], tension: ["intriga", "miedo", "persecucion"],
  persecucion: ["climax", "tension", "aventura"], triste: ["emotivo", "calma"], emotivo: ["triste", "calma", "alegria"],
  asombro: ["aventura", "emotivo", "intriga"], comedia: ["alegria", "remate", "aventura"], aventura: ["persecucion", "alegria", "asombro"],
  climax: ["persecucion", "tension", "aventura"], alegria: ["comedia", "aventura", "remate"], calma: ["emotivo", "triste", "intriga"],
  remate: ["comedia", "alegria", "calma"], silencio: ["calma", "intriga"],
};

const used = new Map();
let prev = null;
const pieces = [];
const faltan = [];
for (const s of secs) {
  const need = s.to - s.from;
  const cands = [s.emocion, ...(NEAR[s.emocion] ?? [])];
  let best = null;
  for (let r = 0; r < cands.length && !best; r++) {
    const pool = lib.filter((t) => t.emocion === cands[r] && t.id !== prev);
    pool.sort((a, b) => {
      const fit = (t) => (t.dur >= need ? 0 : need - t.dur) * 3 + (used.get(t.id) ?? 0) * 20 + Math.abs(t.dur - need) * 0.2;
      return fit(a) - fit(b);
    });
    if (pool.length) best = { t: pool[0], exact: r === 0 };
  }
  if (!best) { faltan.push(`${s.name} (${s.emocion})`); continue; }
  const t = best.t;
  used.set(t.id, (used.get(t.id) ?? 0) + 1);
  prev = t.id;
  // si el tramo es más corto, arranca antes dentro de la pista de origen para que alcance (sigue siendo la misma música)
  const src = t.dur >= need ? t.desde : Math.max(0, t.hasta - need);
  pieces.push({ seccion: s.name, emocion: s.emocion, tramo: t.id, exacta: best.exact, archivo: t.archivo, at: s.from, dur: +need.toFixed(2), src: +src.toFixed(2) });
}
if (faltan.length) {
  console.log(`[musica] La biblioteca no tiene nada parecido para: ${faltan.join(", ")}. Componer solo esas secciones.`);
  process.exit(2);
}
story.music.pieces = pieces;
delete story.music.file;
fs.writeFileSync(path.join(proj, "story.json"), JSON.stringify(story, null, 1));
for (const p of pieces) console.log(`  ${String(p.at).padStart(6)}s  ${p.emocion.padEnd(11)} ← ${p.tramo}${p.exacta ? "" : " (parecida)"}`);
console.log(`[musica] ${pieces.length} secciones armadas con la biblioteca, 0 créditos gastados.`);
