// Identidad "JC Mundo Random" (JCMR): avatar, banner y logo en SVG -> HTML.
// Uso: node marca/marca.mjs   (luego marca/exportar.ps1 los pasa a PNG)
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const DIR = path.dirname(fileURLToPath(import.meta.url));
const INK = '#2b1d3f';
const FONT = "JCMRFont, 'Arial Rounded MT Bold', sans-serif";
const FONTFACE = "@font-face{font-family:JCMRFont;src:url('file:///C:/Windows/Fonts/ARLRDBD.TTF')}";

// ---------- personaje JC (busto, caja 400x430) ----------
export const LOOK = {
  skin: '#e2a477', skinShade: '#c98557', hair: '#3a2416',
  cap: '#1fb6d1', capShade: '#168fa6', brim: '#ffc93c',
  hoodie: '#ff6b35', hoodieShade: '#e04f1c', iris: '#5a3118',
};

function jc({ wave = false } = {}) {
  const L = LOOK, s = `stroke="${INK}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"`;
  const arm = wave ? `
    <path d="M318 352 C350 330 368 300 374 262" fill="none" stroke="${INK}" stroke-width="44" stroke-linecap="round"/>
    <path d="M318 352 C350 330 368 300 374 262" fill="none" stroke="${L.hoodie}" stroke-width="32" stroke-linecap="round"/>
    <g transform="translate(376 238) rotate(-10)">
      <rect x="-27" y="-58" width="16" height="40" rx="8" fill="${L.skin}" ${s} stroke-width="5"/>
      <rect x="-10" y="-64" width="16" height="44" rx="8" fill="${L.skin}" ${s} stroke-width="5"/>
      <rect x="7" y="-60" width="16" height="42" rx="8" fill="${L.skin}" ${s} stroke-width="5"/>
      <rect x="23" y="-50" width="14" height="34" rx="7" fill="${L.skin}" ${s} stroke-width="5"/>
      <rect x="-48" y="-18" width="34" height="16" rx="8" fill="${L.skin}" ${s} stroke-width="5" transform="rotate(-35 -30 -10)"/>
      <path d="M-30 -28 Q-32 18 4 22 Q38 20 38 -26 Z" fill="${L.skin}" ${s} stroke-width="5"/>
      <path d="M-20 -28 L30 -28" stroke="${L.skin}" stroke-width="8"/>
      <ellipse cx="4" cy="2" rx="12" ry="9" fill="${L.skinShade}" opacity=".4"/>
    </g>` : '';
  return `
  <g>
    ${arm}
    <!-- cuerpo / buzo -->
    <path d="M54 432 C54 338 112 300 200 300 C288 300 346 338 346 432 Z" fill="${L.hoodie}" ${s}/>
    <path d="M70 430 C74 372 100 340 140 326 L150 430 Z" fill="${L.hoodieShade}" opacity=".55"/>
    <path d="M118 316 Q200 372 282 316 Q262 286 200 288 Q138 286 118 316 Z" fill="${L.hoodieShade}" ${s}/>
    <rect x="174" y="262" width="52" height="46" rx="14" fill="${L.skinShade}" ${s}/>
    <path d="M178 334 L172 384 M222 334 L228 384" ${s} fill="none" stroke-width="5"/>
    <circle cx="172" cy="390" r="8" fill="#fff" ${s} stroke-width="4"/>
    <circle cx="228" cy="390" r="8" fill="#fff" ${s} stroke-width="4"/>
    <g transform="translate(268 384)">
      <circle r="24" fill="${L.brim}" ${s} stroke-width="5"/>
      <path d="M0 -14 L4 -4 L15 -4 L6 3 L9 14 L0 7 L-9 14 L-6 3 L-15 -4 L-4 -4 Z" fill="#fff" stroke="${INK}" stroke-width="2.5" stroke-linejoin="round"/>
    </g>
    <!-- orejas -->
    <ellipse cx="94" cy="206" rx="22" ry="28" fill="${L.skin}" ${s}/>
    <ellipse cx="306" cy="206" rx="22" ry="28" fill="${L.skin}" ${s}/>
    <ellipse cx="96" cy="208" rx="9" ry="13" fill="${L.skinShade}"/>
    <ellipse cx="304" cy="208" rx="9" ry="13" fill="${L.skinShade}"/>
    <!-- cabeza -->
    <ellipse cx="200" cy="196" rx="108" ry="104" fill="${L.skin}" ${s}/>
    <path d="M110 240 Q130 296 200 300 Q150 288 124 240 Z" fill="${L.skinShade}" opacity=".45"/>
    <!-- pelo -->
    <path d="M100 176 Q96 214 112 226 Q110 200 122 186 Z" fill="${L.hair}" ${s} stroke-width="5"/>
    <path d="M300 176 Q304 214 288 226 Q290 200 278 186 Z" fill="${L.hair}" ${s} stroke-width="5"/>
    <path d="M128 170 Q136 196 156 192 Q150 206 172 204 Q170 188 184 176 Z" fill="${L.hair}" ${s} stroke-width="5"/>
    <!-- gorra -->
    <path d="M90 172 C86 70 314 70 310 172 Z" fill="${L.cap}" ${s}/>
    <path d="M122 110 C150 82 196 76 226 82 C180 90 150 108 134 140 Z" fill="#fff" opacity=".35"/>
    <path d="M200 84 L200 172" stroke="${L.capShade}" stroke-width="4"/>
    <circle cx="200" cy="80" r="9" fill="${L.brim}" ${s} stroke-width="4"/>
    <g transform="translate(200 132)">
      <circle r="30" fill="#fff" ${s} stroke-width="5"/>
      <text y="11" text-anchor="middle" font-family="${FONT}" font-size="30" fill="${L.hoodie}" stroke="${INK}" stroke-width="1.5">JC</text>
    </g>
    <path d="M86 168 Q200 146 336 162 Q356 172 340 186 Q250 172 100 186 Q80 182 86 168 Z" fill="${L.brim}" ${s}/>
    <!-- cejas -->
    <path d="M136 196 Q158 182 180 192" fill="none" stroke="${L.hair}" stroke-width="10" stroke-linecap="round"/>
    <path d="M220 190 Q244 178 266 194" fill="none" stroke="${L.hair}" stroke-width="10" stroke-linecap="round"/>
    <!-- ojos -->
    <ellipse cx="160" cy="228" rx="25" ry="29" fill="#fff" ${s} stroke-width="5"/>
    <ellipse cx="242" cy="228" rx="25" ry="29" fill="#fff" ${s} stroke-width="5"/>
    <circle cx="164" cy="230" r="17" fill="${L.iris}"/>
    <circle cx="238" cy="230" r="17" fill="${L.iris}"/>
    <circle cx="164" cy="231" r="9" fill="#120a08"/>
    <circle cx="238" cy="231" r="9" fill="#120a08"/>
    <circle cx="158" cy="222" r="6.5" fill="#fff"/><circle cx="170" cy="238" r="3" fill="#fff"/>
    <circle cx="232" cy="222" r="6.5" fill="#fff"/><circle cx="244" cy="238" r="3" fill="#fff"/>
    <!-- mejillas, nariz, boca -->
    <ellipse cx="122" cy="262" rx="18" ry="11" fill="#ff7a8a" opacity=".55"/>
    <ellipse cx="280" cy="262" rx="18" ry="11" fill="#ff7a8a" opacity=".55"/>
    <path d="M196 248 Q206 258 196 264" fill="none" stroke="${L.skinShade}" stroke-width="6" stroke-linecap="round"/>
    <path d="M152 270 Q201 284 250 270 Q246 322 201 324 Q156 322 152 270 Z" fill="#5c1830" ${s} stroke-width="5"/>
    <path d="M156 274 Q201 286 246 274 L244 288 Q201 298 158 288 Z" fill="#fff"/>
    <path d="M176 314 Q201 296 226 314 Q214 324 201 324 Q188 324 176 314 Z" fill="#ff6f8e"/>
  </g>`;
}

