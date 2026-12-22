// Estudio Isla Guacamaya — consola de producción junto al chat.
// Cada segundo lee isla/progreso.json y isla/control.json, cuenta los fotogramas reales, mide la velocidad exacta y
// calcula el tiempo restante y la hora de entrega. La oficina muestra a cada agente animado; al pulsar uno se abre su
// ficha: en qué trabaja ahora o qué hizo, cuánto tardó y qué archivos produjo.
import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

import type { LogLine, Snapshot, StageView } from '../types'
import { DESKS, DIRECTOR, deskSvg, directorSvg } from './office'

const STUDIO =
  './'
const PROGRESS = `${STUDIO}/isla/progreso.json`
const CONTROL = `${STUDIO}/isla/control.json`
const PANE = 'estudio-isla'
const TITLE = 'Claude Code · Estudio'
const ACCENT = '#d97757'

const EMPTY: Snapshot = {
  project: '', slug: '', stages: [], cmd: '', log: [], elapsedSec: 0, overallPct: 0, leftSec: 0, finishAt: '', updated: '',
  isFound: false, paused: false, night: false, busyAction: '',
}
const snap = atom({ plugin: 'estudio-isla', key: 'snap' } as const, EMPTY, { shape: 'snap-5' })
const sel = atom({ plugin: 'estudio-isla', key: 'sel' } as const, '', { shape: 'sel-1' })

type RawStage = {
  id: string; name: string; agent: string; status?: StageView['status']; detail?: string
  est?: number; startedAt?: string; finishedAt?: string; work?: string[]; files?: string[]
  count?: { dir: string; ext?: string; total: number }
}
type Raw = { project?: string; slug?: string; startedAt?: string; cmd?: string; log?: LogLine[]; stages?: RawStage[] }

const history: Record<string, { t: number; n: number }[]> = {}
const autoLog: LogLine[] = []
const lastMilestone: Record<string, number> = {}
let busyAction = ''

const STATUS_TXT: Record<StageView['status'], string> = { pending: 'En cola', running: 'Trabajando', done: 'Terminado', error: 'Error' }
const TONE: Record<StageView['status'], string> = { pending: '#8b949e', running: ACCENT, done: '#3fb950', error: '#f85149' }
const GLYPH: Record<StageView['status'], string> = { pending: '○', running: '●', done: '✓', error: '✗' }

const nf = (n: number) => n.toLocaleString('es-CO')
function dur(sec: number): string {
  sec = Math.max(0, Math.round(sec))
  const h = Math.floor(sec / 3600), m = Math.floor((sec % 3600) / 60), s = sec % 60
  if (h > 0) return `${h} h ${String(m).padStart(2, '0')} min ${String(s).padStart(2, '0')} s`
  if (m > 0) return `${m} min ${String(s).padStart(2, '0')} s`
  return `${s} s`
}
const clockOf = (ms: number) => new Date(ms).toLocaleTimeString('es-CO', { hour12: false })

// ---------------------------------------------------------------- mascota del encabezado (Claude Code)
function clawd(mood: 'work' | 'done' | 'idle' | 'error'): string {
  const c = ACCENT
  const px = (x: number, y: number, w = 1, h = 1, fill = c) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${fill}"/>`
  const blink = `<animate attributeName="height" values="2;2;0.25;2" keyTimes="0;0.9;0.95;1" dur="3.6s" repeatCount="indefinite"/>`
  const eyes = mood === 'error' ? px(4, 4, 2, 1, '#1f1f1f') + px(9, 4, 2, 1, '#1f1f1f')
    : `<rect x="4" y="3.5" width="1.4" height="2" fill="#1f1f1f">${blink}</rect><rect x="9.6" y="3.5" width="1.4" height="2" fill="#1f1f1f">${blink}</rect>`
  const legs = mood === 'work'
    ? [3, 5, 9, 11].map((x, i) => `<rect x="${x}" y="8" width="1" height="2" fill="${c}"><animate attributeName="height" values="${i % 2 ? '2;1;2' : '1;2;1'}" dur="0.4s" repeatCount="indefinite"/></rect>`).join('')
    : [3, 5, 9, 11].map(x => px(x, 8, 1, 2)).join('')
  const hop = mood === 'done' ? `<animateTransform attributeName="transform" type="translate" values="0 0; 0 -2; 0 0" dur="0.5s" repeatCount="indefinite"/>`
    : mood === 'work' ? `<animateTransform attributeName="transform" type="translate" values="0 0; 0 -0.4; 0 0" dur="0.4s" repeatCount="indefinite"/>` : ''
  const term = mood === 'work' ? `<g><rect x="16" y="3" width="6" height="5" fill="#0d1117" stroke="#30363d" stroke-width="0.3"/><rect x="16.8" y="4" width="2.4" height="0.5" fill="#3fb950"/><rect x="16.8" y="5.2" width="3.6" height="0.5" fill="#8b949e"/><rect x="16.8" y="6.4" width="1" height="0.5" fill="#e6edf3"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect></g>` : ''
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1 -4 24 15" width="96" height="60" shape-rendering="crispEdges"><g>${hop}${px(2, 2, 11, 6)}${px(0, 4, 2, 2)}${px(13, 4, 2, 2)}${eyes}${legs}</g>${term}</svg>`
}

