// Narración de una sola toma (más natural que frase por frase), con tiempos por palabra.
//   node isla/narrate.mjs isla/projects/<video> [--force]
// Lee <proyecto>/script.txt y narration.json ({voice_id, model, settings});
// escribe audio/narration_<n>.mp3 (normalmente una sola parte) y words.json con el inicio de cada parte.
import fs from "node:fs";
import path from "node:path";

const proj = process.argv[2];
const force = process.argv.includes("--force");
const KEY = process.env.ELEVENLABS_API_KEY;
if (!KEY) throw new Error("Falta ELEVENLABS_API_KEY");
const cfg = JSON.parse(fs.readFileSync(path.join(proj, "narration.json"), "utf8"));
const text = fs.readFileSync(path.join(proj, "script.txt"), "utf8").replace(/\r/g, "").trim();
const out = path.join(proj, "audio");
fs.mkdirSync(out, { recursive: true });
if (fs.existsSync(path.join(proj, "words.json")) && !force) { console.log("ya existe (usa --force)"); process.exit(0); }

// una sola toma si cabe; si no, por párrafos con el texto vecino como contexto
const paras = text.split(/\n\s*\n/).map((p) => p.trim()).filter(Boolean);
const parts = [];
let cur = "";
for (const p of paras) { if (cur && (cur + "\n\n" + p).length > (cfg.max_chars ?? 4500)) { parts.push(cur); cur = p; } else cur = cur ? cur + "\n\n" + p : p; }
if (cur) parts.push(cur);

const words = [], partStarts = [];
let offset = 0;
for (let i = 0; i < parts.length; i++) {
  const body = {
    text: parts[i], model_id: cfg.model, language_code: "es", voice_settings: cfg.settings,
    ...(i > 0 ? { previous_text: parts[i - 1].slice(-500) } : {}),
    ...(i < parts.length - 1 ? { next_text: parts[i + 1].slice(0, 500) } : {}),
  };
  const r = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${cfg.voice_id}/with-timestamps?output_format=mp3_44100_128`, {
    method: "POST", headers: { "xi-api-key": KEY, "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(`ElevenLabs ${r.status}: ${await r.text()}`);
  const j = await r.json();
  const a = j.alignment;
  partStarts.push(offset);
  fs.writeFileSync(path.join(out, `alignment_${i}.json`), JSON.stringify(a));
  let w = null;
  a.characters.forEach((c, k) => {
    if (/\s/.test(c)) { if (w) words.push(w); w = null; return; }
    const letter = /[\p{L}\p{N}]/u.test(c);
    if (!w) w = { w: "", start: +(a.character_start_times_seconds[k] + offset).toFixed(3), end: 0 };
    if (!w.w.match(/[\p{L}\p{N}]/u) && letter) w.start = +(a.character_start_times_seconds[k] + offset).toFixed(3);
    w.w += c;
    if (letter) w.end = +(a.character_end_times_seconds[k] + offset).toFixed(3);  // el final es la última letra, no la puntuación
  });
  if (w) words.push(w);
  fs.writeFileSync(path.join(out, `narration_${i}.mp3`), Buffer.from(j.audio_base64, "base64"));
  offset += a.character_end_times_seconds.at(-1) + 0.4;
  console.log(`parte ${i + 1}/${parts.length}: ${parts[i].length} caracteres`);
}
fs.writeFileSync(path.join(proj, "words.json"), JSON.stringify({ partStarts, duration: +offset.toFixed(3), words }, null, 1));
console.log(`${words.length} palabras, ${offset.toFixed(1)} s`);
