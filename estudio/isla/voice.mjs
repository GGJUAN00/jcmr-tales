// Voces de un proyecto: una pista por línea del story.json, con tiempos por palabra para los subtítulos.
//
//   node isla/voice.mjs --list-voices                   lista las voces de tu cuenta de ElevenLabs
//   node isla/voice.mjs isla/projects/piloto --dry      cuenta caracteres (créditos) sin gastar nada
//   node isla/voice.mjs isla/projects/piloto            genera con ElevenLabs (solo las líneas que faltan)
//   node isla/voice.mjs isla/projects/piloto --force    regenera todas
//   node isla/voice.mjs isla/projects/piloto --only n2,t1   regenera solo esas
//   node isla/voice.mjs isla/projects/piloto --standin  voz de prueba de Windows (gratis, robótica)
//
// La clave se lee de la variable de entorno ELEVENLABS_API_KEY; nunca se guarda en archivos del proyecto.
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const args = process.argv.slice(2);
const flag = (n) => args.includes(n);
const opt = (n) => (args.includes(n) ? args[args.indexOf(n) + 1] : null);
const HERE = path.dirname(new URL(import.meta.url).pathname.replace(/^\/(\w:)/, "$1"));
let cfg = JSON.parse(fs.readFileSync(path.join(HERE, "voices.json"), "utf8"));
const API = "https://api.elevenlabs.io/v1";
const KEY = process.env.ELEVENLABS_API_KEY;

if (flag("--list-voices")) {
  if (!KEY) throw new Error("Falta ELEVENLABS_API_KEY (ver isla/LEEME.md).");
  const r = await fetch(`${API}/voices`, { headers: { "xi-api-key": KEY } });
  if (!r.ok) throw new Error(`ElevenLabs ${r.status}: ${await r.text()}`);
  for (const v of (await r.json()).voices) {
    const l = v.labels || {};
    console.log(`${v.voice_id}  ${v.name.padEnd(28)} ${[l.gender, l.age, l.accent, l.language, l.description].filter(Boolean).join(", ")}`);
  }
  process.exit(0);
}

const proj = args.find((a) => !a.startsWith("--") && fs.existsSync(path.join(a, "story.json")));
if (!proj) throw new Error("Uso: node isla/voice.mjs <carpeta del proyecto> [--standin|--dry|--force|--only a,b]");
const story = JSON.parse(fs.readFileSync(path.join(proj, "story.json"), "utf8"));
// voces propias del proyecto (si existen) por encima de las globales
if (fs.existsSync(path.join(proj, "voices.json"))) {
  const pv = JSON.parse(fs.readFileSync(path.join(proj, "voices.json"), "utf8"));
  cfg = { ...cfg, model: pv.model ?? cfg.model, voices: { ...cfg.voices, ...pv.voices } };
}
const outDir = path.join(proj, "audio");
fs.mkdirSync(outDir, { recursive: true });
const only = opt("--only")?.split(",");

// palabras con tiempos a partir de la alineación por caracteres de ElevenLabs
const wordsFromChars = (chars, starts, ends) => {
  const words = [];
  let cur = null;
  chars.forEach((c, i) => {
    if (/\s/.test(c)) { if (cur) words.push(cur); cur = null; return; }
    if (!cur) cur = { w: "", start: starts[i], end: ends[i] };
    cur.w += c;
    cur.end = ends[i];
  });
  if (cur) words.push(cur);
  return words;
};

// sin alineación real: reparte la duración según el largo de cada palabra
const wordsEven = (text, dur, lead = 0.08, tail = 0.12) => {
  const ws = text.split(/\s+/).filter(Boolean);
  const total = ws.reduce((n, w) => n + w.length + 2, 0);
  let t = lead;
  const span = Math.max(0.2, dur - lead - tail);
  return ws.map((w) => { const d = ((w.length + 2) / total) * span; const o = { w, start: t, end: t + d }; t += d; return o; });
};

const wavDuration = (file) => {
  const b = fs.readFileSync(file);
  let i = 12, byteRate = 0;
  while (i < b.length - 8) {
    const id = b.toString("ascii", i, i + 4), size = b.readUInt32LE(i + 4);
    if (id === "fmt ") byteRate = b.readUInt32LE(i + 16);
    if (id === "data") return size / byteRate;
    i += 8 + size + (size % 2);
  }
  throw new Error("WAV sin datos: " + file);
};

let chars = 0;
for (const ln of story.lines) {
  if (only && !only.includes(ln.id)) continue;
  const base = path.join(outDir, ln.id);
  const have = fs.existsSync(base + ".json");
  if (have && !flag("--force") && !only) continue;
  chars += ln.text.length;
  if (flag("--dry")) continue;

  if (flag("--standin")) {
    const v = cfg.standin[ln.speaker] || cfg.standin.narrador;
    const esc = ln.text.replace(/&/g, "&amp;").replace(/</g, "&lt;");
    const ssml = `<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="es-ES"><prosody pitch="${v.pitch}">${esc}</prosody></speak>`;
    fs.writeFileSync(base + ".ssml", ssml, "utf8");
    execFileSync("powershell", ["-NoProfile", "-ExecutionPolicy", "Bypass", "-File", path.join(HERE, "tools", "standin.ps1"),
      "-Ssml", base + ".ssml", "-Out", base + ".wav", "-Rate", String(v.rate)], { stdio: "inherit" });
    fs.rmSync(base + ".ssml");
    for (const ext of [".mp3"]) fs.rmSync(base + ext, { force: true });
    const dur = wavDuration(base + ".wav");
    fs.writeFileSync(base + ".json", JSON.stringify({ file: ln.id + ".wav", duration: dur, standin: true, words: wordsEven(ln.text, dur) }, null, 1));
    console.log(`prueba  ${ln.id} ${dur.toFixed(2)} s  ${ln.text}`);
    continue;
  }

  if (!KEY) throw new Error("Falta ELEVENLABS_API_KEY (ver isla/LEEME.md). Para probar gratis usa --standin.");
  const v = cfg.voices[ln.speaker];
  if (!v?.voice_id) throw new Error(`Falta voice_id para "${ln.speaker}" en isla/voices.json`);
  const r = await fetch(`${API}/text-to-speech/${v.voice_id}/with-timestamps?output_format=mp3_44100_128`, {
    method: "POST",
    headers: { "xi-api-key": KEY, "Content-Type": "application/json" },
    body: JSON.stringify({
      text: ln.text, model_id: cfg.model, language_code: "es",
      voice_settings: { stability: v.stability, similarity_boost: v.similarity_boost, style: v.style, use_speaker_boost: true, speed: v.speed },
    }),
  });
  if (!r.ok) throw new Error(`ElevenLabs ${r.status} en ${ln.id}: ${await r.text()}`);
  const j = await r.json();
  fs.writeFileSync(base + ".mp3", Buffer.from(j.audio_base64, "base64"));
  fs.rmSync(base + ".wav", { force: true });
  const a = j.alignment;
  const words = wordsFromChars(a.characters, a.character_start_times_seconds, a.character_end_times_seconds);
  const dur = a.character_end_times_seconds.at(-1) + 0.15;
  fs.writeFileSync(base + ".json", JSON.stringify({ file: ln.id + ".mp3", duration: dur, words }, null, 1));
  console.log(`eleven  ${ln.id} ${dur.toFixed(2)} s  ${ln.text}`);
}
console.log(`${chars} caracteres${flag("--dry") ? " (no se generó nada)" : ""}.`);
