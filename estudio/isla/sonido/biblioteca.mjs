// Biblioteca de música del estudio: guarda los tramos ya compuestos (con su emoción) para reutilizarlos
// en videos nuevos sin gastar créditos de ElevenLabs Music.
//   node isla/sonido/biblioteca.mjs agregar isla/projects/<slug>    agrega la música del proyecto (por secciones)
//   node isla/sonido/biblioteca.mjs ver                             lista los tramos por emoción
// Archivos: isla/sonido/musica/<slug>.mp3 y isla/sonido/musica_biblioteca.json
import fs from "fs";
import path from "path";

const DIR = "isla/sonido/musica";
const LIB = "isla/sonido/musica_biblioteca.json";
const load = () => (fs.existsSync(LIB) ? JSON.parse(fs.readFileSync(LIB, "utf8")) : { tramos: [] });
const [cmd, proj] = process.argv.slice(2);

if (cmd === "agregar") {
  const slug = path.basename(proj);
  const story = JSON.parse(fs.readFileSync(path.join(proj, "story.json"), "utf8"));
  const mu = story.music;
  if (!mu?.sections?.length) throw new Error("El proyecto no tiene music.sections con emociones");
  if (mu.pieces) throw new Error("Esa música ya viene de la biblioteca; no se agrega dos veces");
  fs.mkdirSync(DIR, { recursive: true });
  const dst = path.join(DIR, `${slug}.mp3`);
  fs.copyFileSync(path.join(proj, mu.file), dst);
  const lib = load();
  lib.tramos = lib.tramos.filter((t) => t.proyecto !== slug);
  mu.sections.forEach((s, i) =>
    lib.tramos.push({ id: `${slug}#${i + 1}`, proyecto: slug, archivo: dst.replace(/\\/g, "/"), desde: s.from, hasta: s.to,
      dur: +(s.to - s.from).toFixed(2), emocion: s.emocion, nombre: s.name, extra: s.extra ?? [] }));
  fs.writeFileSync(LIB, JSON.stringify(lib, null, 1));
  console.log(`[biblioteca] ${slug}: ${mu.sections.length} tramos agregados (total ${lib.tramos.length})`);
} else {
  const lib = load();
  const by = {};
  for (const t of lib.tramos) (by[t.emocion] ??= []).push(`${t.id} ${t.dur}s`);
  for (const [e, v] of Object.entries(by).sort()) console.log(`${e.padEnd(12)} ${v.length}  ${v.join(" · ")}`);
  console.log(`total ${lib.tramos.length} tramos`);
}