// ---------------------------------------------------------------- lectura en vivo
// eslint-disable-next-line @typescript-eslint/no-explicit-any
async function poll($: any): Promise<void> {
  let raw: Raw
  try {
    raw = JSON.parse((await $.fs.read(PROGRESS)).replace(/^\uFEFF/, ''))
  } catch {
    await update($, snap, () => ({ ...EMPTY, updated: clockOf(Date.now()) }))
    return
  }
  let ctl = { paused: false, night: false }
  try {
    ctl = { ...ctl, ...JSON.parse((await $.fs.read(CONTROL)).replace(/^\uFEFF/, '')) }
  } catch {
    /* sin archivo de control todavía */
  }
  try {
    const c = JSON.parse((await $.fs.read(CALFILE)).replace(/^\uFEFF/, ''))
    CAL = { youtube: c.youtube ?? [], tiktok: c.tiktok ?? [] }
  } catch {
    /* sin calendario todavía */
  }
  const now = Date.now()
  const clock = clockOf(now)
  const stages: StageView[] = []
  let estTotal = 0, estDone = 0, leftTotal = 0
  for (const s of raw.stages ?? []) {
    const est = s.est ?? 5
    const v: StageView = {
      id: s.id, name: s.name, agent: s.agent, status: s.status ?? 'pending', detail: s.detail ?? '', est,
      work: s.work ?? [], files: s.files ?? [], startedAt: s.startedAt, finishedAt: s.finishedAt,
    }
    const started = s.startedAt ? Date.parse(s.startedAt) : undefined
    const finished = s.finishedAt ? Date.parse(s.finishedAt) : undefined
    if (s.count) {
      const dir = /^[A-Za-z]:|^\//.test(s.count.dir) ? s.count.dir : `${STUDIO}/${s.count.dir}`
      let n = 0, top = 0
      try {
        const ext = (s.count.ext ?? '.jpg').toLowerCase()
        for (const f of await $.fs.list(dir) as { name: string; kind: string }[]) {
          if (f.kind !== 'file' || !f.name.toLowerCase().endsWith(ext)) continue
          n++
          const k = parseInt(f.name, 10)
          if (k > top) top = k
        }
      } catch {
        n = 0
      }
      v.value = n
      v.max = s.count.total
      v.current = n < s.count.total ? Math.min(s.count.total, top + 1) : undefined
      const h = (history[s.id] ??= [])
      if (!h.length || h[h.length - 1]!.n !== n) h.push({ t: now, n })
      while (h.length > 2 && now - h[0]!.t > 4 * 60 * 1000) h.shift()
      if (h.length >= 2) {
        const a = h[0]!, b = h[h.length - 1]!
        const perMin = ((b.n - a.n) / Math.max(1, b.t - a.t)) * 60000
        if (perMin > 0) v.rate = Math.round(perMin * 10) / 10
      }
      if (v.status !== 'error' && n >= s.count.total) v.status = 'done'
      else if (v.status === 'pending' && n > 0 && !ctl.paused) v.status = 'running'
      const pct = Math.floor((n / Math.max(1, s.count.total)) * 10)
      if (n > 0 && pct !== lastMilestone[s.id]) {
        if (lastMilestone[s.id] !== undefined) autoLog.push({ t: clock, stage: s.id, msg: `${nf(n)} de ${nf(s.count.total)} listos (${pct * 10} %)` })
        lastMilestone[s.id] = pct
      }
    }
    if (v.status === 'done') {
      if (started && finished) v.tookSec = (finished - started) / 1000
      v.leftSec = 0
      estDone += est
    } else if (v.status === 'running' || (v.max && (v.value ?? 0) > 0)) {
      if (started) v.tookSec = (now - started) / 1000
      let frac: number
      if (v.max && v.value !== undefined) {
        frac = v.value / v.max
        v.leftSec = v.rate ? ((v.max - v.value) / v.rate) * 60 : est * 60 * (1 - frac)
      } else {
        frac = Math.min(0.95, (v.tookSec ?? 0) / (est * 60))
        v.leftSec = Math.max(30, est * 60 - (v.tookSec ?? 0))
      }
      estDone += est * frac
      leftTotal += v.leftSec
    } else {
      v.leftSec = est * 60
      leftTotal += est * 60
    }
    estTotal += est
    stages.push(v)
  }
  while (autoLog.length > 80) autoLog.shift()
  const log = [...(raw.log ?? []), ...autoLog].sort((a, b) => a.t.localeCompare(b.t)).slice(-40)
  const startedAt = raw.startedAt ? Date.parse(raw.startedAt) : now
  await update($, snap, () => ({
    project: raw.project ?? '', slug: raw.slug ?? '', stages, cmd: raw.cmd ?? '', log,
    elapsedSec: (now - startedAt) / 1000,
    overallPct: estTotal > 0 ? Math.min(100, (estDone / estTotal) * 100) : 0,
    leftSec: leftTotal,
    finishAt: clockOf(now + leftTotal * 1000),
    updated: clock, isFound: true, paused: !!ctl.paused, night: !!ctl.night, busyAction,
  }))
}

