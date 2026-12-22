// La oficina del estudio: un cubículo animado por agente (SVG con SMIL) y la oficina del Director (Claude Code).
import type { StageView } from '../types'

export type Desk = { id: string; role: string; color: string; prop: string; task: string }

export const DESKS: Desk[] = [
  { id: 'guion', role: 'Guionista', color: '#a371f7', prop: 'script', task: 'escribe la historia' },
  { id: 'voz', role: 'Locutor', color: '#58a6ff', prop: 'mic', task: 'graba la narración' },
  { id: 'musica', role: 'Compositor', color: '#f778ba', prop: 'piano', task: 'compone la música' },
  { id: 'sfx', role: 'Sonidista', color: '#39c5cf', prop: 'board', task: 'crea los efectos' },
  { id: 'personajes', role: 'Diseñador', color: '#e3b341', prop: 'tablet', task: 'diseña personajes y mundo' },
  { id: 'storyboard', role: 'Dir. de fotografía', color: '#ff7b72', prop: 'camera', task: 'encuadra los planos' },
  { id: 'render', role: 'Renderizador', color: '#d97757', prop: 'servers', task: 'renderiza en Blender' },
  { id: 'montaje', role: 'Editor', color: '#7ee787', prop: 'film', task: 'monta el video final' },
]
export const DIRECTOR = { id: 'director', role: 'Director · Claude Code', color: '#d97757' }

const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
const F = 'font-family="Segoe UI, sans-serif"'
const M = 'font-family="Consolas, monospace"'

type Mood = 'work' | 'done' | 'wait' | 'error'

/** personaje pixel estilo Claude Code (cuerpo 11x6, brazos, patas) */
function sprite(x: number, y: number, color: string, mood: Mood, s = 4, seed = 0): string {
  const r = (px: number, py: number, w: number, h: number, fill = color) =>
    `<rect x="${x + px * s}" y="${y + py * s}" width="${w * s}" height="${h * s}" fill="${fill}"/>`
  const blink = `<animate attributeName="height" values="${2 * s};${2 * s};${0.3 * s};${2 * s}" keyTimes="0;0.9;0.95;1" dur="${3 + (seed % 5) * 0.4}s" repeatCount="indefinite"/>`
  const eyes = mood === 'error'
    ? r(3, 3, 2, 1, '#0d1117') + r(8, 3, 2, 1, '#0d1117')
    : mood === 'wait'
      ? r(3, 3.6, 2, 0.6, '#0d1117') + r(8, 3.6, 2, 0.6, '#0d1117')
      : mood === 'done'
        ? `<path d="M${x + 3 * s} ${y + 4 * s} q${s} ${-1.4 * s} ${2 * s} 0 M${x + 8 * s} ${y + 4 * s} q${s} ${-1.4 * s} ${2 * s} 0" stroke="#0d1117" stroke-width="${0.6 * s}" fill="none"/>`
        : `<rect x="${x + 3 * s}" y="${y + 2.5 * s}" width="${1.4 * s}" height="${2 * s}" fill="#0d1117">${blink}</rect><rect x="${x + 8.6 * s}" y="${y + 2.5 * s}" width="${1.4 * s}" height="${2 * s}" fill="#0d1117">${blink}</rect>`
  const armDur = 0.24 + (seed % 3) * 0.05
  const arms = mood === 'work'
    ? `<rect x="${x - 1 * s}" y="${y + 3 * s}" width="${2 * s}" height="${2 * s}" fill="${color}"><animate attributeName="y" values="${y + 3 * s};${y + 3.8 * s};${y + 3 * s}" dur="${armDur}s" repeatCount="indefinite"/></rect>
       <rect x="${x + 12 * s}" y="${y + 3 * s}" width="${2 * s}" height="${2 * s}" fill="${color}"><animate attributeName="y" values="${y + 3.8 * s};${y + 3 * s};${y + 3.8 * s}" dur="${armDur}s" repeatCount="indefinite"/></rect>`
    : mood === 'done'
      ? `<rect x="${x - 1 * s}" y="${y}" width="${2 * s}" height="${2 * s}" fill="${color}"><animate attributeName="y" values="${y};${y - s};${y}" dur="1.4s" repeatCount="indefinite"/></rect>${r(12, 3, 2, 2)}`
      : r(-1, 3, 2, 2) + r(12, 3, 2, 2)
  const bob = mood === 'work'
    ? `<animateTransform attributeName="transform" type="translate" values="0 0;0 -1.5;0 0" dur="0.6s" repeatCount="indefinite"/>`
    : mood === 'wait' ? `<animateTransform attributeName="transform" type="translate" values="0 0;0 1;0 0" dur="3s" repeatCount="indefinite"/>` : ''
  return `<g${mood === 'wait' ? ' opacity="0.6"' : ''}>${bob}${r(1, 1, 11, 6)}${eyes}${arms}${r(2, 7, 1, 2)}${r(4, 7, 1, 2)}${r(8, 7, 1, 2)}${r(10, 7, 1, 2)}</g>`
}

