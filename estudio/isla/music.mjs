// Compone música original con ElevenLabs Music a partir de un plan por secciones.
//   node isla/music.mjs <proyecto> <plan.json> <salida.mp3>
// plan.json: { positive_global_styles, negative_global_styles, sections: [{ section_name, positive_local_styles,
//              negative_local_styles, duration_ms, lines: [] }] }
// La clave se lee de ELEVENLABS_API_KEY (nunca se imprime).
import fs from "node:fs";
import path from "node:path";

const [proj, planFile, out] = process.argv.slice(2);
const key = process.env.ELEVENLABS_API_KEY;
if (!key) throw new Error("Falta ELEVENLABS_API_KEY");
const plan = JSON.parse(fs.readFileSync(planFile, "utf8"));
const total = plan.sections.reduce((a, s) => a + s.duration_ms, 0);
console.log(`[musica] ${plan.sections.length} secciones, ${(total / 1000).toFixed(1)} s`);
const res = await fetch("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_128", {
  method: "POST",
  headers: { "xi-api-key": key, "Content-Type": "application/json" },
  body: JSON.stringify({ composition_plan: plan, model_id: "music_v1" }),
});
if (!res.ok) {
  console.error(`[musica] error ${res.status}: ${(await res.text()).slice(0, 600)}`);
  process.exit(1);
}
const buf = Buffer.from(await res.arrayBuffer());
fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
fs.writeFileSync(out, buf);
console.log(`[musica] listo: ${out} (${(buf.length / 1e6).toFixed(2)} MB)`);
