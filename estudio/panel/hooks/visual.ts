// Gráficos del panel (SVG): portada, cinta de etapas, barras de vistas, semana de publicaciones y metas.
import type { StageView } from '../types'

const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
const F = 'font-family="Segoe UI, system-ui, sans-serif"'
const big = (n: number) => n >= 1e6 ? `${(n / 1e6).toFixed(2)} M` : n >= 1e4 ? `${(n / 1e3).toFixed(1)} mil` : n.toLocaleString('es-CO')

/** Portada del panel: degradado, estrellas que parpadean, nombre del canal y cifras. */
export function bannerSvg(o: { project: string; status: string; pct: number; subs?: number; vistas?: number; working: boolean; tone: string }): string {
  const W = 720, H = 150
  const stars = Array.from({ length: 22 }, (_, k) => {
    const x = (k * 97) % W, y = 10 + ((k * 53) % 70), r = 0.8 + (k % 3) * 0.5
    return `<circle cx="${x}" cy="${y}" r="${r}" fill="#fff" opacity="0.5"><animate attributeName="opacity" values="0.15;0.8;0.15" dur="${2 + (k % 5) * 0.6}s" repeatCount="indefinite"/></circle>`
  }).join('')
  const ring = (cx: number, cy: number, r: number, pct: number) => {
    const c = 2 * Math.PI * r
    return `<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="#ffffff22" stroke-width="9"/>` +
      `<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${o.tone}" stroke-width="9" stroke-linecap="round" stroke-dasharray="${(c * Math.min(100, pct)) / 100} ${c}" transform="rotate(-90 ${cx} ${cy})"/>` +
      `<text x="${cx}" y="${cy + 6}" text-anchor="middle" ${F} font-size="18" font-weight="700" fill="#fff">${Math.round(pct)}%</text>`
  }
  const spark = o.working ? `<g><circle cx="642" cy="75" r="44" fill="none" stroke="${o.tone}" stroke-width="2" opacity="0.4"><animate attributeName="r" values="44;54;44" dur="2s" repeatCount="indefinite"/><animate attributeName="opacity" values="0.4;0;0.4" dur="2s" repeatCount="indefinite"/></circle></g>` : ''
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="100%">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2b1055"/><stop offset="0.55" stop-color="#7a2a6b"/><stop offset="1" stop-color="#d97757"/></linearGradient>
<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.5" stop-color="#fff" stop-opacity="0.12"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>
<rect width="${W}" height="${H}" rx="16" fill="url(#g)"/>${stars}
<rect x="-200" y="0" width="160" height="${H}" fill="url(#sh)" transform="skewX(-20)"><animate attributeName="x" values="-200;${W + 100}" dur="6s" repeatCount="indefinite"/></rect>
<text x="26" y="40" ${F} font-size="13" font-weight="700" letter-spacing="3" fill="#ffd8c9">JCMR TALES · ESTUDIO</text>
<text x="26" y="74" ${F} font-size="24" font-weight="800" fill="#fff">${esc(o.project.length > 38 ? o.project.slice(0, 37) + '…' : o.project)}</text>
<text x="26" y="100" ${F} font-size="13" fill="#ffe9e0">${esc(o.status.length > 70 ? o.status.slice(0, 69) + '…' : o.status)}</text>
<g ${F}><rect x="26" y="114" width="150" height="26" rx="13" fill="#00000040"/><text x="40" y="132" font-size="13" fill="#fff">👥 ${o.subs !== undefined ? big(o.subs) : '—'} suscriptores</text>
<rect x="186" y="114" width="150" height="26" rx="13" fill="#00000040"/><text x="200" y="132" font-size="13" fill="#fff">👁 ${o.vistas !== undefined ? big(o.vistas) : '—'} vistas</text></g>
${spark}${ring(642, 75, 40, o.pct)}
</svg>`
}

const COLOR: Record<StageView['status'], string> = { pending: '#3a3f4b', running: '#d97757', done: '#3fb950', error: '#f85149' }
const ICON: Record<string, string> = { guion: '✍', voz: '🎙', musica: '🎵', sfx: '🔊', personajes: '🧍', storyboard: '🎥', render: '🖥', montaje: '🎬' }

/** Cinta de etapas: un círculo por etapa unido por una línea que se llena. */
export function stepperSvg(stages: StageView[]): string {
  const n = Math.max(1, stages.length), W = 720, H = 92, step = (W - 80) / Math.max(1, n - 1)
  const pts = stages.map((s, i) => ({ s, x: 40 + i * step }))
  const doneTo = pts.filter(p => p.s.status === 'done').pop()?.x ?? 40
  const nodes = pts.map(({ s, x }) => {
    const c = COLOR[s.status]
    const pulse = s.status === 'running' ? `<circle cx="${x}" cy="34" r="18" fill="none" stroke="${c}" stroke-width="2"><animate attributeName="r" values="18;26;18" dur="1.6s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0;1" dur="1.6s" repeatCount="indefinite"/></circle>` : ''
    const glyph = s.status === 'done' ? '✓' : ICON[s.id] ?? '•'
    return `${pulse}<circle cx="${x}" cy="34" r="17" fill="${c}"/><text x="${x}" y="40" text-anchor="middle" font-size="15" fill="#fff" ${F}>${glyph}</text>` +
      `<text x="${x}" y="76" text-anchor="middle" font-size="12" ${F} fill="${s.status === 'pending' ? '#8b949e' : '#e6edf3'}" font-weight="${s.status === 'running' ? 700 : 400}">${esc(s.name.length > 11 ? s.name.slice(0, 10) + '…' : s.name)}</text>`
  }).join('')
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="100%">
<line x1="40" y1="34" x2="${W - 40}" y2="34" stroke="#3a3f4b" stroke-width="4" stroke-linecap="round"/>
<line x1="40" y1="34" x2="${doneTo}" y2="34" stroke="#3fb950" stroke-width="4" stroke-linecap="round"/>${nodes}</svg>`
}