function codeLines(x: number, y: number, w: number, color: string, on: boolean, n = 5, seed = 0): string {
  return Array.from({ length: n }, (_, k) => {
    const base = 10 + ((k * 37 + seed * 13) % (w - 18))
    const anim = on ? `<animate attributeName="width" values="${base * 0.4};${base};${base * 0.4}" dur="${1 + ((k + seed) % 4) * 0.35}s" repeatCount="indefinite"/>` : ''
    const fill = k === 0 ? '#8b949e' : k % 3 === 1 ? color : k % 3 === 2 ? '#e6edf3' : '#3fb950'
    return `<rect x="${x + (k % 2) * 6}" y="${y + k * 6}" width="${base}" height="3" rx="1" fill="${fill}" opacity="${on ? 0.95 : 0.35}">${anim}</rect>`
  }).join('')
}

function propSvg(d: Desk, on: boolean): string {
  switch (d.prop) {
    case 'servers':
      return [0, 1].map(i => {
        const rx = 232 + i * 30, ry = 46
        const leds = [0, 1, 2, 3, 4, 5].map(k => `<rect x="${rx + 5 + (k % 2) * 10}" y="${ry + 8 + Math.floor(k / 2) * 14}" width="5" height="3" fill="${on ? (k % 2 ? '#3fb950' : '#d97757') : '#30363d'}">${on ? `<animate attributeName="opacity" values="1;0.15;1" dur="${0.3 + ((k + i) % 4) * 0.2}s" repeatCount="indefinite"/>` : ''}</rect>`).join('')
        return `<rect x="${rx}" y="${ry}" width="24" height="58" rx="3" fill="#161b22" stroke="#30363d"/>${leds}`
      }).join('') + (on ? `<path d="M244 42 q4 -8 0 -14 M274 42 q4 -8 0 -14" stroke="#6e7681" stroke-width="1.5" fill="none" opacity="0.6"><animate attributeName="opacity" values="0.1;0.7;0.1" dur="2s" repeatCount="indefinite"/></path>` : '')
    case 'mic':
      return `<circle cx="248" cy="62" r="9" fill="#8b949e"/><rect x="245" y="70" width="6" height="22" fill="#6e7681"/><rect x="236" y="92" width="24" height="5" rx="2" fill="#6e7681"/>${on ? [0, 1, 2].map(k => `<path d="M${262 + k * 7} 54 q6 8 0 16" stroke="#58a6ff" stroke-width="2" fill="none"><animate attributeName="opacity" values="0;1;0" dur="1.2s" begin="${k * 0.3}s" repeatCount="indefinite"/></path>`).join('') : ''}`
    case 'piano':
      return `<rect x="70" y="112" width="120" height="16" rx="2" fill="#f0f6fc"/>${Array.from({ length: 11 }, (_, k) => `<rect x="${74 + k * 11}" y="112" width="5" height="9" fill="#0d1117"/>`).join('')}${on ? [0, 1, 2].map(k => `<text x="${210 + k * 14}" y="70" font-size="14" fill="#f778ba">♪<animate attributeName="y" values="80;50;80" dur="${1.5 + k * 0.3}s" repeatCount="indefinite"/></text>`).join('') : ''}`
    case 'board':
      return `<rect x="70" y="112" width="120" height="16" rx="2" fill="#21262d"/>${Array.from({ length: 8 }, (_, k) => `<rect x="${78 + k * 14}" y="115" width="3" height="10" fill="#30363d"/><rect x="${75 + k * 14}" y="${117 + (k % 3) * 2}" width="9" height="4" fill="#39c5cf">${on ? `<animate attributeName="y" values="${115 + (k % 3) * 2};${121 - (k % 2) * 3};${115 + (k % 3) * 2}" dur="${0.8 + k * 0.1}s" repeatCount="indefinite"/>` : ''}</rect>`).join('')}`
    case 'tablet':
      return `<rect x="210" y="104" width="54" height="34" rx="4" fill="#21262d" stroke="#e3b341"/>${on ? `<path d="M218 128 q10 -16 20 -4 t20 -8" stroke="#e3b341" stroke-width="2" fill="none" stroke-dasharray="60" stroke-dashoffset="60"><animate attributeName="stroke-dashoffset" values="60;0;0" dur="2.4s" repeatCount="indefinite"/></path>` : ''}`
    case 'camera':
      return `<rect x="232" y="52" width="40" height="28" rx="4" fill="#30363d"/><circle cx="252" cy="66" r="9" fill="#0d1117" stroke="#ff7b72" stroke-width="2"/><rect x="248" y="80" width="8" height="24" fill="#6e7681"/>${on ? `<circle cx="266" cy="57" r="3" fill="#f85149"><animate attributeName="opacity" values="1;0.1;1" dur="1s" repeatCount="indefinite"/></circle>` : ''}`
    case 'film':
      return `<rect x="70" y="112" width="120" height="16" fill="#21262d"/>${Array.from({ length: 8 }, (_, k) => `<rect x="${73 + k * 15}" y="115" width="11" height="10" fill="${['#7ee787', '#58a6ff', '#f778ba', '#e3b341'][k % 4]}" opacity="0.85"/>`).join('')}${on ? `<rect x="73" y="112" width="2" height="16" fill="#fff"><animate attributeName="x" values="73;185;73" dur="2.5s" repeatCount="indefinite"/></rect>` : ''}`
    case 'script':
      return `<g transform="rotate(-8 230 118)"><rect x="210" y="102" width="36" height="44" fill="#f0f6fc"/>${[0, 1, 2, 3, 4].map(k => `<rect x="215" y="${108 + k * 7}" width="${24 - (k % 2) * 8}" height="2" fill="#6e7681"/>`).join('')}</g>${on ? `<rect x="252" y="100" width="4" height="30" fill="#a371f7" transform="rotate(30 254 115)"><animateTransform attributeName="transform" type="rotate" values="20 254 115;40 254 115;20 254 115" dur="0.5s" repeatCount="indefinite"/></rect>` : ''}`
    default:
      return ''
  }
}