// ---------- stickers de los mundos ----------
const ICONS = {
  cohete: { bg: '#3d2c8d', g: `
    <circle cx="-48" cy="-44" r="4" fill="#fff"/><circle cx="50" cy="-58" r="3" fill="#fff"/><circle cx="-60" cy="30" r="3" fill="#ffe27a"/>
    <circle cx="46" cy="40" r="22" fill="#ff9f1c" stroke="${INK}" stroke-width="5"/><ellipse cx="46" cy="40" rx="38" ry="9" fill="none" stroke="#ffe27a" stroke-width="6" transform="rotate(-20 46 40)"/>
    <g transform="rotate(35)">
      <path d="M-14 42 Q0 84 14 42 Z" fill="#ffd23f" stroke="${INK}" stroke-width="4"/>
      <path d="M-20 30 L-38 50 L-20 46 Z M20 30 L38 50 L20 46 Z" fill="#ff4d6d" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/>
      <path d="M0 -62 C30 -34 26 20 20 44 L-20 44 C-26 20 -30 -34 0 -62 Z" fill="#fff" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/>
      <path d="M0 -62 C14 -50 20 -40 22 -32 L-22 -32 C-20 -40 -14 -50 0 -62 Z" fill="#ff4d6d" stroke="${INK}" stroke-width="5"/>
      <circle cx="0" cy="-6" r="12" fill="#6ee7ff" stroke="${INK}" stroke-width="5"/>
    </g>` },
  dino: { bg: '#ffe27a', g: `
    <path d="M-62 40 Q-50 -6 -10 -4 L-6 -40 Q-4 -68 28 -66 Q62 -64 62 -36 Q62 -12 30 -12 L22 -12 Q34 20 20 44 Z" fill="#5ccf5a" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/>
    <path d="M-40 6 L-32 -12 L-24 2 L-16 -16 L-8 -2" fill="#ffd23f" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>
    <circle cx="30" cy="-44" r="9" fill="#fff" stroke="${INK}" stroke-width="4"/><circle cx="32" cy="-43" r="4.5" fill="${INK}"/>
    <path d="M34 -24 Q48 -20 56 -28" fill="none" stroke="${INK}" stroke-width="4" stroke-linecap="round"/>
    <ellipse cx="46" cy="-34" rx="7" ry="4" fill="#ff7a8a" opacity=".6"/>
    <path d="M-18 44 L-16 62 M10 44 L12 62" stroke="${INK}" stroke-width="12" stroke-linecap="round"/>
    <path d="M-18 44 L-16 62 M10 44 L12 62" stroke="#5ccf5a" stroke-width="5" stroke-linecap="round"/>` },
  castillo: { bg: '#8fd3ff', g: `
    <path d="M-60 60 L-60 -10 L-48 -10 L-48 -22 L-36 -22 L-36 -10 L-24 -10 L-24 -40 L24 -40 L24 -10 L36 -10 L36 -22 L48 -22 L48 -10 L60 -10 L60 60 Z" fill="#c9b6ff" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/>
    <path d="M-24 -40 L0 -72 L24 -40 Z" fill="#ff5fa2" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/>
    <path d="M0 -72 L0 -92 L20 -86 L0 -80" fill="#ffd23f" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>
    <path d="M-16 60 L-16 26 Q0 8 16 26 L16 60 Z" fill="#7a4a2a" stroke="${INK}" stroke-width="5"/>
    <circle cx="0" cy="-16" r="8" fill="#ffd23f" stroke="${INK}" stroke-width="4"/>` },
  cofre: { bg: '#2ec4b6', g: `
    <circle cx="-30" cy="-22" r="11" fill="#ffd23f" stroke="${INK}" stroke-width="4"/><circle cx="-6" cy="-32" r="11" fill="#ffd23f" stroke="${INK}" stroke-width="4"/><circle cx="20" cy="-24" r="11" fill="#ffd23f" stroke="${INK}" stroke-width="4"/>
    <path d="M-52 -10 Q0 -44 52 -10 L52 4 L-52 4 Z" fill="#a0612f" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/>
    <rect x="-56" y="4" width="112" height="56" rx="8" fill="#b8733a" stroke="${INK}" stroke-width="6"/>
    <path d="M-30 4 L-30 60 M30 4 L30 60" stroke="#ffd23f" stroke-width="9"/>
    <rect x="-10" y="-2" width="20" height="24" rx="4" fill="#ffd23f" stroke="${INK}" stroke-width="4"/>
    <path d="M44 -46 L48 -36 L58 -34 L48 -30 L44 -20 L40 -30 L30 -34 L40 -36 Z" fill="#fff"/>` },
  fantasma: { bg: '#9b5de5', g: `
    <path d="M-44 56 L-44 -8 Q-44 -64 0 -64 Q44 -64 44 -8 L44 56 L30 44 L16 58 L0 44 L-16 58 L-30 44 Z" fill="#fff" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/>
    <ellipse cx="-16" cy="-14" rx="8" ry="11" fill="${INK}"/><ellipse cx="16" cy="-14" rx="8" ry="11" fill="${INK}"/>
    <circle cx="-13" cy="-18" r="3" fill="#fff"/><circle cx="19" cy="-18" r="3" fill="#fff"/>
    <path d="M-12 8 Q0 20 12 8" fill="#ff6f8e" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>
    <ellipse cx="-30" cy="4" rx="8" ry="5" fill="#ff7a8a" opacity=".55"/><ellipse cx="30" cy="4" rx="8" ry="5" fill="#ff7a8a" opacity=".55"/>` },
  pulpo: { bg: '#2d7dd2', g: `
    <circle cx="-52" cy="-40" r="7" fill="none" stroke="#bfefff" stroke-width="4"/><circle cx="54" cy="-30" r="5" fill="none" stroke="#bfefff" stroke-width="4"/>
    <path d="M-40 10 Q-58 40 -44 60 M-20 14 Q-30 46 -14 62 M0 16 Q2 46 16 62 M20 14 Q38 40 32 62 M40 10 Q62 30 56 52" fill="none" stroke="${INK}" stroke-width="18" stroke-linecap="round"/>
    <path d="M-40 10 Q-58 40 -44 60 M-20 14 Q-30 46 -14 62 M0 16 Q2 46 16 62 M20 14 Q38 40 32 62 M40 10 Q62 30 56 52" fill="none" stroke="#ff70a6" stroke-width="8" stroke-linecap="round"/>
    <ellipse cx="0" cy="-16" rx="46" ry="42" fill="#ff70a6" stroke="${INK}" stroke-width="6"/>
    <circle cx="-16" cy="-14" r="10" fill="#fff" stroke="${INK}" stroke-width="4"/><circle cx="16" cy="-14" r="10" fill="#fff" stroke="${INK}" stroke-width="4"/>
    <circle cx="-14" cy="-13" r="5" fill="${INK}"/><circle cx="18" cy="-13" r="5" fill="${INK}"/>
    <path d="M-8 8 Q0 14 8 8" fill="none" stroke="${INK}" stroke-width="4" stroke-linecap="round"/>` },
  robot: { bg: '#ff9f1c', g: `
    <path d="M0 -46 L0 -64" stroke="${INK}" stroke-width="6"/><circle cx="0" cy="-68" r="9" fill="#ff4d6d" stroke="${INK}" stroke-width="5"/>
    <rect x="-56" y="-14" width="12" height="28" rx="5" fill="#9aa5b8" stroke="${INK}" stroke-width="5"/><rect x="44" y="-14" width="12" height="28" rx="5" fill="#9aa5b8" stroke="${INK}" stroke-width="5"/>
    <rect x="-46" y="-46" width="92" height="84" rx="18" fill="#d6deea" stroke="${INK}" stroke-width="6"/>
    <rect x="-34" y="-32" width="68" height="34" rx="10" fill="#22304a"/>
    <circle cx="-16" cy="-15" r="8" fill="#6ee7ff"/><circle cx="16" cy="-15" r="8" fill="#6ee7ff"/>
    <rect x="-22" y="14" width="44" height="14" rx="5" fill="#fff" stroke="${INK}" stroke-width="4"/>
    <path d="M-11 14 L-11 28 M0 14 L0 28 M11 14 L11 28" stroke="${INK}" stroke-width="3"/>` },
  ovni: { bg: '#1b1f4b', g: `
    <circle cx="-50" cy="-50" r="3" fill="#fff"/><circle cx="48" cy="-56" r="4" fill="#ffe27a"/><circle cx="-58" cy="10" r="3" fill="#fff"/>
    <path d="M-26 14 L-44 70 L44 70 L26 14 Z" fill="#b6ff7a" opacity=".45"/>
    <path d="M-28 -8 Q-28 -46 0 -46 Q28 -46 28 -8 Z" fill="#9ff0ff" stroke="${INK}" stroke-width="5"/>
    <circle cx="0" cy="-22" r="12" fill="#5ccf5a" stroke="${INK}" stroke-width="4"/><circle cx="-4" cy="-24" r="4" fill="${INK}"/><circle cx="5" cy="-24" r="4" fill="${INK}"/>
    <ellipse cx="0" cy="2" rx="62" ry="20" fill="#d6deea" stroke="${INK}" stroke-width="6"/>
    <circle cx="-36" cy="4" r="6" fill="#ffd23f"/><circle cx="-12" cy="10" r="6" fill="#ff5fa2"/><circle cx="12" cy="10" r="6" fill="#6ee7ff"/><circle cx="36" cy="4" r="6" fill="#ffd23f"/>` },
  mago: { bg: '#5ccf5a', g: `
    <path d="M-56 46 Q0 26 56 46 Q0 66 -56 46 Z" fill="#4b2a99" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/>
    <path d="M-38 42 L-6 -70 Q8 -50 34 -62 Q16 -40 38 42 Q0 30 -38 42 Z" fill="#6b3fd4" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/>
    <path d="M-30 30 Q0 20 32 30 L34 40 Q0 30 -34 40 Z" fill="#ffd23f" stroke="${INK}" stroke-width="4"/>
    <path d="M-2 -20 L3 -9 L15 -9 L5 -2 L9 10 L-2 3 L-12 10 L-9 -2 L-18 -9 L-7 -9 Z" fill="#ffd23f"/>
    <circle cx="14" cy="-38" r="5" fill="#fff"/><circle cx="-14" cy="16" r="4" fill="#6ee7ff"/>` },
  barco: { bg: '#6ec8ff', g: `
    <path d="M0 -66 L0 24" stroke="${INK}" stroke-width="6"/>
    <path d="M4 -60 Q46 -30 4 4 Z" fill="#fff" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/>
    <path d="M-4 -50 Q-40 -26 -4 0 Z" fill="#ffd23f" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/>
    <path d="M0 -66 L22 -60 L0 -54" fill="#ff4d6d" stroke="${INK}" stroke-width="3" stroke-linejoin="round"/>
    <path d="M-58 18 L58 18 L40 50 L-40 50 Z" fill="#b8733a" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/>
    <circle cx="-20" cy="32" r="6" fill="#ffd23f" stroke="${INK}" stroke-width="3"/><circle cx="4" cy="32" r="6" fill="#ffd23f" stroke="${INK}" stroke-width="3"/><circle cx="28" cy="32" r="6" fill="#ffd23f" stroke="${INK}" stroke-width="3"/>
    <path d="M-90 62 Q-70 48 -50 62 Q-30 76 -10 62 Q10 48 30 62 Q50 76 70 62 Q90 48 100 62 L100 100 L-100 100 Z" fill="#2d7dd2" stroke="${INK}" stroke-width="5"/>` },
  nube: { bg: '#ff70a6', g: `
    <path d="M-30 34 Q-30 48 -24 54" stroke="#ffd23f" stroke-width="10" stroke-linecap="round"/><path d="M0 38 Q0 52 4 60" stroke="#6ee7ff" stroke-width="10" stroke-linecap="round"/><path d="M28 34 Q30 46 26 56" stroke="#5ccf5a" stroke-width="10" stroke-linecap="round"/>
    <path d="M-56 26 Q-70 4 -48 -8 Q-50 -42 -16 -40 Q0 -66 28 -48 Q58 -50 54 -18 Q74 -4 58 22 Q50 34 30 32 L-38 32 Q-52 34 -56 26 Z" fill="#b9bfcc" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/>
    <path d="M-22 -8 Q-14 -14 -6 -8 M8 -8 Q16 -14 24 -8" fill="none" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>
    <ellipse cx="1" cy="10" rx="8" ry="6" fill="${INK}"/>
    <ellipse cx="-30" cy="4" rx="8" ry="5" fill="#ff7a8a" opacity=".55"/><ellipse cx="34" cy="4" rx="8" ry="5" fill="#ff7a8a" opacity=".55"/>` },
};

