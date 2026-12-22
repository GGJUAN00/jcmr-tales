// Crea efectos de sonido originales con ElevenLabs (sound generation) y los guarda en sfx/<nombre>.mp3.
//   node isla/sonido/gen_sfx.mjs lista.json        lista.json: [{ "name": "timbre", "text": "...", "dur": 3 }]
// No repite los que ya existen. Anota cada uno en sfx/credits.json (origen: generado con ElevenLabs).
import fs from "node:fs";
import path from "node:path";

const KEY = process.env.ELEVENLABS_API_KEY;
if (!KEY) throw new Error("Falta ELEVENLABS_API_KEY");
const here = path.dirname(new URL(import.meta.url).pathname.replace(/^\/(\w:)/, "$1"));
const sfxDir = path.resolve(here, "..", "..", "sfx");
const list = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const credFile = path.join(sfxDir, "credits.json");
let cred = {};
try { cred = JSON.parse(fs.readFileSync(credFile, "utf8")); } catch {}
let n = 0;
for (const s of list) {
  const out = path.join(sfxDir, `${s.name}.mp3`);
  if (fs.existsSync(out) || fs.existsSync(path.join(sfxDir, `${s.name}.wav`))) { console.log(`ya existe ${s.name}`); continue; }
  const r = await fetch("https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128", {
    method: "POST",
    headers: { "xi-api-key": KEY, "Content-Type": "application/json" },
    body: JSON.stringify({ text: s.text, duration_seconds: s.dur, prompt_influence: s.influence ?? 0.5 }),
  });
  if (!r.ok) { console.error(`error ${s.name}: ${r.status} ${(await r.text()).slice(0, 200)}`); continue; }
  fs.writeFileSync(out, Buffer.from(await r.arrayBuffer()));
  if (!Array.isArray(cred)) cred[s.name] = { source: "ElevenLabs sound generation (original, uso comercial con plan de pago)", prompt: s.text };
  console.log(`ok ${s.name} (${s.dur} s)`);
  n++;
}
if (!Array.isArray(cred)) fs.writeFileSync(credFile, JSON.stringify(cred, null, 1));
console.log(`[sfx] ${n} efectos nuevos`);
