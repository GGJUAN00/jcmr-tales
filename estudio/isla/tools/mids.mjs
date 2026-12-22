// Fotograma del medio de cada plano de un scene.py (para el storyboard): node isla/tools/mids.mjs <proyecto>
import fs from "fs";
const s = fs.readFileSync(process.argv[2] + "/scene.py", "utf8");
const block = s.slice(s.indexOf("SHOTS = ["), s.indexOf("]", s.indexOf("SHOTS = [")));
const F = (t) => Math.round(t * 30) + 1;
const m = [...block.matchAll(/\(([\d.]+), ([\d.]+), "(\w+)"\)/g)];
console.log(m.map((x) => Math.floor((F(+x[1]) + F(+x[2])) / 2)).join(","));