const hms = (sec: number) => {
  sec = Math.max(0, Math.round(sec))
  const h = Math.floor(sec / 3600), m = Math.floor((sec % 3600) / 60), s = sec % 60
  return h > 0 ? `${h} h ${String(m).padStart(2, '0')} min` : m > 0 ? `${m} min ${String(s).padStart(2, '0')} s` : `${s} s`
}

/** cubículo de un agente: 300 x 190 */
export function deskSvg(d: Desk, st: StageView | undefined, isSelected: boolean, seed: number): string {
  const status = st?.status ?? 'pending'
  const mood: Mood = status === 'running' ? 'work' : status === 'done' ? 'done' : status === 'error' ? 'error' : 'wait'
  const on = status === 'running'
  const pct = st?.max ? Math.min(1, (st.value ?? 0) / st.max) : status === 'done' ? 1 : undefined
  const floor = `<rect x="0" y="0" width="300" height="190" rx="12" fill="#0d1117"/><rect x="2" y="2" width="296" height="186" rx="11" fill="none" stroke="${isSelected ? d.color : '#30363d'}" stroke-width="${isSelected ? 3 : 1.5}"/>
    <rect x="12" y="150" width="276" height="28" rx="6" fill="${d.color}" opacity="0.07"/>`
  const glow = on ? `<rect x="2" y="2" width="296" height="186" rx="11" fill="${d.color}" opacity="0.08"><animate attributeName="opacity" values="0.03;0.13;0.03" dur="2.2s" repeatCount="indefinite"/></rect>` : ''
  // monitor grande con código
  const monitor = `<rect x="70" y="20" width="120" height="74" rx="6" fill="#161b22" stroke="${on ? d.color : '#30363d'}" stroke-width="2"/>
    <rect x="76" y="26" width="108" height="10" rx="2" fill="#21262d"/><circle cx="81" cy="31" r="2" fill="#f85149"/><circle cx="88" cy="31" r="2" fill="#e3b341"/><circle cx="95" cy="31" r="2" fill="#3fb950"/>
    ${codeLines(80, 42, 100, d.color, on, 7, seed)}
    ${on ? `<rect x="80" y="84" width="6" height="3" fill="#e6edf3"><animate attributeName="opacity" values="1;0;1" dur="0.9s" repeatCount="indefinite"/></rect>` : ''}
    <rect x="124" y="94" width="12" height="10" fill="#30363d"/>`
  const desk = `<rect x="40" y="102" width="180" height="30" rx="5" fill="#2d333b" stroke="#444c56"/><rect x="100" y="110" width="60" height="8" rx="2" fill="#444c56"/>
    <rect x="44" y="108" width="12" height="16" rx="3" fill="${d.color}" opacity="0.8"/><path d="M56 112 q5 2 0 7" stroke="${d.color}" stroke-width="2" fill="none" opacity="0.8"/>`
  const chair = `<rect x="104" y="138" width="52" height="14" rx="6" fill="#21262d"/>`
  const person = sprite(104, 120, d.color, mood, 4, seed)
  const badge = status === 'done'
    ? `<circle cx="276" cy="24" r="12" fill="#238636"/><path d="M270 24 l4 4 l8 -9" stroke="#fff" stroke-width="2.6" fill="none"/>`
    : status === 'error'
      ? `<circle cx="276" cy="24" r="12" fill="#da3633"/><text x="276" y="29" font-size="15" text-anchor="middle" fill="#fff" ${M}>!</text>`
      : status === 'running'
        ? `<circle cx="276" cy="24" r="7" fill="${d.color}"><animate attributeName="r" values="5;10;5" dur="1.2s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0.4;1" dur="1.2s" repeatCount="indefinite"/></circle>`
        : `<text x="276" y="30" font-size="16" text-anchor="middle" fill="#6e7681">☕</text>`
  const stTxt = status === 'done'
    ? `listo${st?.tookSec ? ' · ' + hms(st.tookSec) : ''}`
    : status === 'running'
      ? (pct !== undefined ? `${Math.round(pct * 100)} % · ${d.task}` : d.task)
      : status === 'error' ? 'error' : 'en cola'
  const label = `<text x="16" y="168" font-size="14" font-weight="700" fill="#e6edf3" ${F}>${esc(d.role)}</text>
    <text x="16" y="183" font-size="10.5" fill="${status === 'pending' ? '#6e7681' : d.color}" ${M}>${esc(stTxt)}</text>`
  const bar = pct !== undefined
    ? `<rect x="190" y="160" width="96" height="6" rx="3" fill="#21262d"/><rect x="190" y="160" width="${Math.max(1, pct * 96)}" height="6" rx="3" fill="${d.color}"/>`
    : on ? `<rect x="190" y="160" width="96" height="6" rx="3" fill="#21262d"/><rect x="190" y="160" width="26" height="6" rx="3" fill="${d.color}"><animate attributeName="x" values="190;260;190" dur="1.6s" repeatCount="indefinite"/></rect>` : ''
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 190" width="300" height="190">${floor}${glow}${monitor}${propSvg(d, on)}${chair}${desk}${person}${badge}${label}${bar}</svg>`
}

