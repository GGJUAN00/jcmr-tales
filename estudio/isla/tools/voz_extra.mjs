// Agrega voces extra a voices.json de un proyecto (es y en). node: import { vozExtra } ...
import fs from 'fs';
export const V = { aurora: 'aYQAm4rWuigkeuRA5i92', regina: 'eBthAb30UYbt2nojGXeA', marlene: 'JYyJjNPfmNJdaby8LdZs', charlie: 'Yb8JGzcZyW5YYzenhRCm' };
export function vozExtra(slug, extra) {
  const P = `isla/projects/${slug}${process.argv[2] === 'en' ? '_en' : ''}/voices.json`, v = JSON.parse(fs.readFileSync(P, 'utf8'));
  for (const [k, [id, nombre]] of Object.entries(extra)) v.voices[k] = { ...v.voices.mama, voice_id: id, _nombre: nombre };
  fs.writeFileSync(P, JSON.stringify(v, null, 1));
}