// ---- botones de mejora: cada uno le pide a Claude un trabajo concreto ----
type Ask = 'sfx' | 'voces' | 'musica' | 'video' | 'youtube' | 'tiktok' | 'siguiente'
const ASKS: { id: Ask; label: string; hint: string }[] = [
  { id: 'sfx', label: '🔊  Mejorar efectos de sonido', hint: 'Revisa cada efecto contra la imagen y la voz: tiempos, volumen, efectos que faltan o sobran.' },
  { id: 'voces', label: '🎙  Mejorar voces', hint: 'Escucha la narración por tramos: pronunciación, ritmo, pausas y emoción; regenera lo que suene mal.' },
  { id: 'musica', label: '🎵  Cambiar música de fondo', hint: 'Compone una pista nueva y original que siga la historia y la pone debajo de la voz, sin volver a renderizar la imagen.' },
  { id: 'video', label: '🎬  Mejorar video', hint: 'Revisa el video plano por plano: encuadres, subtítulos, continuidad y errores visuales; corrige y vuelve a montar.' },
  { id: 'youtube', label: '▶  Programar en YouTube', hint: 'Prepara título, descripción y #, te los muestra y, al aprobar, programa el video a la mejor hora de hoy o de mañana.' },
  { id: 'tiktok', label: '♪  Preparar para TikTok', hint: 'Copia el video a Descargas, escribe el texto con # y te dice la mejor hora de hoy o de mañana para programarlo en TikTok Studio.' },
  { id: 'siguiente', label: '🚀  Siguiente proyecto', hint: 'Elige el mejor guion pendiente y arranca un video nuevo de principio a fin.' },
]
const MEJORA = ASKS.filter(a => a.id !== 'youtube' && a.id !== 'tiktok')
const PUBLICA = ASKS.filter(a => a.id === 'youtube' || a.id === 'tiktok')
let asked: { id: Ask; at: number } | undefined

function askText(id: Ask, slug: string, project: string): string {
  const p = slug ? `isla/projects/${slug}` : 'el proyecto actual'
  const base = `[Panel del estudio] Pulsé «${ASKS.find(a => a.id === id)!.label.replace(/^\S+\s+/, '')}» para el video «${project || slug}» (${p}). `
  const fin = ' Actualiza isla/progreso.json en cada paso para que lo vea en el panel, no toques lo que ya está bien, y al final dime en pocas líneas qué errores encontraste, qué corregiste y qué no pudiste verificar.'
  switch (id) {
    case 'sfx': return base + 'Revisa todos los efectos de sonido: que cada uno caiga exacto con la acción en pantalla y no tape la voz, que el volumen sea parejo, que no se repita el mismo sonido de forma cansona y que no falte ninguno en momentos clave (golpes, apariciones, transiciones, final). Corrige sfx.json, vuelve a montar el MP4 y revísalo.' + fin
    case 'voces': return base + 'Revisa la narración completa: palabras mal pronunciadas, ritmo, pausas demasiado largas o cortas, frases sin emoción y cortes raros. Regenera con ElevenLabs solo los tramos que lo necesiten (dime cuántos caracteres gasté), reajusta subtítulos y tiempos, vuelve a montar el MP4 y revísalo.' + fin
    case 'musica': return base + 'Cambia la música de fondo: compón con ElevenLabs Music una pista nueva y original (sin copiar canciones con derechos) que siga cada parte de la historia, con un estilo distinto a la actual pero que encaje con el tono. Guarda la anterior por si quiero volver a ella, mezcla la nueva debajo de la voz sin taparla, vuelve a montar el MP4 sin volver a renderizar la imagen y dime qué estilo elegiste.' + fin
    case 'video': return base + 'Revisa el video plano por plano: personajes cortados o fuera de cuadro, cámara dentro de objetos, subtítulos sobre caras o fuera de la zona segura de Shorts/TikTok, saltos de continuidad, planos demasiado largos o vacíos y cualquier error visual. Corrige la escena, vuelve a renderizar solo los fotogramas afectados (en public/isla/<slug>/frames_fix y luego cópialos encima; antes apunta el contador del panel con `node isla/tools/progreso.mjs count render public/isla/<slug>/frames_fix <total>` y pon la etapa render en running y montaje en pending, para que el panel muestre el avance y el tiempo restante reales), monta el MP4 y verifica el resultado.' + fin
    case 'youtube': return base + 'Sube y programa en YouTube el video final (out/<slug>.mp4) con isla/tools/youtube.mjs, sin esperar mi aprobación: escribe o revisa <proyecto>/publicar.json con un título llamativo (máx. 100 caracteres), una descripción corta y 3 o 4 # en español neutro para atraer más audiencia, y usa publishAt: "auto" para que la herramienta elija la mejor hora LIBRE (`node isla/tools/youtube.mjs hora youtube <slug>`): no puede cruzarse con otro video de isla/calendario.json (al menos 4 h de distancia y máximo 2 por día); puede ser hoy, mañana o el siguiente día bueno. Pon "aprobado": true, sube, verifica con `estado` y dime el título, el enlace y la hora exacta de publicación.' + fin
    case 'tiktok': return base + 'Prepara el video final para TikTok: cópialo a Descargas\\JCMR Tales con isla/tools/descargar.ps1 (sin abrir la carpeta si ya lo hice), escribe el texto (máx. 150 caracteres) con 3 a 5 # en español neutro, calcula con `node isla/tools/youtube.mjs hora tiktok <slug>` la mejor hora LIBRE (no se cruza con los videos anteriores de isla/calendario.json: al menos 4 h de distancia y máximo 2 por día; puede ser el mismo día a otra hora con buena visibilidad o un día siguiente) y anótala con `node isla/tools/youtube.mjs reservar tiktok <slug> auto "<título>"` para que el próximo video no la pise. Dámelo todo en un recuadro con los pasos para programarlo en tiktok.com/tiktokstudio/upload desde mi navegador normal (subir el archivo, pegar el texto, activar «Contenido generado por IA», Programar a esa hora). No uses Higgsfield: su formulario no aparece en esta app.' + fin
    case 'siguiente': return '[Panel del estudio] Pulsé «Siguiente proyecto». Sigue al pie de la letra isla/guias/manual-del-estudio.md e isla/guias/investigacion-viralidad.md. Elige el guion pendiente más fuerte de isla/guiones/temporada-1.md y mejóralo con la lista de control del manual (gancho de 12 palabras o menos en 3 s, re-gancho cada 10–15 s, giro antes del segundo 45, pista sembrada que se paga, 3 momentos de humor, 160–190 palabras, 65 a 90 s; si no cabe, Parte 1 y Parte 2; pregunta al público en el texto; primer fotograma con cara o acción, nunca plano general quieto; título-gancho en pantalla desde el fotograma 0 y tarjetas arriba cada 5–15 s con story.banners). Haz la ficha de cada personaje (silueta, color firma, 1–2 detalles, forma de caminar, voz) y produce el video completo: personajes estilo Roblox con vida(), gestos() en cada diálogo y postura() en cada emoción; escenarios elaborados con objetos vivos; cámara siempre en movimiento; narrador y voces distintas para cada personaje con ElevenLabs; música por emoción de cada escena: primero reutiliza la biblioteca con isla/sonido/reusar_musica.mjs (0 créditos) y compone con plan_musica.mjs solo las emociones que falten, "duck": true; efectos en capas (ambiente, foley, golpes, transiciones); subtítulos y formato vertical para Shorts y TikTok. Todo en español neutro, entendible en cualquier país. Muéstrame el guion y el storyboard cuando estén listos y sigue sin esperar mi aprobación (la producción está aprobada de antemano).' + fin
  }
}

