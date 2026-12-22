// Escribe el plan de ElevenLabs Music a partir de las escenas del story.json y su emoción.
//   node isla/sonido/plan_musica.mjs isla/projects/<slug> [estilo global]
// story.json -> "music": { "file": "audio/musica.mp3", "gain": -16, "duck": true,
//   "sections": [ { "name": "Gancho", "from": 0, "to": 9.5, "emocion": "tension", "extra": ["ticking clock"] }, ... ] }
// Cada sección dura exactamente (to - from), así los cambios de emoción caen en los cortes de la historia.
// Salida: <proyecto>/musica_plan.json (luego: node isla/music.mjs <proyecto> <plan> <salida.mp3>).
import fs from "node:fs";
import path from "node:path";

const proj = path.resolve(process.argv[2] ?? ".");
const global = process.argv[3];
const here = path.dirname(new URL(import.meta.url).pathname.replace(/^\/(\w:)/, "$1"));
const EMO = JSON.parse(fs.readFileSync(path.join(here, "emociones.json"), "utf8"));
const story = JSON.parse(fs.readFileSync(path.join(proj, "story.json"), "utf8").replace(/^\uFEFF/, ""));
const secs = story.music?.sections;
if (!secs?.length) throw new Error("story.json no tiene music.sections con { name, from, to, emocion }");

const errs = [];
secs.forEach((s, i) => {
  if (!EMO[s.emocion]) errs.push(`«${s.name}»: emoción desconocida "${s.emocion}" (usa: ${Object.keys(EMO).filter((k) => !k.startsWith("_")).join(", ")})`);
  if (i && Math.abs(secs[i - 1].to - s.from) > 0.01) errs.push(`hueco o cruce entre «${secs[i - 1].name}» y «${s.name}»`);
  if (s.to - s.from < 3) errs.push(`«${s.name}» dura menos de 3 s (ElevenLabs necesita secciones de 3 s o más)`);
});
if (Math.abs(secs.at(-1).to - story.duration) > 0.5) errs.push(`la música termina en ${secs.at(-1).to} s y el video dura ${story.duration} s`);
if (errs.length) { console.error(errs.map((e) => "  · " + e).join("\n")); process.exit(1); }

const plan = {
  positive_global_styles: ["instrumental", "cinematic animated film score", "modern family animation", ...(global ? global.split(",").map((x) => x.trim()) : [])],
  negative_global_styles: ["vocals", "singing", "choir", "lyrics", "EDM", "distortion"],
  sections: secs.map((s) => {
    const e = EMO[s.emocion];
    return {
      section_name: s.name,
      positive_local_styles: [...e.positivo, e.tempo, ...(s.extra ?? [])].filter((x) => x && x !== "none").slice(0, 10),
      negative_local_styles: e.evitar,
      duration_ms: Math.round((s.to - s.from) * 1000),
      lines: [],
    };
  }),
};
fs.writeFileSync(path.join(proj, "musica_plan.json"), JSON.stringify(plan, null, 1));
for (const s of secs) console.log(`  ${String(s.from.toFixed(1)).padStart(6)}–${s.to.toFixed(1).padEnd(6)} ${s.emocion.padEnd(12)} ${s.name}   efectos sugeridos: ${EMO[s.emocion].sfx.join(", ")}`);
console.log(`[musica] plan listo: ${secs.length} secciones, ${story.duration} s -> musica_plan.json`);