function sticker(name, x, y, sc = 1, rot = 0) {
  const ic = ICONS[name];
  return `<g transform="translate(${x} ${y}) rotate(${rot}) scale(${sc})" filter="url(#sombra)">
    <circle r="104" fill="#fff" stroke="${INK}" stroke-width="7"/>
    <circle r="88" fill="${ic.bg}"/>
    <clipPath id="c-${name}"><circle r="88"/></clipPath>
    <g clip-path="url(#c-${name})">${ic.g}</g>
    <circle r="88" fill="none" stroke="${INK}" stroke-width="4" opacity=".25"/>
  </g>`;
}

// ---------- fondo: rayos + confeti ----------
function rand(seed) { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; }
function rays(cx, cy, n, R, color, op) {
  let p = '';
  for (let i = 0; i < n; i++) {
    const a0 = (i / n) * Math.PI * 2, a1 = a0 + Math.PI / n;
    p += `M${cx} ${cy} L${cx + R * Math.cos(a0)} ${cy + R * Math.sin(a0)} L${cx + R * Math.cos(a1)} ${cy + R * Math.sin(a1)} Z `;
  }
  return `<path d="${p}" fill="${color}" opacity="${op}"/>`;
}
function confetti(w, h, n, seed, avoid = []) {
  const r = rand(seed), cols = ['#ffd23f', '#ff5fa2', '#6ee7ff', '#5ccf5a', '#fff', '#ff9f1c'];
  let o = '';
  for (let i = 0; i < n; i++) {
    const x = r() * w, y = r() * h, c = cols[Math.floor(r() * cols.length)], k = r();
    if (avoid.some(([ax, ay, ar]) => (x - ax) ** 2 + (y - ay) ** 2 < ar * ar)) continue;
    if (k < 0.35) o += `<circle cx="${x}" cy="${y}" r="${5 + r() * 7}" fill="${c}"/>`;
    else if (k < 0.7) o += `<rect x="${x}" y="${y}" width="${10 + r() * 10}" height="${6 + r() * 5}" rx="3" fill="${c}" transform="rotate(${r() * 180} ${x} ${y})"/>`;
    else { const s = 10 + r() * 12; o += `<path d="M${x} ${y - s} L${x + s * 0.28} ${y - s * 0.28} L${x + s} ${y} L${x + s * 0.28} ${y + s * 0.28} L${x} ${y + s} L${x - s * 0.28} ${y + s * 0.28} L${x - s} ${y} L${x - s * 0.28} ${y - s * 0.28} Z" fill="${c}"/>`; }
  }
  return o;
}
const DEFS = `<defs>
  <filter id="sombra" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="10" stdDeviation="8" flood-color="#1a0b3a" flood-opacity=".35"/></filter>
  <linearGradient id="cielo" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6a2be0"/><stop offset=".55" stop-color="#4a3df0"/><stop offset="1" stop-color="#1f8cf5"/></linearGradient>
  <radialGradient id="sol" cx=".5" cy=".5" r=".6"><stop offset="0" stop-color="#ffe066"/><stop offset=".6" stop-color="#ffb02e"/><stop offset="1" stop-color="#ff7a2f"/></radialGradient>
</defs>`;