// ---- mejor hora LIBRE de publicación (hora de Bogotá, UTC-5) — misma regla que isla/tools/youtube.mjs ----
// Lee isla/calendario.json: no cruza con otro video de la misma plataforma (≥ 4 h de distancia, máx. 2 por día).
const SLOTS = {
  youtube: { weekday: [18, 20, 12], weekend: [11, 17, 14], leadH: 2 },
  tiktok: { weekday: [19, 21, 13], weekend: [12, 19, 16], leadH: 0.5 },
} as const
const GAP_H = 4, MAX_DIA = 2
type CalEnt = { slug: string; at: string; titulo?: string; url?: string }
let CAL: { youtube: CalEnt[]; tiktok: CalEnt[] } = { youtube: [], tiktok: [] }
const CALFILE = `${STUDIO}/isla/calendario.json`
const DIAS = ['domingo', 'lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado']
const MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
const bogDay = (ms: number) => new Date(ms - 5 * 3600e3).toISOString().slice(0, 10)
function whenText(at: number, now = Date.now()): string {
  const l = new Date(at - 5 * 3600e3)
  const d = Math.round((Date.UTC(l.getUTCFullYear(), l.getUTCMonth(), l.getUTCDate()) - Date.parse(bogDay(now))) / 864e5)
  const h = l.getUTCHours(), m = l.getUTCMinutes()
  const h12 = h % 12 === 0 ? 12 : h % 12
  const dia = d === 0 ? 'hoy ' : d === 1 ? 'mañana ' : ''
  return `${dia}${DIAS[l.getUTCDay()]} ${l.getUTCDate()} de ${MESES[l.getUTCMonth()]} a las ${h12}:${String(m).padStart(2, '0')} ${h < 12 ? 'a. m.' : 'p. m.'}`
}
function bestSlot(platform: 'youtube' | 'tiktok', slug = '', now = Date.now()): { at: number; booked: boolean; text: string } {
  const mine = CAL[platform].find(e => e.slug === slug && Date.parse(e.at) > now - 3600e3)
  if (slug && mine) return { at: Date.parse(mine.at), booked: true, text: whenText(Date.parse(mine.at), now) }
  const others = CAL[platform].filter(e => e.slug !== slug).map(e => Date.parse(e.at))
  const s = SLOTS[platform]
  const bog = new Date(now - 5 * 3600e3)
  for (let d = 0; d < 21; d++) {
    const local = Date.UTC(bog.getUTCFullYear(), bog.getUTCMonth(), bog.getUTCDate() + d)
    const wd = new Date(local).getUTCDay()
    for (const h of wd === 0 || wd === 6 ? s.weekend : s.weekday) {
      const at = local + (h + 5) * 3600e3
      if (at - now < s.leadH * 3600e3) continue
      if (others.some(o => Math.abs(o - at) < GAP_H * 3600e3)) continue
      if (others.filter(o => bogDay(o) === bogDay(at)).length >= MAX_DIA) continue
      return { at, booked: false, text: whenText(at, now) }
    }
  }
  return { at: now, booked: false, text: 'sin franja libre en 3 semanas' }
}
function upcoming(platform: 'youtube' | 'tiktok', now = Date.now()): CalEnt[] {
  return CAL[platform].filter(e => Date.parse(e.at) > now - 2 * 3600e3).slice(0, 4)
}let ttTip: { text: string; at: number } | undefined
let dlState: { text: string; at: number; busy: boolean } | undefined

