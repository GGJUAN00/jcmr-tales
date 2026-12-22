// Banner y foto de perfil limpios (sin logo ni texto).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const DIR = path.dirname(fileURLToPath(import.meta.url));
const url = (f) => 'file:///' + path.join(DIR, f).replace(/\\/g, '/');

// Arte original 2560x1440 escalado a 0.7 (1792x1008): la cara cae en la franja
// que ven computador y celular (y 508-931) y el resto se completa con el mismo
// arte desenfocado.
const banner = `<!doctype html><html><head><meta charset="utf-8"><style>
html,body{margin:0;width:2560px;height:1440px;overflow:hidden;background:#3a2a6a}
.bg{position:absolute;inset:-90px;background:url('${url('ia/banner_v2.png')}') center 30%/cover;filter:blur(34px) saturate(1.15)}
.art{position:absolute;left:384px;top:462px;width:1792px;height:1008px;background:url('${url('ia/banner_v2.png')}') 0 0/100% 100%;
  -webkit-mask-image:linear-gradient(to bottom,transparent 0,#000 120px),linear-gradient(to right,transparent 0,#000 150px,#000 1642px,transparent 1792px);
  -webkit-mask-composite:source-in;mask-composite:intersect;filter:contrast(1.05) saturate(1.06)}
.vig{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 52%,transparent 50%,rgba(20,5,50,.35))}
</style></head><body><div class="bg"></div><div class="art"></div><div class="vig"></div></body></html>`;

const perfil = `<!doctype html><html><head><meta charset="utf-8"><style>
html,body{margin:0;width:1080px;height:1080px;overflow:hidden;background:#000}
.a{position:absolute;inset:0;background:url('${url('ia/perfil_v2.png')}') center/cover;filter:contrast(1.04) saturate(1.06)}
</style></head><body><div class="a"></div></body></html>`;

fs.writeFileSync(path.join(DIR, 'banner_limpio.html'), banner);
fs.writeFileSync(path.join(DIR, 'perfil_limpio.html'), perfil);
console.log('ok');