// ---------- logo ----------
function logo(x, y, s = 1) {
  const st = `stroke="${INK}" paint-order="stroke" stroke-linejoin="round"`;
  return `<g transform="translate(${x} ${y}) scale(${s})" font-family="${FONT}" text-anchor="middle">
    <text y="14" font-size="250" fill="${INK}" opacity=".35">JC</text>
    <text y="0" font-size="250" fill="#ffd23f" ${st} stroke-width="26">JC</text>
    <g transform="translate(0 118)">
      <text y="8" font-size="100" fill="${INK}" opacity=".35"><tspan font-size="122">M</tspan>UNDO <tspan font-size="122">R</tspan>ANDOM</text>
      <text font-size="100" fill="#fff" ${st} stroke-width="18"><tspan font-size="122" fill="#ffd23f">M</tspan>UNDO <tspan font-size="122" fill="#ffd23f">R</tspan>ANDOM</text>
    </g>
    <g transform="translate(0 190)">
      <rect x="-300" y="-40" width="600" height="66" rx="33" fill="#ff5fa2" stroke="${INK}" stroke-width="7"/>
      <text y="6" font-size="40" fill="#fff">¡Historias que no te esperas!</text>
    </g>
  </g>`;
}

// ---------- piezas ----------
function page(w, h, svg) {
  return `<!doctype html><html><head><meta charset="utf-8"><style>${FONTFACE}html,body{margin:0;padding:0;background:transparent}svg{display:block}</style></head>
<body><svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${DEFS}${svg}</svg></body></html>`;
}