// Copia out/<slug>.mp4 a Descargas\JCMR Tales y abre la carpeta.
// eslint-disable-next-line @typescript-eslint/no-explicit-any
async function downloadVideo($: any, slug: string): Promise<void> {
  if (!slug || dlState?.busy) return
  dlState = { text: 'Copiando el video a Descargas…', at: Date.now(), busy: true }
  await poll($)
  try {
    const r = await $.process.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', `${STUDIO}/isla/tools/descargar.ps1`, '-Slug', slug],
      { cwd: STUDIO, timeoutMs: 120000 })
    const out = String(r?.stdout ?? '').trim()
    dlState = { text: out.startsWith('OK:') ? `✓ Guardado en ${out.slice(3).trim()}` : `No se pudo copiar: ${out || 'error desconocido'}`, at: Date.now(), busy: false }
  } catch (err) {
    dlState = { text: `No se pudo copiar: ${String(err)}`, at: Date.now(), busy: false }
  }
  await poll($)
}

// eslint-disable-next-line @typescript-eslint/no-explicit-any
async function askClaude($: any, id: Ask, slug: string, project: string): Promise<void> {
  if (asked && Date.now() - asked.at < 15000) return // evita dobles clics
  asked = { id, at: Date.now() }
  if (id === 'tiktok') ttTip = { text: bestSlot('tiktok', slug).text, at: Date.now() }
  await poll($)
  const label = ASKS.find(a => a.id === id)!.label.replace(/^\S+\s+/, '')
  await $.prompt.submit({ text: askText(id, slug, project), asUser: true, consent: `Pulsó «${label}» en el panel del estudio` })
}

