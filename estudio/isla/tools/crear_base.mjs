// Escribe story.json y voices.json (es/en) a partir de una lista [id, voz, texto es, texto en].
import fs from 'fs';
export function crear(slug, titulo, ES, extra = {}) {
  const EN = process.argv[2] === 'en', P = `isla/projects/${slug}${EN ? '_en' : ''}/`;
  fs.mkdirSync(P, { recursive: true });
  if (fs.existsSync(P + 'story.json') && !process.argv.includes('--otra')) throw Error('story.json ya existe');
  fs.writeFileSync(P + 'story.json', JSON.stringify({ title: titulo, names: ['JC'], style: 'pro', lines: ES.map(([id, speaker, t, en]) => ({ id, speaker, text: EN ? (t.match(/^\[[^\]]*\] /)?.[0] ?? '') + en : t })), sound_words: [], fx: [], banners: [], sfx: [] }, null, 1));
  const v = JSON.parse(fs.readFileSync('isla/projects/lava/voices.json', 'utf8')), c = JSON.parse(fs.readFileSync('isla/projects/ceros/voices.json', 'utf8'));
  for (const k of ['abuela', 'abuelo']) v.voices[k] = c.voices[k];
  fs.writeFileSync(P + 'voices.json', JSON.stringify(v, null, 1));
}
