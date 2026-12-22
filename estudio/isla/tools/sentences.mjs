// Imprime la narración por frases: índice de la primera palabra @ segundo.
import fs from "node:fs";
const p = JSON.parse(fs.readFileSync(process.argv[2] + "/narration_plan.json", "utf8"));
let line = "";
const out = [];
for (const w of p.words) {
  if (!line) line = `${w.i}@${w.start.toFixed(1)} `;
  line += w.w + " ";
  if (/[.!?:]["”]?$/.test(w.w)) { out.push(line.trim()); line = ""; }
}
if (line) out.push(line);
console.log(out.join("\n"));
console.log("duración", p.duration);