// eslint-disable-next-line @typescript-eslint/no-explicit-any
async function control($: any, action: 'pause' | 'resume' | 'night-on' | 'night-off'): Promise<void> {
  busyAction = action
  await poll($)
  try {
    await $.process.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', `${STUDIO}/isla/tools/control.ps1`, '-Action', action],
      { cwd: STUDIO, timeoutMs: 60000 })
  } finally {
    busyAction = ''
    await poll($)
  }
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'estudio', description: 'Abre la consola de producción del Estudio Isla Guacamaya' })
    $.ui.toast('Consola del estudio cargada · escribe /estudio para abrirla')
    const placed = await Promise.race([$.ui.open({ id: PANE, title: TITLE }).catch((err: unknown) => ({ isPlaced: false, err: String(err) })), $.clock.sleep(3000).then(() => ({ isPlaced: false, err: 'esperando pantalla' }))])
    let list: readonly unknown[] = []
    try { list = await $.session.surfaces() } catch { /* sin datos */ }
    try {
      await $.fs.write(`${STUDIO}/isla/estudio_carga.json`, JSON.stringify({ cargado: new Date().toISOString(), panel: placed, pantallas: list }, null, 1))
    } catch { /* no bloquea */ }
    await poll($)
    $.clock.every(1000, () => poll($))
    return next(e)
  })

  on('command.run', { command: 'estudio' }, async $ => {
    await poll($)
    await $.ui.open({ id: PANE, title: TITLE })
    return { text: 'Consola del estudio abierta.' }
  })

  // En el celular: una franja sobre el cuadro de texto con el avance; al tocarla abre la consola completa.
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    if (e.surface !== 'mobile') return next(e)
    const s = await read($, snap)
    if (!s.isFound || !s.stages.length) return next(e)
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    const { Box, Text, Button } = $.ui.resolve(e) as any
    const all = s.stages
    const cur = all.find(x => x.status === 'running')
    const isDone = all.every(x => x.status === 'done')
    const r = all.find(x => x.id === 'render')
    const fr = cur && cur.id === 'render' && r?.max ? ` · ${nf(r.value ?? 0)}/${nf(r.max)}` : ''
    const line = s.paused ? '⏸ En pausa'
      : isDone ? '✓ Video listo'
        : `${s.overallPct.toFixed(0)} % · ${cur ? cur.name : 'en cola'}${fr} · listo ~${s.finishAt} (faltan ${dur(s.leftSec)})`
    return (
      <Box flexDirection="column" padding={1} borderStyle="round" borderColor={ACCENT}>
        <Text bold>{"🎬 " + s.project}</Text>
        <Text>{line}</Text>
        {Button ? <Button label="Abrir consola del estudio" onPress={() => void $.ui.open({ id: PANE, title: TITLE })} /> : null}
      </Box>
    )
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    const t = $.ui.resolve(e) as any
    const { Box, Text, Progress, Code, Button } = t
    const Svg = t.Svg
    const s = await read($, snap)
    const picked = await read($, sel)
    const all = s.stages
    const done = all.filter(x => x.status === 'done').length
    const cur = all.find(x => x.status === 'running')
    const err = all.find(x => x.status === 'error')
    const mood = err ? 'error' : all.length > 0 && done === all.length ? 'done' : cur && !s.paused ? 'work' : 'idle'
    const say = s.paused ? 'En pausa — pulsa Reanudar para continuar'
      : !s.isFound ? 'Sin producción activa'
        : err ? `Hay un error en «${err.name}», lo estoy revisando`
          : mood === 'done' ? 'Video terminado y listo para publicar'
            : cur ? `Coordinando: ${cur.agent} trabaja en «${cur.name}»` : 'Esperando la siguiente etapa'
    const focus = picked || cur?.id || 'director'
    const frames = all.find(x => x.id === 'render')

    const kpi = (label: string, value: string, sub?: string) => (
      <Box flexDirection="column" padding={1} borderStyle="round" borderColor="#30363d" flexGrow={1}>
        <Text dimColor>{label}</Text>
        <Text bold>{value}</Text>
        {sub ? <Text dimColor>{sub}</Text> : null}
      </Box>
    )

    // ficha del agente seleccionado
    const detail = (() => {
      if (focus === 'director') {
        return (
          <Box flexDirection="column" gap={1} padding={1} borderStyle="round" borderColor={ACCENT}>
            <Text bold color={ACCENT}>{DIRECTOR.role}</Text>
            <Text>{say}</Text>
            <Text dimColor>Coordina a los 8 especialistas, revisa cada resultado y corrige lo que no queda bien.</Text>
            {s.cmd ? <Code source={`$ ${s.cmd}`} language="powershell" /> : null}
            <Text dimColor bold>ÚLTIMOS PASOS</Text>
            <Code source={s.log.slice(-10).map(l => `${l.t}  ${l.stage.padEnd(11)} ${l.msg}`).join('\n') || '—'} language="log" />
          </Box>
        )
      }
      const st = all.find(x => x.id === focus)
      const dk = DESKS.find(d => d.id === focus)
      if (!st || !dk) return null
      const mine = s.log.filter(l => l.stage === st.id).slice(-8)
      const timing = st.status === 'done'
        ? `Terminó a las ${st.finishedAt ? clockOf(Date.parse(st.finishedAt)) : '—'}${st.tookSec !== undefined ? ` · tardó ${dur(st.tookSec)}` : ''}`
        : st.status === 'running' || (st.max && (st.value ?? 0) > 0)
          ? `Empezó ${st.startedAt ? 'a las ' + clockOf(Date.parse(st.startedAt)) : ''}${st.tookSec !== undefined ? ` · lleva ${dur(st.tookSec)}` : ''} · faltan ${dur(st.leftSec ?? 0)}`
          : `En cola · tomará ~${dur(st.est * 60)}`
      return (
        <Box flexDirection="column" gap={1} padding={1} borderStyle="round" borderColor={dk.color}>
          <Text bold color={dk.color}>{`${dk.role} · ${st.name}`}</Text>
          <Text color={TONE[st.status]}>{`${GLYPH[st.status]} ${STATUS_TXT[st.status]}${s.paused && st.status === 'running' ? ' (en pausa)' : ''}`}</Text>
          <Text dimColor>{timing}</Text>
          {st.max ? (
            <Box flexDirection="column" gap={1}>
              <Progress label={st.name} value={st.value ?? 0} max={st.max} color={dk.color} valueText={`${nf(st.value ?? 0)} de ${nf(st.max)}`} />
              <Text>{[
                st.current ? `Fotograma en curso: ${nf(st.current)}` : '',
                st.rate ? `Velocidad: ${st.rate} fotogramas/min (${(60 / st.rate).toFixed(1)} s cada uno)` : 'Velocidad: midiendo…',
              ].filter(Boolean).join('   ·   ')}</Text>
            </Box>
          ) : null}
          {st.status === 'running' && st.detail ? (
            <Box flexDirection="column"><Text dimColor bold>AHORA</Text><Text wrap="wrap">{st.detail}</Text></Box>
          ) : null}
          <Box flexDirection="column">
            <Text dimColor bold>{st.status === 'done' ? 'LO QUE HIZO' : st.status === 'pending' ? 'LO QUE VA A HACER' : 'TRABAJO HECHO HASTA AHORA'}</Text>
            {st.work.length ? st.work.map(w => <Text wrap="wrap">{`• ${w}`}</Text>) : <Text dimColor>{`• ${dk.task}`}</Text>}
          </Box>
          {st.files.length ? (
            <Box flexDirection="column"><Text dimColor bold>ARCHIVOS</Text><Code source={st.files.join('\n')} language="text" /></Box>
          ) : null}
          {mine.length ? (
            <Box flexDirection="column"><Text dimColor bold>REGISTRO DEL AGENTE</Text><Code source={mine.map(l => `${l.t}  ${l.msg}`).join('\n')} language="log" /></Box>
          ) : null}
        </Box>
      )
    })()

    const rows: (typeof DESKS)[] = []
    for (let i = 0; i < DESKS.length; i += 2) rows.push(DESKS.slice(i, i + 2))

    return (
      <Box flexDirection="column" padding={1} gap={1}>
        {/* encabezado */}
        <Box flexDirection="column" padding={1} gap={1} borderStyle="round" borderColor={s.paused ? '#e3b341' : ACCENT}>
          <Box flexDirection="row" gap={1} alignItems="center">
            {Svg ? <Svg source={clawd(mood)} alt={say} width={96} height={60} isInteractive /> : null}
            <Box flexDirection="column" flexGrow={1}>
              <Text dimColor>PROYECTO</Text>
              <Text bold>{s.project || 'Estudio Isla Guacamaya'}</Text>
              <Text color={s.paused ? '#e3b341' : err ? TONE.error : mood === 'done' ? TONE.done : ACCENT}>{say}</Text>
            </Box>
          </Box>
          <Progress label="Avance total del video" value={Math.round(s.overallPct * 10) / 10} max={100} color={ACCENT} valueText={`${s.overallPct.toFixed(1)} %`} />
          <Text bold>{mood === 'done' ? '✓ Video listo' : `Listo aprox. a las ${s.finishAt}  ·  faltan ${dur(s.leftSec)}`}</Text>
        </Box>

        {/* controles */}
        <Box flexDirection="column" gap={1} padding={1} borderStyle="round" borderColor={s.paused ? '#e3b341' : s.night ? '#58a6ff' : '#30363d'}>
          <Text dimColor bold>CONTROLES</Text>
          <Box flexDirection="row" gap={1}>
            {s.paused ? (
              <Button key="resume" label={s.busyAction === 'resume' ? 'Reanudando…' : '▶  Reanudar todo'} onPress={() => control($, 'resume')} />
            ) : (
              <Button key="pause" label={s.busyAction === 'pause' ? 'Pausando…' : '⏸  Pausar todo'} onPress={() => control($, 'pause')} />
            )}
            {s.night ? (
              <Button key="night-off" label={s.busyAction === 'night-off' ? 'Saliendo…' : '☀  Salir del modo noche'} onPress={() => control($, 'night-off')} />
            ) : (
              <Button key="night-on" label={s.busyAction === 'night-on' ? 'Activando…' : '🌙  Trabajo nocturno'} onPress={() => control($, 'night-on')} />
            )}
          </Box>
          <Text dimColor wrap="wrap">
            {s.paused ? '⏸ Todo el estudio en pausa (render, montaje, voces y música quedan congelados). Al reanudar sigue exactamente donde iba.'
              : s.night ? '🌙 Modo noche activo: pantalla apagada y equipo despierto, aunque el video termine. Mueve el mouse o toca una tecla y todo vuelve a la normalidad.'
                : 'Trabajo nocturno: apaga la pantalla y deja el equipo trabajando. Sigue así hasta que muevas el mouse o toques una tecla.'}
          </Text>
        </Box>

        {/* mejoras y proyectos */}
        <Box flexDirection="column" gap={1} padding={1} borderStyle="round" borderColor="#a371f7">
          <Text dimColor bold>MEJORAR Y PRODUCIR</Text>
          <Box flexDirection="row" gap={1}>
            {MEJORA.slice(0, 3).map(a => <Button key={`ask-${a.id}`} label={asked?.id === a.id && Date.now() - asked.at < 15000 ? 'Enviado a Claude ✓' : a.label} onPress={() => askClaude($, a.id, s.slug, s.project)} />)}
          </Box>
          <Box flexDirection="row" gap={1}>
            {MEJORA.slice(3).map(a => <Button key={`ask-${a.id}`} label={asked?.id === a.id && Date.now() - asked.at < 15000 ? 'Enviado a Claude ✓' : a.label} onPress={() => askClaude($, a.id, s.slug, s.project)} />)}
          </Box>
          <Text dimColor wrap="wrap">{asked && Date.now() - asked.at < 15000 && MEJORA.some(a => a.id === asked!.id)
            ? `Listo: le pedí a Claude «${ASKS.find(a => a.id === asked!.id)!.label.replace(/^\S+\s+/, '')}». Lo verás en el chat y avanzará aquí.`
            : MEJORA.map(a => `${a.label.split(' ')[0]} ${a.hint}`).join('\n')}</Text>
        </Box>

        {/* publicar */}
        <Box flexDirection="column" gap={1} padding={1} borderStyle="round" borderColor="#ff4f7b">
          <Text dimColor bold>PUBLICAR</Text>
          <Box flexDirection="row" gap={1}>
            {PUBLICA.map(a => <Button key={`ask-${a.id}`} label={asked?.id === a.id && Date.now() - asked.at < 15000 ? 'Enviado a Claude ✓' : a.label} onPress={() => askClaude($, a.id, s.slug, s.project)} />)}
            <Button key="download" label={dlState?.busy ? 'Copiando…' : '⬇  Descargar video'} onPress={() => downloadVideo($, s.slug)} />
          </Box>
          {dlState && Date.now() - dlState.at < 120000 ? <Text wrap="wrap" color={dlState.text.startsWith('✓') ? '#3fb950' : undefined}>{dlState.text}</Text> : null}
          {(() => { const y = bestSlot('youtube', s.slug); return <Text wrap="wrap">{y.booked ? `▶ YouTube: este video ya está programado para ${y.text}.` : `▶ YouTube: se programará ${y.text} (la mejor hora libre, sin cruzarse con otros videos).`}</Text> })()}
          {ttTip && Date.now() - ttTip.at < 6 * 3600e3 ? (
            <Box flexDirection="column" padding={1} borderStyle="round" borderColor="#25f4ee">
              <Text bold color="#25f4ee">♪ TikTok · mejor hora para publicar</Text>
              <Text bold>{`Publícalo ${ttTip.text}`}</Text>
              <Text dimColor wrap="wrap">En tu navegador normal: tiktok.com/tiktokstudio/upload → sube el video de Descargas\JCMR Tales → pega el texto → activa «Contenido generado por IA» → Programar → esa hora.</Text>
            </Box>
          ) : (
            (() => { const k = bestSlot('tiktok', s.slug); return <Text dimColor wrap="wrap">{k.booked ? `♪ TikTok: este video está anotado para ${k.text}.` : `♪ TikTok: la mejor hora libre para programarlo es ${k.text}.`}</Text> })()
          )}
          <Box flexDirection="column">
            <Text dimColor bold>CALENDARIO (hora de Bogotá)</Text>
            {upcoming('youtube').length + upcoming('tiktok').length === 0 ? <Text dimColor>Nada programado todavía.</Text> : null}
            {upcoming('youtube').map(e => <Text key={`cy-${e.slug}`} wrap="wrap">{`▶ ${whenText(Date.parse(e.at))} · ${e.titulo ?? e.slug}`}</Text>)}
            {upcoming('tiktok').map(e => <Text key={`ct-${e.slug}`} wrap="wrap" color="#25f4ee">{`♪ ${whenText(Date.parse(e.at))} · ${e.titulo ?? e.slug}`}</Text>)}
          </Box>
        </Box>

        {/* indicadores en tiempo real */}
        <Box flexDirection="row" gap={1}>
          {kpi('TRANSCURRIDO', dur(s.elapsedSec))}
          {kpi('FOTOGRAMAS HD', frames?.max ? `${nf(frames.value ?? 0)} / ${nf(frames.max)}` : '—', frames?.current ? `renderizando el ${nf(frames.current)}` : undefined)}
        </Box>
        <Box flexDirection="row" gap={1}>
          {kpi('VELOCIDAD', frames?.rate ? `${frames.rate} / min` : '—', frames?.rate ? `${(60 / frames.rate).toFixed(1)} s por fotograma` : 'se mide en vivo')}
          {kpi('ETAPA', cur ? `${all.indexOf(cur) + 1} de ${all.length}` : `${done} de ${all.length}`, cur?.name)}
        </Box>

        {/* oficina */}
        <Text dimColor bold>OFICINA · pulsa un agente para ver su ficha</Text>
        {Svg ? <Svg source={directorSvg(all, !!cur && !s.paused, focus === 'director', say)} alt={say} isInteractive /> : null}
        <Button key="pick-director" label={`${focus === 'director' ? '◉' : '○'}  Director · Claude Code`} onPress={() => update($, sel, () => 'director')} />
        {rows.map(row => (
          <Box flexDirection="row" gap={1}>
            {row.map((d, i) => {
              const st = all.find(x => x.id === d.id)
              return (
                <Box flexDirection="column" gap={1} flexGrow={1}>
                  {Svg ? <Svg source={deskSvg(d, st, focus === d.id, i + d.id.length)} alt={`${d.role}: ${st ? STATUS_TXT[st.status] : ''}`} isInteractive /> : null}
                  <Button key={`pick-${d.id}`} label={`${focus === d.id ? '◉' : '○'}  ${d.role}`} onPress={() => update($, sel, () => d.id)} />
                </Box>
              )
            })}
          </Box>
        ))}

        {/* ficha del agente */}
        <Text dimColor bold>FICHA DEL AGENTE</Text>
        {detail}

        <Text dimColor>{`${s.slug ? s.slug + '  ·  ' : ''}actualizado ${s.updated}`}</Text>
      </Box>
    )
  })
}
