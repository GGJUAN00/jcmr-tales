// Carpeta "public" mínima para montar UN video: fuentes + lo que usa su timeline (fotogramas, voces, música, efectos).
// Remotion copia toda la carpeta public antes de empezar; con los fotogramas de todos los videos eran más de 7 GB.
// Usa enlaces duros: no duplica espacio ni toca los originales.   node isla/tools/publico.mjs isla/projects/<video>
import fs from 'fs';
import path from 'path';
const proj = process.argv[2], name = path.basename(proj), out = path.join('.publico', name);
const tl = fs.readFileSync(path.join(proj, 'timeline.json'), 'utf8');
const files = new Set();
const walk = (d) => { for (const e of fs.readdirSync(d, { withFileTypes: true })) { const p = path.join(d, e.name); e.isDirectory() ? walk(p) : files.add(p); } };
walk('public/fonts');
walk(`public/isla/${name}`);
for (const m of tl.matchAll(/"((?:isla|audio|fonts)\/[^"]+\.\w{2,5})"/g)) {
  const p = path.join('public', m[1]);
  if (!fs.existsSync(p)) { console.error('falta', p); process.exit(1); }
  files.add(p);
}
let n = 0;
for (const f of files) {
  const d = path.join(out, path.relative('public', f));
  const a = fs.statSync(f, { bigint: true });
  if (fs.existsSync(d)) { if (fs.statSync(d, { bigint: true }).ino === a.ino) continue; fs.unlinkSync(d); }
  fs.mkdirSync(path.dirname(d), { recursive: true });
  fs.linkSync(f, d); n++;
}
console.error(`${files.size} archivos (${n} enlazados)`);
console.log(out.replace(/\\/g, '/'));
