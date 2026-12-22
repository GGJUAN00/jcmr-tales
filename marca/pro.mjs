// JC Mundo Random · versión 3D: compone el arte generado + logo 3D en HTML.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const DIR = path.dirname(fileURLToPath(import.meta.url));
const url = (f) => 'file:///' + path.join(DIR, f).replace(/\\/g, '/');
const FONTFACE = "@font-face{font-family:JCMR;src:url('file:///C:/Windows/Fonts/ARLRDBD.TTF')}";
const LEMA = '¡Historias épicas que te atrapan!';

// Logo 3D en SVG: extrusión por capas, degradados, brillo y sombra.
export function logo3d() {
  const ink = '#1d0b3d';
  const layers = (txt, size, y, fill, depth, ext, outline) => {
    let s = '';
    for (let i = depth; i >= 1; i--) s += `<text y="${y + i * 2}" x="${i * 0.6}" font-size="${size}" fill="${ext}" stroke="${ext}" stroke-width="${outline}" stroke-linejoin="round">${txt}</text>`;
    s += `<text y="${y}" font-size="${size}" fill="${fill}" stroke="${ink}" stroke-width="${outline}" stroke-linejoin="round" paint-order="stroke">${txt}</text>`;
    return s;
  };
  return `
  <svg xmlns="http://www.w3.org/2000/svg" viewBox="-560 -330 1120 620" width="1120" height="620" style="overflow:visible">
    <defs>
      <linearGradient id="oro" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="#fff6b0"/><stop offset=".35" stop-color="#ffd23f"/><stop offset=".7" stop-color="#ffab00"/><stop offset="1" stop-color="#ff7b00"/>
      </linearGradient>
      <linearGradient id="hielo" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="#e6f6ff"/><stop offset="1" stop-color="#8fd8ff"/>
      </linearGradient>
      <linearGradient id="cinta" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0" stop-color="#ff3d8b"/><stop offset=".5" stop-color="#ff5fa2"/><stop offset="1" stop-color="#ff8a3d"/>
      </linearGradient>
      <linearGradient id="cintaBrillo" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/>
      </linearGradient>
      <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
        <feDropShadow dx="0" dy="14" stdDeviation="10" flood-color="#12002e" flood-opacity=".6"/>
        <feDropShadow dx="0" dy="0" stdDeviation="22" flood-color="#ffcf40" flood-opacity=".45"/>
      </filter>
      <filter id="sombra" x="-30%" y="-30%" width="160%" height="160%">
        <feDropShadow dx="0" dy="10" stdDeviation="8" flood-color="#12002e" flood-opacity=".55"/>
      </filter>
    </defs>
    <g font-family="JCMR, 'Arial Rounded MT Bold', sans-serif" text-anchor="middle">
      <g filter="url(#glow)">
        ${layers('JC', 300, -40, 'url(#oro)', 16, '#9a3d00', 30)}
        <text y="-40" font-size="300" fill="none" stroke="#fffbe0" stroke-width="5" opacity=".75" transform="translate(-5 -8)" style="mix-blend-mode:screen">JC</text>
        <path d="M-150 -250 l10 26 26 10 -26 10 -10 26 -10 -26 -26 -10 26 -10z" fill="#fff"/>
        <path d="M170 -150 l7 18 18 7 -18 7 -7 18 -7 -18 -18 -7 18 -7z" fill="#fff"/>
      </g>
      <g filter="url(#sombra)" transform="translate(0 112)">
        ${layers('<tspan fill="url(#oro)" font-size="138">M</tspan>UNDO <tspan fill="url(#oro)" font-size="138">R</tspan>ANDOM', 112, 0, 'url(#hielo)', 10, '#1a4f9c', 20)}
      </g>
      <g filter="url(#sombra)" transform="translate(0 214) rotate(-2)">
        <path d="M-380 -46 L380 -46 L404 -6 L380 34 L-380 34 L-404 -6 Z" fill="url(#cinta)" stroke="${ink}" stroke-width="8" stroke-linejoin="round"/>
        <path d="M-376 -40 L376 -40 L388 -16 L-388 -16 Z" fill="url(#cintaBrillo)"/>
        <text y="9" font-size="48" fill="#fff" stroke="${ink}" stroke-width="9" paint-order="stroke" stroke-linejoin="round">${LEMA}</text>
      </g>
    </g>
  </svg>`;
}

function banner() {
  // franja visible en todos los dispositivos: x 507-2053, y 508-931
  return `<!doctype html><html><head><meta charset="utf-8"><style>
  ${FONTFACE}
  html,body{margin:0;width:2560px;height:1440px;overflow:hidden;background:#2a1466}
  .bg{position:absolute;inset:-80px;background:url('${url('ia/banner_canva.png')}') center/cover;filter:blur(38px) saturate(1.2) brightness(.95)}
  .art{position:absolute;left:210px;top:350px;width:2048px;height:1152px;background:url('${url('ia/banner_canva.png')}') 0 0/100% 100%;
       -webkit-mask-image:linear-gradient(to bottom,transparent 0,#000 140px),linear-gradient(to right,transparent 0,#000 160px,#000 1880px,transparent 2048px);
       -webkit-mask-composite:source-in;mask-composite:intersect;filter:contrast(1.06) saturate(1.08)}
  .plate{position:absolute;left:1180px;top:470px;width:900px;height:520px;border-radius:50%;
         background:radial-gradient(closest-side,rgba(30,8,70,.55),rgba(30,8,70,.25) 60%,transparent)}
  .logo{position:absolute;left:1615px;top:712px;transform:translate(-50%,-50%) scale(.76)}
  .vig{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 50%,transparent 55%,rgba(10,0,40,.45))}
  </style></head><body>
  <div class="bg"></div><div class="art"></div><div class="vig"></div><div class="plate"></div>
  <div class="logo">${logo3d()}</div>
  </body></html>`;
}

function perfil() {
  return `<!doctype html><html><head><meta charset="utf-8"><style>
  html,body{margin:0;width:1080px;height:1080px;overflow:hidden;background:#000}
  .a{position:absolute;inset:0;background:url('${url('ia/perfil_canva.png')}') center/cover;filter:contrast(1.05) saturate(1.08)}
  </style></head><body><div class="a"></div></body></html>`;
}

function logoSolo() {
  return `<!doctype html><html><head><meta charset="utf-8"><style>${FONTFACE}
  html,body{margin:0;width:1400px;height:900px;overflow:hidden;background:transparent}
  .logo{position:absolute;left:700px;top:430px;transform:translate(-50%,-50%)}</style></head>
  <body><div class="logo">${logo3d()}</div></body></html>`;
}

fs.writeFileSync(path.join(DIR, 'banner_pro.html'), banner());
fs.writeFileSync(path.join(DIR, 'perfil_pro.html'), perfil());
fs.writeFileSync(path.join(DIR, 'logo_pro.html'), logoSolo());
console.log('ok');