function avatar() {
  return page(800, 800, `
    <rect width="800" height="800" fill="url(#sol)"/>
    ${rays(400, 400, 18, 700, '#fff', 0.16)}
    ${confetti(800, 800, 40, 7, [[400, 430, 330]])}
    <circle cx="400" cy="420" r="300" fill="#fff" opacity=".18"/>
    <g transform="translate(50 88) scale(1.75)">${jc()}</g>`);
}

function banner() {
  const W = 2560, H = 1440;
  return page(W, H, `
    <rect width="${W}" height="${H}" fill="url(#cielo)"/>
    ${rays(1280, 720, 28, 1800, '#fff', 0.07)}
    <ellipse cx="1280" cy="720" rx="900" ry="330" fill="#fff" opacity=".07"/>
    ${confetti(W, H, 260, 21, [[900, 730, 240], [1520, 700, 420]])}
    <!-- fuera de la franja (solo TV) -->
    ${sticker('castillo', 420, 250, 0.9, -8)}
    ${sticker('cofre', 1020, 230, 0.8, 7)}
    ${sticker('pulpo', 1600, 1220, 0.85, -6)}
    ${sticker('robot', 2160, 250, 0.9, 8)}
    ${sticker('ovni', 640, 1210, 0.8, 6)}
    ${sticker('barco', 2240, 1200, 0.85, -7)}
    ${sticker('mago', 1560, 220, 0.75, -6)}
    <!-- franja visible en todos los dispositivos: y 508-931 -->
    ${sticker('cohete', 300, 640, 0.82, -10)}
    ${sticker('dino', 520, 820, 0.7, 8)}
    ${sticker('fantasma', 2050, 640, 0.78, 9)}
    ${sticker('nube', 2290, 820, 0.72, -8)}
    ${sticker('mago', 2420, 610, 0.55, 12)}
    ${sticker('barco', 150, 840, 0.55, 10)}
    <g transform="translate(705 512) scale(0.97)" filter="url(#sombra)">${jc({ wave: true })}</g>
    ${logo(1500, 728, 0.86)}`);
}

function logoSolo() {
  return page(1000, 1000, `<circle cx="500" cy="500" r="480" fill="url(#cielo)"/>${rays(500, 500, 20, 480, '#fff', 0.08)}${logo(500, 520, 0.95)}`);
}

fs.writeFileSync(path.join(DIR, 'avatar.html'), avatar());
fs.writeFileSync(path.join(DIR, 'banner.html'), banner());
fs.writeFileSync(path.join(DIR, 'logo.html'), logoSolo());
console.log('ok: avatar.html banner.html logo.html');
