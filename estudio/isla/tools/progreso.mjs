// Actualiza isla/progreso.json (lo lee la consola del estudio junto al chat, cada segundo).
//   node isla/tools/progreso.mjs stage <id> <pending|running|done|error> ["detalle"]
//   node isla/tools/progreso.mjs log <etapa> "mensaje"
//   node isla/tools/progreso.mjs cmd "comando que se está ejecutando"
//   node isla/tools/progreso.mjs est <id> <minutos>
//   node isla/tools/progreso.mjs count <id> <carpeta> <total>   (el panel cuenta los archivos de esa carpeta y calcula el tiempo restante)
import fs from "node:fs";
import path from "node:path";

const file = path.join(path.dirname(new URL(import.meta.url).pathname.replace(/^\/(\w:)/, "$1")), "..", "progreso.json");
const p = JSON.parse(fs.readFileSync(file, "utf8"));
const [what, a, b, c] = process.argv.slice(2);
const now = new Date();
const hhmmss = now.toLocaleTimeString("es-CO", { hour12: false });
p.log ??= [];
const stage = (id) => {
  const s = p.stages.find((x) => x.id === id);
  if (!s) throw new Error("no existe la etapa " + id);
  return s;
};
if (what === "stage") {
  const s = stage(a);
  if (b === "running" && s.status !== "running") s.startedAt = now.toISOString();
  if (b === "done" && s.status !== "done") { s.finishedAt = now.toISOString(); s.startedAt ??= now.toISOString(); }
  s.status = b;
  if (c !== undefined) s.detail = c;
  p.log.push({ t: hhmmss, stage: a, msg: { running: "inicia", done: "terminado", error: "ERROR", pending: "en cola" }[b] + (c ? ` — ${c}` : "") });
} else if (what === "log") {
  p.log.push({ t: hhmmss, stage: a, msg: b });
} else if (what === "cmd") {
  p.cmd = a;
} else if (what === "work") {
  const s = stage(a);
  (s.work ??= []).push(b);
} else if (what === "count") {
  stage(a).count = { dir: b, ext: ".jpg", total: +c };
} else if (what === "est") {
  stage(a).est = +b;
}
p.log = p.log.slice(-40);
fs.writeFileSync(file, JSON.stringify(p, null, 1));
