// Acorta los silencios de la narración sin tocar la voz: parte el audio en tramos de habla y los vuelve a colocar
// con pausas de máximo `gap` segundos (un poco más largas entre párrafos).
//   node isla/tighten.mjs isla/projects/<video> [--gap 0.36] [--para 0.62] [--lead 0.4]
// Escribe <proyecto>/narration_plan.json: { duration, segments:[{part, from, to, at}], words:[{w,start,end,i,para}] }
import fs from "node:fs";
import path from "node:path";

const proj = process.argv[2];
const opt = (n, d) => (process.argv.includes(n) ? +process.argv[process.argv.indexOf(n) + 1] : d);
const GAP = opt("--gap", 0.36), PARA = opt("--para", 0.62), LEAD = opt("--lead", 0.4);
const W = JSON.parse(fs.readFileSync(path.join(proj, "words.json"), "utf8"));
const script = fs.readFileSync(path.join(proj, "script.txt"), "utf8").replace(/\r/g, "");
const paraStarts = new Set();
let n = 0;
for (const p of script.split(/\n\s*\n/)) { paraStarts.add(n); n += p.split(/\s+/).filter(Boolean).length; }
if (n !== W.words.length) console.log(`AVISO: el guion tiene ${n} palabras y la alineación ${W.words.length}`);

const words = W.words.map((w, i) => ({ ...w, i, para: paraStarts.has(i) }));
// tramos: se corta donde el silencio supera 0.22 s
const segs = [];
let s = { a: 0, b: 0 };
for (let i = 1; i < words.length; i++) {
  if (words[i].start - words[i - 1].end > 0.22) { s.b = i - 1; segs.push(s); s = { a: i, b: i }; }
}
s.b = words.length - 1;
segs.push(s);
let t = LEAD;
const out = [];
for (const [k, g] of segs.entries()) {
  const from = Math.max(0, words[g.a].start - 0.06), to = words[g.b].end + 0.1;
  if (k > 0) {
    const prev = segs[k - 1];
    const orig = words[g.a].start - words[prev.b].end;
    t += Math.min(orig, words[g.a].para ? PARA : GAP) - 0.16; // 0.16 = colas que ya trae cada tramo
  }
  const shift = t - from;
  for (let i = g.a; i <= g.b; i++) { words[i].start = +(words[i].start + shift).toFixed(3); words[i].end = +(words[i].end + shift).toFixed(3); }
  out.push({ part: 0, from: +from.toFixed(3), to: +to.toFixed(3), at: +t.toFixed(3) });
  t += to - from;
}
const plan = { duration: +(t + 1.2).toFixed(3), segments: out, words };
fs.writeFileSync(path.join(proj, "narration_plan.json"), JSON.stringify(plan, null, 1));
console.log(`${out.length} tramos; duración ${plan.duration.toFixed(1)} s (antes ${W.duration.toFixed(1)} s)`);
// índice de palabras para escribir la lista de planos
fs.writeFileSync(path.join(proj, "words_index.txt"), words.map((w) => `${w.i}\t${w.start.toFixed(2)}\t${w.para ? "¶ " : ""}${w.w}`).join("\n"));