/** oficina del Director (Claude Code): 620 x 200, con el pipeline en sus pantallas */
export function directorSvg(stages: StageView[], isBusy: boolean, isSelected: boolean, say: string): string {
  const anyErr = stages.some(s => s.status === 'error')
  const allDone = stages.length > 0 && stages.every(s => s.status === 'done')
  const mood: Mood = anyErr ? 'error' : allDone ? 'done' : isBusy ? 'work' : 'wait'
  const glass = `<rect x="0" y="0" width="620" height="200" rx="14" fill="#0d1117"/><rect x="2" y="2" width="616" height="196" rx="13" fill="none" stroke="${isSelected ? '#d97757' : '#d9775766'}" stroke-width="${isSelected ? 3 : 2}" stroke-dasharray="${isSelected ? '' : '6 4'}"/>
    <text x="18" y="26" font-size="13" font-weight="700" fill="#d97757" ${M}>DIRECTOR · Claude Code</text>
    <text x="18" y="44" font-size="11" fill="#8b949e" ${F}>${esc(say)}</text>`
  // dos pantallas: pipeline y registro
  const pipe = stages.map((s, i) => {
    const y = 66 + i * 14
    const c = s.status === 'done' ? '#3fb950' : s.status === 'running' ? '#d97757' : s.status === 'error' ? '#f85149' : '#30363d'
    const w = s.max ? Math.min(1, (s.value ?? 0) / s.max) * 90 : s.status === 'done' ? 90 : s.status === 'running' ? 45 : 0
    return `<text x="34" y="${y + 8}" font-size="9" fill="#8b949e" ${M}>${esc(s.name.slice(0, 14))}</text><rect x="118" y="${y + 1}" width="90" height="7" rx="3" fill="#21262d"/><rect x="118" y="${y + 1}" width="${Math.max(0.5, w)}" height="7" rx="3" fill="${c}">${s.status === 'running' && !s.max ? `<animate attributeName="width" values="20;80;20" dur="2s" repeatCount="indefinite"/>` : ''}</rect>`
  }).join('')
  const screen1 = `<rect x="24" y="56" width="196" height="${Math.max(80, stages.length * 14 + 16)}" rx="6" fill="#161b22" stroke="#d97757" stroke-width="1.5"/>${pipe}`
  const screen2 = `<rect x="400" y="56" width="200" height="124" rx="6" fill="#161b22" stroke="#d97757" stroke-width="1.5"/>${codeLines(410, 66, 180, '#d97757', isBusy, 16, 7)}`
  const desk = `<rect x="240" y="150" width="140" height="28" rx="6" fill="#2d333b" stroke="#444c56"/>`
  const plant = (x: number, y: number) => `<circle cx="${x}" cy="${y}" r="11" fill="#238636"/><circle cx="${x - 5}" cy="${y - 4}" r="6" fill="#2ea043"/><rect x="${x - 6}" y="${y + 8}" width="12" height="9" rx="2" fill="#6e4b2a"/>`
  const person = sprite(276, 112, '#d97757', mood, 5.2, 3)
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 620 200" width="620" height="200">${glass}${screen1}${screen2}${desk}${person}${plant(596, 26)}${plant(372, 30)}</svg>`
}
