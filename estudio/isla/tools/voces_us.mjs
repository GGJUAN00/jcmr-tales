// Voces nativas de EE. UU. (ElevenLabs) para los videos completos en inglés.  import { vocesUS } from ...; vocesUS(slug, {extra})
import fs from 'fs';
export const US = {
  chris: 'iP95p4xoKVk53GoZ742B',   // narrador y JC adulto: cercano, natural
  laura: 'FGY2WhTYpPnrIDTdsKH5',   // niños (JC niño, el hijo, la niña de 1985)
  sarah: 'EXAVITQu4vr4xnSDxMaL',   // mamá joven
  matilda: 'XrExE9yKIg1WjnnlVkGX', // bisabuela / abuela
  jessica: 'cgSgspJ2msm6clMCkdW9', // abuela pícara
  river: 'SAz9YHcvj6GT2YYXdXww',   // máquinas (refrigerador inteligente)
  eric: 'cjVigY5qzO86Huf0OWal',    // doctor
  bill: 'pqHfZKP75CvOlQylNhV4',    // abuelo
};
const v = (id, nombre, st = 0.45, style = 0.5, speed = 1.1) => ({ voice_id: id, _nombre: nombre, stability: st, similarity_boost: 0.8, style, speed });
export function vocesUS(slug, extra = {}) {
  const voices = {
    narrador: v(US.chris, 'Chris (JC grown-up, narrating)', 0.45, 0.5, 1.12),
    jc: v(US.chris, 'Chris (JC grown-up, on screen)', 0.4, 0.65, 1.12),
    nino: v(US.laura, 'Laura (kid JC)', 0.35, 0.7, 1.1),
    hijo: v(US.laura, 'Laura (JC\'s son)', 0.35, 0.7, 1.1),
    nina: v(US.laura, 'Laura (mom as a girl, 1985)', 0.35, 0.7, 1.1),
    mama: v(US.sarah, 'Sarah (mom)', 0.45, 0.5, 1.1),
    bisa: v(US.matilda, 'Matilda (great-grandma, 1985)', 0.45, 0.55, 1.08),
    abuela: v(US.matilda, 'Matilda (mom now grandma, sly)', 0.4, 0.65, 1.08),
    ...extra,
  };
  fs.writeFileSync(`isla/projects/${slug}/voices.json`, JSON.stringify({ model: 'eleven_v4', voices }, null, 1));
}
export { v as voz };
