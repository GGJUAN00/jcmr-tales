// Frames de referencia por plano (para el storyboard): lee las palabras de inicio de cada plano en scene.py.
//   node isla/tools/shot_frames.mjs isla/projects/<video> [pos]   pos = 0.5 (medio del plano, por defecto)
import fs from "node:fs";
const proj = process.argv[2];
const pos = +(process.argv[3] ?? 0.5);
const src = fs.readFileSync(proj + "/scene.py", "utf8");
const plan = JSON.parse(fs.readFileSync(proj + "/narration_plan.json", "utf8"));
const words = new Set();
for (const m of src.matchAll(/@shot\((\d+)\)|shots\.append\(\((\d+),/g)) {
  if (m[1]) words.add(+m[1]);
  if (m[2]) words.add(+m[2]);
}
for (const m of src.matchAll(/\((\d+), "gray(?:_am|_pm)?", [\d.]+\)/g)) words.add(+m[1]);
const ws = [...words].sort((a, b) => a - b);
const F = (t) => Math.round(Math.max(0, t - 0.08) * 30) + 1;
const end = F(plan.duration);
const frames = ws.map((w, k) => {
  const a = F(plan.words[w].start), b = k + 1 < ws.length ? F(plan.words[ws[k + 1]].start) : end;
  return Math.round(a + (b - a) * pos);
});
console.log(frames.join(","));
console.error(`${ws.length} planos`);