/** Barras verticales de vistas de los últimos videos publicados (uno solo color, el más visto con su cifra). */
export function barsSvg(vids: { titulo: string; vistas: number }[]): string {
  const W = 720, H = 190, base = 150, top = 24
  const v = vids.slice(0, 12).reverse()
  if (!v.length) return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} 40" width="100%"><text x="10" y="24" ${F} fill="#8b949e">Sin videos publicados</text></svg>`
  const max = Math.max(1, ...v.map(x => x.vistas))
  const bw = Math.min(42, (W - 40) / v.length - 8)
  const gap = (W - 40 - bw * v.length) / Math.max(1, v.length - 1)
  const best = v.reduce((a, b) => (b.vistas > a.vistas ? b : a))
  const bars = v.map((x, i) => {
    const h = Math.max(3, ((base - top) * x.vistas) / max), bx = 20 + i * (bw + gap)
    const isBest = x === best
    return `<rect x="${bx}" y="${base - h}" width="${bw}" height="${h}" rx="4" fill="${isBest ? '#e3b341' : '#58a6ff'}" opacity="${isBest ? 1 : 0.8}"><title>${esc(x.titulo)}: ${big(x.vistas)} vistas</title></rect>` +
      `<text x="${bx + bw / 2}" y="${base - h - 6}" text-anchor="middle" font-size="11" ${F} fill="${isBest ? '#e3b341' : '#c9d1d9'}">${big(x.vistas)}</text>`
  }).join('')
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="100%">
<line x1="14" y1="${base}" x2="${W - 14}" y2="${base}" stroke="#30363d"/>${bars}
<text x="20" y="${H - 14}" font-size="12" ${F} fill="#8b949e">← más antiguo</text><text x="${W - 20}" y="${H - 14}" text-anchor="end" font-size="12" ${F} fill="#8b949e">más reciente →</text></svg>`
}

/** Los próximos 7 días con un punto por video programado (hora de Bogotá). */
export function weekSvg(items: { at: number; tiktok?: boolean }[], now = Date.now()): string {
  const W = 720, H = 96, cw = (W - 20) / 7
  const DIAS = ['DOM', 'LUN', 'MAR', 'MIÉ', 'JUE', 'VIE', 'SÁB']
  const bog = new Date(now - 5 * 3600e3)
  const day0 = Date.UTC(bog.getUTCFullYear(), bog.getUTCMonth(), bog.getUTCDate())
  const cells = Array.from({ length: 7 }, (_, d) => {
    const t = day0 + d * 864e5, dt = new Date(t), x = 10 + d * cw
    const mine = items.filter(i => { const l = i.at - 5 * 3600e3; return l >= t && l < t + 864e5 })
    const dots = mine.map((m, k) => `<circle cx="${x + cw / 2 - (mine.length - 1) * 9 + k * 18}" cy="66" r="7" fill="${m.tiktok ? '#25f4ee' : '#ff4f7b'}"/>`).join('')
    return `<rect x="${x + 3}" y="6" width="${cw - 6}" height="${H - 12}" rx="10" fill="${d === 0 ? '#d9775726' : '#ffffff0a'}" stroke="${d === 0 ? '#d97757' : '#30363d'}"/>` +
      `<text x="${x + cw / 2}" y="28" text-anchor="middle" font-size="11" ${F} fill="#8b949e" letter-spacing="1">${d === 0 ? 'HOY' : DIAS[dt.getUTCDay()]}</text>` +
      `<text x="${x + cw / 2}" y="48" text-anchor="middle" font-size="16" font-weight="700" ${F} fill="#e6edf3">${dt.getUTCDate()}</text>${dots || `<text x="${x + cw / 2}" y="71" text-anchor="middle" font-size="12" ${F} fill="#4b5263">libre</text>`}`
  }).join('')
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="100%">${cells}</svg>`
}
