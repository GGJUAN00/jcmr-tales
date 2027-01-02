// Mide el volumen de un video (RMS y pico en dBFS, y % de muestras recortadas). node isla/tools/volumen.mjs out/a.mp4 [out/b.mp4 ...]
import { spawnSync } from 'node:child_process';
const FF = 'node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe';
for (const f of process.argv.slice(2)) {
  const r = spawnSync(FF, ['-loglevel', 'error', '-i', f, '-vn', '-ac', '1', '-ar', '22050', '-c:a', 'pcm_s16le', '-f', 'wav', 'pipe:1'], { maxBuffer: 1e9 });
  if (r.status) throw Error(String(r.stderr));
  const h = r.stdout.indexOf('data') + 8, a = new Int16Array(Uint8Array.from(r.stdout.subarray(h, h + ((r.stdout.length - h) & ~1))).buffer);
  let s = 0, pk = 0, cl = 0;
  for (const x of a) { s += x * x; const v = Math.abs(x); if (v > pk) pk = v; if (v >= 32700) cl++; }
  const db = v => (20 * Math.log10(v / 32768)).toFixed(1);
  console.log(f, 'RMS', db(Math.sqrt(s / a.length)), 'dBFS · pico', db(pk), 'dBFS · recortes', (100 * cl / a.length).toFixed(3) + '%');
}
