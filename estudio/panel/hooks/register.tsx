// Estudio Isla Guacamaya — consola de producción junto al chat.
// Cada segundo lee isla/progreso.json y isla/control.json, cuenta los fotogramas reales, mide la velocidad exacta y
// calcula el tiempo restante y la hora de entrega. La oficina muestra a cada agente animado; al pulsar uno se abre su
// ficha: en qué trabaja ahora o qué hizo, cuánto tardó y qué archivos produjo.
import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

import type { LogLine, Snapshot, StageView } from '../types'
import { DESKS, DIRECTOR, deskSvg, directorSvg } from './office'
import { bannerSvg, barsSvg, stepperSvg, weekSvg } from './visual'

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
const tab = atom({ plugin: 'estudio-isla', key: 'tab' } as const, 'produccion', { shape: 'tab-1' })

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

let lastSig = '', lastDraw = 0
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
    CANAL = JSON.parse((await $.fs.read(CANALFILE)).replace(/^\uFEFF/, ''))
  } catch {
    /* sin cifras todavía */
  }
  if (Date.now() - guiasAt > 60000) {
    guiasAt = Date.now()
    try {
      GUIAS = (await $.fs.list(`${STUDIO}/isla/guias`) as { name: string; kind: string; mtimeMs: number }[])
        .filter(f => f.kind === 'file' && f.name.endsWith('.md')).sort((a, b) => b.mtimeMs - a.mtimeMs).slice(0, 6)
        .map(f => ({ name: f.name, at: f.mtimeMs }))
    } catch { /* sin guías */ }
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
  // El panel se redibuja entero en cada cambio: si cambia cada segundo, el scroll se traba.
  // Solo se redibuja al instante si cambia algo importante; los relojes y contadores, como mucho cada 5 s.
  const sig = JSON.stringify([raw.project, raw.slug, raw.cmd, log.length, log[log.length - 1]?.msg, stages.map(x => [x.id, x.status, x.detail, x.work.length]), !!ctl.paused, !!ctl.night, busyAction])
  if (sig === lastSig && now - lastDraw < 5000) return
  lastSig = sig
  lastDraw = now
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
  | 'nichos' | 'estilos' | 'memes' | 'analizar' | 'ideas' | 'titulos' | 'competencia' | 'serie' | 'gancho' | 'ingles'
  | 'lote1' | 'lote2' | 'lote3' | 'en1' | 'en2' | 'en3' | 'gemelo' | 'semana'
  | 'nichos_en' | 'ganchos' | 'titulos_top' | 'duracion' | 'hora' | 'comentarios'
const ASKS: { id: Ask; label: string; hint: string }[] = [
  { id: 'sfx', label: '🔊  Mejorar efectos de sonido', hint: 'Revisa cada efecto contra la imagen y la voz: tiempos, volumen, efectos que faltan o sobran.' },
  { id: 'voces', label: '🎙  Mejorar voces', hint: 'Escucha la narración por tramos: pronunciación, ritmo, pausas y emoción; regenera lo que suene mal.' },
  { id: 'musica', label: '🎵  Cambiar música de fondo', hint: 'Compone una pista nueva y original que siga la historia y la pone debajo de la voz, sin volver a renderizar la imagen.' },
  { id: 'video', label: '🎬  Mejorar video', hint: 'Revisa el video plano por plano: encuadres, subtítulos, continuidad y errores visuales; corrige y vuelve a montar.' },
  { id: 'youtube', label: '▶  Programar en YouTube', hint: 'Prepara título, descripción y #, te los muestra y, al aprobar, programa el video a la mejor hora de hoy o de mañana.' },
  { id: 'tiktok', label: '♪  Preparar para TikTok', hint: 'Copia el video a Descargas, escribe el texto con # y te dice la mejor hora de hoy o de mañana para programarlo en TikTok Studio.' },
  { id: 'siguiente', label: '🚀  Siguiente proyecto', hint: 'Elige el mejor guion pendiente y arranca un video nuevo de principio a fin.' },
  { id: 'nichos', label: '🔎  Investigar nichos', hint: 'Mide en YouTube qué temas tienen muchas vistas y poca competencia, en español e inglés.' },
  { id: 'estilos', label: '🎨  Estilos de video', hint: 'Estudia cómo están hechos los Shorts que más crecen: ritmo, duración, cámara, subtítulos y gancho.' },
  { id: 'memes', label: '🔥  Memes y tendencias', hint: 'Busca los memes, frases y formatos que están subiendo esta semana y cómo usarlos sin copiar.' },
  { id: 'competencia', label: '👀  Revisar competencia', hint: 'Los canales de nuestro nicho que más crecieron en 7 días: qué suben y qué les funciona.' },
  { id: 'analizar', label: '📈  Analizar mis videos', hint: 'Lee vistas y retención real de cada video: por qué ganaron los buenos y dónde se va la gente.' },
  { id: 'ideas', label: '💡  5 ideas para el próximo', hint: 'Propone 5 historias con prueba de que funcionan, ordenadas de mejor a peor, sin repetir temas quemados.' },
  { id: 'serie', label: '📺  Crear una miniserie', hint: 'Diseña una serie de episodios con nombre, personajes fijos y un final que haga esperar el siguiente.' },
  { id: 'titulos', label: '🏷  Título y descripción', hint: 'Escribe 5 títulos para el video actual, elige el mejor y revisa descripción y #.' },
  { id: 'gancho', label: '⚡  Revisar el gancho', hint: 'Revisa los primeros 3 segundos del video actual: primer fotograma, frase y tarjeta en pantalla.' },
  { id: 'lote1', label: '🎬  Hacer 1 video', hint: 'Investiga rápido, escribe, produce, revisa y programa un video nuevo en español.' },
  { id: 'lote2', label: '🎬🎬  Hacer 2 videos', hint: 'Dos videos seguidos con temas distintos, cada uno programado en su mejor hora libre.' },
  { id: 'lote3', label: '🎬🎬🎬  Hacer 3 videos', hint: 'Tres videos seguidos; ideal para dejar el equipo trabajando de noche.' },
  { id: 'en1', label: '🇺🇸  1 video en inglés', hint: 'Un video hecho desde cero en inglés: guion, voces, subtítulos y título en inglés.' },
  { id: 'en2', label: '🇺🇸🇺🇸  2 videos en inglés', hint: 'Dos videos en inglés seguidos, con temas que funcionan en el público de habla inglesa.' },
  { id: 'en3', label: '🇺🇸🇺🇸🇺🇸  3 videos en inglés', hint: 'Tres videos en inglés seguidos, cada uno programado sin cruzarse con los demás.' },
  { id: 'gemelo', label: '♻  Otro como el más visto', hint: 'Estudia nuestro video más visto y hace uno nuevo con la misma fórmula y otro tema.' },
  { id: 'semana', label: '🗓  Planear la semana', hint: 'Arma el calendario de los próximos 7 días: qué video, a qué hora y por qué. No produce nada.' },
  { id: 'nichos_en', label: '🌍  Nichos en inglés', hint: 'Qué funciona en Shorts en inglés que todavía nadie hace en español.' },
  { id: 'ganchos', label: '🧲  Ganchos virales', hint: 'Los primeros segundos de los Shorts más vistos de la semana: qué se ve y qué se dice.' },
  { id: 'titulos_top', label: '🎯  Títulos que funcionan', hint: 'Patrones de los títulos con más vistas en nuestro nicho y en el nuestro.' },
  { id: 'duracion', label: '⏱  Duración perfecta', hint: 'Cruza duración y retención de nuestros videos y de los que más crecen.' },
  { id: 'hora', label: '🕒  Mejor hora para publicar', hint: 'A qué hora llega más gente a nuestros videos y ajusta el calendario.' },
  { id: 'comentarios', label: '💬  Ideas de los comentarios', hint: 'Lee los comentarios de nuestros videos y de la competencia y saca ideas y ganchos.' },
  { id: 'ingles', label: '🌎  Versión en inglés', hint: 'Prepara la pista de voz, el título y la descripción en inglés del video actual.' },
]
const MEJORA = ASKS.filter(a => ['sfx', 'voces', 'musica', 'video', 'siguiente'].includes(a.id))
const INVESTIGA = ASKS.filter(a => ['nichos', 'estilos', 'memes', 'competencia', 'analizar', 'ideas', 'serie'].includes(a.id))
const CRECER = ASKS.filter(a => ['titulos', 'gancho', 'ingles'].includes(a.id))
const FABRICA = ASKS.filter(a => ['lote1', 'lote2', 'lote3'].includes(a.id))
const FABRICA_EN = ASKS.filter(a => ['en1', 'en2', 'en3'].includes(a.id))
const EXTRA = ASKS.filter(a => ['gemelo', 'semana'].includes(a.id))
const VIRAL = ASKS.filter(a => ['ganchos', 'titulos_top', 'duracion', 'hora', 'nichos_en', 'comentarios'].includes(a.id))
const PUBLICA = ASKS.filter(a => a.id === 'youtube' || a.id === 'tiktok')
let asked: { id: Ask; at: number } | undefined

function askText(id: Ask, slug: string, project: string): string {
  const p = slug ? `isla/projects/${slug}` : 'el proyecto actual'
  const base = `[Panel del estudio] Pulsé «${ASKS.find(a => a.id === id)!.label.replace(/^\S+\s+/, '')}» para el video «${project || slug}» (${p}). `
  const base0 = `[Panel del estudio] Pulsé «${ASKS.find(a => a.id === id)!.label.replace(/^\S+\s+/, '')}». `
  const fin0 = ' Guarda lo que encuentres en una guía de isla/guias/ (sin contar el final de videos que no han salido), súbela al repositorio y dame en el chat un resumen corto con los números, qué recomiendas y qué vas a aplicar en los próximos videos.'
  const fin = ' Actualiza isla/progreso.json en cada paso para que lo vea en el panel, no toques lo que ya está bien, y al final dime en pocas líneas qué errores encontraste, qué corregiste y qué no pudiste verificar.'
  switch (id) {
    case 'sfx': return base + 'Revisa todos los efectos de sonido: que cada uno caiga exacto con la acción en pantalla y no tape la voz, que el volumen sea parejo, que no se repita el mismo sonido de forma cansona y que no falte ninguno en momentos clave (golpes, apariciones, transiciones, final). Corrige sfx.json, vuelve a montar el MP4 y revísalo.' + fin
    case 'voces': return base + 'Revisa la narración completa: palabras mal pronunciadas, ritmo, pausas demasiado largas o cortas, frases sin emoción y cortes raros. Regenera con ElevenLabs solo los tramos que lo necesiten (dime cuántos caracteres gasté), reajusta subtítulos y tiempos, vuelve a montar el MP4 y revísalo.' + fin
    case 'musica': return base + 'Cambia la música de fondo: compón con ElevenLabs Music una pista nueva y original (sin copiar canciones con derechos) que siga cada parte de la historia, con un estilo distinto a la actual pero que encaje con el tono. Guarda la anterior por si quiero volver a ella, mezcla la nueva debajo de la voz sin taparla, vuelve a montar el MP4 sin volver a renderizar la imagen y dime qué estilo elegiste.' + fin
    case 'video': return base + 'Revisa el video plano por plano: personajes cortados o fuera de cuadro, cámara dentro de objetos, subtítulos sobre caras o fuera de la zona segura de Shorts/TikTok, saltos de continuidad, planos demasiado largos o vacíos y cualquier error visual. Corrige la escena, vuelve a renderizar solo los fotogramas afectados (en public/isla/<slug>/frames_fix y luego cópialos encima; antes apunta el contador del panel con `node isla/tools/progreso.mjs count render public/isla/<slug>/frames_fix <total>` y pon la etapa render en running y montaje en pending, para que el panel muestre el avance y el tiempo restante reales), monta el MP4 y verifica el resultado.' + fin
    case 'youtube': return base + 'Sube y programa en YouTube el video final (out/<slug>.mp4) con isla/tools/youtube.mjs, sin esperar mi aprobación: escribe o revisa <proyecto>/publicar.json con un título llamativo (máx. 100 caracteres), una descripción corta y 3 o 4 # en español neutro para atraer más audiencia, y usa publishAt: "auto" para que la herramienta elija la mejor hora LIBRE (`node isla/tools/youtube.mjs hora youtube <slug>`): no puede cruzarse con otro video de isla/calendario.json (al menos 4 h de distancia y máximo 3 por día); puede ser hoy, mañana o el siguiente día bueno. Pon "aprobado": true, sube, verifica con `estado` y dime el título, el enlace y la hora exacta de publicación.' + fin
    case 'tiktok': return base + 'Prepara el video final para TikTok: cópialo a Descargas\\JCMR Tales con isla/tools/descargar.ps1 (sin abrir la carpeta si ya lo hice), escribe el texto (máx. 150 caracteres) con 3 a 5 # en español neutro, calcula con `node isla/tools/youtube.mjs hora tiktok <slug>` la mejor hora LIBRE (no se cruza con los videos anteriores de isla/calendario.json: al menos 4 h de distancia y máximo 3 por día; puede ser el mismo día a otra hora con buena visibilidad o un día siguiente) y anótala con `node isla/tools/youtube.mjs reservar tiktok <slug> auto "<título>"` para que el próximo video no la pise. Dámelo todo en un recuadro con los pasos para programarlo en tiktok.com/tiktokstudio/upload desde mi navegador normal (subir el archivo, pegar el texto, activar «Contenido generado por IA», Programar a esa hora). No uses Higgsfield: su formulario no aparece en esta app.' + fin
    case 'lote1': case 'lote2': case 'lote3': case 'en1': case 'en2': case 'en3': {
      const n = +id.slice(-1), en = id.startsWith('en')
      return `[Panel del estudio] Pulsé «Hacer ${n} video${n > 1 ? 's' : ''}${en ? ' en inglés' : ''}». Haz ${n === 1 ? 'un video nuevo' : `${n} videos nuevos seguidos, uno detrás de otro`} de principio a fin, sin esperar mi aprobación (la producción está aprobada). Antes de cada uno, revisa rápido con datos reales qué está funcionando (isla/guias/formula-vigente.md, la última investigación y las vistas de nuestros videos con isla/tools/canal_panel.mjs) y elige el tema con más vistas y menos competencia; ${n > 1 ? 'cada video con un tema distinto y ' : ''}sin repetir temas ya hechos o quemados.` +
        (en ? ' Todo en INGLÉS natural de Estados Unidos: guion, voces de ElevenLabs con acento nativo, subtítulos, tarjetas en pantalla, título, descripción y #; elige temas que funcionen en el público de habla inglesa. Publícalo en el canal actual con título y descripción en inglés (no crees un canal nuevo sin preguntarme).' : ' Todo en español neutro.') +
        ' Sigue isla/guias/manual-del-estudio.md, retencion.md y render-rapido.md: JC de protagonista, gancho en el primer segundo, duración que más retiene según nuestros datos, música de la biblioteca y efectos en capas. Revisa dos fotogramas por plano del video final, prográmalo en YouTube con publishAt "auto" (mejor hora libre, al menos 4 h entre videos y máx. 3 por día), mándame la copia para celular y una notificación al celular al terminar CADA video, guarda todo en el repositorio y pon el panel en el video que estés haciendo.' + fin
    }
    case 'gemelo': return base0 + 'Mira cuál es nuestro video con más vistas (isla/tools/canal_panel.mjs y retencion), explica por qué funcionó (tema, gancho, título, duración, ritmo) y haz un video nuevo con la misma fórmula pero otro tema que no esté quemado. Prodúcelo completo, revísalo, prográmalo en la mejor hora libre y avísame al celular.' + fin
    case 'semana': return base0 + 'Planea los próximos 7 días del canal: qué video sale cada día y a qué hora (respeta isla/calendario.json: 4 h entre videos y máx. 3 por día), con el tema, el gancho y por qué, basado en lo que mejor nos ha funcionado. Incluye lo que ya está programado. No produzcas nada todavía: muéstramelo en una tabla y pregúntame si arranco.' + fin0
    case 'nichos_en': return base0 + 'Investiga qué formatos y temas de Shorts animados están explotando en inglés en los últimos 14 días y que casi nadie hace en español. Mide vistas, canales pequeños que lo logran y saturación en ambos idiomas, y dime cuáles podemos traer al español y cuáles hacer directo en inglés.' + fin0
    case 'ganchos': return base0 + 'Estudia los primeros 3 segundos de los 20 Shorts animados más vistos de la última semana (español e inglés): qué se ve en el primer fotograma, qué se dice, qué texto sale en pantalla y qué sonido. Compáralo con los ganchos de nuestros videos y dame una lista de ganchos que podamos usar.' + fin0
    case 'titulos_top': return base0 + 'Saca los patrones de los títulos con más vistas en nuestro nicho (español e inglés) y en nuestro canal: largo, palabras en mayúscula, emojis, preguntas, números y #. Dame plantillas de título concretas y cuáles evitar.' + fin0
    case 'duracion': return base0 + 'Cruza la duración con la retención y las vistas de nuestros videos (youtube.mjs retencion) y de los Shorts que más crecen en nuestro nicho. Dime la duración ideal y cuántas palabras por segundo usar.' + fin0
    case 'hora': return base0 + 'Mira con isla/tools/youtube.mjs audiencia y las vistas por hora de nuestros videos a qué horas y días llega más gente, compáralo con las franjas de isla/tools/youtube.mjs (SLOTS) y propón cambios de horario con datos. No muevas videos ya programados sin preguntarme.' + fin0
    case 'comentarios': return base0 + 'Lee los comentarios de nuestros videos y de los 10 videos más vistos de la competencia en nuestro nicho, sin guardar nombres de personas. Saca qué pide la gente, qué recuerdos cuenta, qué le dio risa, e ideas de historias y ganchos. No respondas ningún comentario.' + fin0
    case 'nichos': return base0 + 'Investiga a fondo qué nichos de Shorts animados tienen ahora muchas vistas y poca competencia, en español y en inglés. Mide con isla/tools/saturacion.mjs y la API de YouTube (vistas típicas, % de videos que pasan de 100 mil, cuántos canales pequeños lo hacen y cuántos se quedan bajo 2 mil). Compara con nuestro nicho actual de isla/guias/formula-vigente.md y recomienda los 3 mejores con datos. No gastes créditos de vidIQ sin preguntarme.' + fin0
    case 'estilos': return base0 + 'Estudia cómo están hechos los Shorts animados que más crecieron en los últimos 7 a 14 días (español e inglés): duración, palabras por segundo, cambios de plano, tipo de cámara, subtítulos, primer fotograma, música y final. Compáralo con nuestros videos y dime qué cambiar en el estilo y la animación, con ejemplos y enlaces.' + fin0
    case 'memes': return base0 + 'Busca los memes, frases, sonidos y formatos que están subiendo esta semana en Shorts y TikTok (español e inglés) y que sirvan para nuestras historias animadas. No uses personajes, canciones ni marcas con derechos de otros: dime cómo adaptar cada uno de forma original. Ordénalos por qué tan rápido están creciendo y qué tan saturados están.' + fin0
    case 'competencia': return base0 + 'Revisa los canales de nuestro nicho (historias animadas y recuerdos de infancia) que más crecieron en los últimos 7 días, en español e inglés: qué subieron, cuánto sacó cada video, cada cuánto publican, títulos y duración. Dime qué les funciona que nosotros no hacemos.' + fin0
    case 'analizar': return base0 + 'Analiza todos los videos del canal con isla/tools/youtube.mjs stats, retencion y audiencia: vistas, % visto, en qué segundo se va la gente, de dónde llega y qué ganaron los mejores frente a los peores. Saca reglas concretas para los próximos videos y actualiza isla/guias/formula-vigente.md si los datos lo justifican.' + fin0
    case 'ideas': return base0 + 'Propón 5 ideas de historia para los próximos videos dentro del nicho que más funciona (isla/guias/formula-vigente.md), cada una con prueba de que el tema funciona (videos parecidos y sus vistas), qué tan saturado está, el gancho del primer segundo, el giro y el título. Ordénalas de mejor a peor y no repitas temas ya hechos o quemados. No empieces a producir hasta que yo elija.' + fin0
    case 'serie': return base0 + 'Diseña una miniserie para el canal: nombre, idea en una frase, personajes fijos (JC de protagonista), 5 episodios con su gancho y su final que deje esperando el siguiente, y cómo se titula cada parte para que la gente busque la serie. Basa la propuesta en series de Shorts que funcionan ahora, con datos.' + fin0
    case 'titulos': return base + 'Escribe 5 títulos para este video (máx. 100 caracteres, español neutro, que den curiosidad sin mentir), compáralos con los títulos de nuestros videos que más vistas sacaron y elige el mejor. Revisa también la descripción y los #. Si el video ya está programado o publicado, muéstrame el cambio y pregúntame antes de tocarlo en YouTube.' + fin
    case 'gancho': return base + 'Revisa los primeros 3 segundos del video: el primer fotograma (que tenga cara o acción, nunca un plano quieto), la primera frase, la tarjeta en pantalla y el sonido. Compáralo con los ganchos de nuestros videos que más retuvieron y dime qué cambiar. Si hay que corregirlo, hazlo, vuelve a montar y revísalo; si ya está programado en YouTube, pregúntame antes de reemplazarlo.' + fin
    case 'ingles': return base + 'Prepara la versión en inglés de este video: la pista de voz en inglés (pista_idioma y render de audio), el título, la descripción y los # en inglés, y déjamelos en Descargas\\JCMR Tales. Dime cómo agregar la pista en YouTube Studio.' + fin
    case 'siguiente': return '[Panel del estudio] Pulsé «Siguiente proyecto». Sigue al pie de la letra isla/guias/manual-del-estudio.md e isla/guias/investigacion-viralidad.md. Elige el guion pendiente más fuerte de isla/guiones/temporada-1.md y mejóralo con la lista de control del manual (gancho de 12 palabras o menos en 3 s, re-gancho cada 10–15 s, giro antes del segundo 45, pista sembrada que se paga, 3 momentos de humor, 160–190 palabras, 65 a 90 s; si no cabe, Parte 1 y Parte 2; pregunta al público en el texto; primer fotograma con cara o acción, nunca plano general quieto; título-gancho en pantalla desde el fotograma 0 y tarjetas arriba cada 5–15 s con story.banners). Haz la ficha de cada personaje (silueta, color firma, 1–2 detalles, forma de caminar, voz) y produce el video completo: personajes estilo Roblox con vida(), gestos() en cada diálogo y postura() en cada emoción; escenarios elaborados con objetos vivos; cámara siempre en movimiento; narrador y voces distintas para cada personaje con ElevenLabs; música por emoción de cada escena: primero reutiliza la biblioteca con isla/sonido/reusar_musica.mjs (0 créditos) y compone con plan_musica.mjs solo las emociones que falten, "duck": true; efectos en capas (ambiente, foley, golpes, transiciones); subtítulos y formato vertical para Shorts y TikTok. Todo en español neutro, entendible en cualquier país. Muéstrame el guion y el storyboard cuando estén listos y sigue sin esperar mi aprobación (la producción está aprobada de antemano).' + fin
  }
}

// ---- mejor hora LIBRE de publicación (hora de Bogotá, UTC-5) — misma regla que isla/tools/youtube.mjs ----
// Lee isla/calendario.json: no cruza con otro video de la misma plataforma (≥ 4 h de distancia, máx. 3 por día).
const SLOTS = {
  youtube: { weekday: [12, 16, 20], weekend: [11, 15, 19], leadH: 2 },
  tiktok: { weekday: [19, 21, 13], weekend: [12, 19, 16], leadH: 0.5 },
} as const
const GAP_H = 4, MAX_DIA = 3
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
}
// ---- cifras del canal (isla/canal.json, lo escribe isla/tools/canal_panel.mjs) ----
type CanalVid = { id: string; titulo: string; publico: boolean; sale: string | null; seg: number; vistas: number; likes: number; comentarios: number; porHora?: number }
type Canal = { at?: string; subs?: number; vistas?: number; videos?: number; lista?: CanalVid[]; antes?: { at: string; subs: number } }
const CANALFILE = `${STUDIO}/isla/canal.json`
let CANAL: Canal = {}
let canalBusy = false
let canalMsg = ''
let GUIAS: { name: string; at: number }[] = []
let guiasAt = 0
// eslint-disable-next-line @typescript-eslint/no-explicit-any
async function refreshCanal($: any): Promise<void> {
  if (canalBusy) return
  canalBusy = true
  canalMsg = 'Leyendo YouTube…'
  try {
    const r = await $.process.run(['node', `${STUDIO}/isla/tools/canal_panel.mjs`], { cwd: STUDIO, timeoutMs: 90000 })
    const out = String(r?.stdout ?? '').trim()
    canalMsg = out.startsWith('OK:') ? '' : `No se pudo leer YouTube: ${(out || String(r?.stderr ?? '')).slice(0, 160)}`
  } catch (err) {
    canalMsg = `No se pudo leer YouTube: ${String(err).slice(0, 160)}`
  } finally {
    canalBusy = false
    await poll($)
  }
}
const ago = (iso?: string) => {
  if (!iso) return 'nunca'
  const m = Math.round((Date.now() - Date.parse(iso)) / 60000)
  return m < 1 ? 'hace un momento' : m < 60 ? `hace ${m} min` : `hace ${Math.floor(m / 60)} h ${m % 60} min`
}
const short = (t: string, n = 46) => { const c = t.replace(/\s#\S+/g, '').trim(); return c.length > n ? c.slice(0, n - 1) + '…' : c }
const big = (n?: number) => n === undefined ? '—' : n >= 1e6 ? `${(n / 1e6).toFixed(2)} M` : n >= 1e4 ? `${(n / 1e3).toFixed(1)} mil` : nf(n)

let ttTip: { text: string; at: number } | undefined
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
    void refreshCanal($)
    $.clock.every(10 * 60 * 1000, () => refreshCanal($))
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
    const cur_tab = await read($, tab)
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
    const isSent = (id: Ask) => !!asked && asked.id === id && Date.now() - asked.at < 15000

    const section = (title: string, color: string, sub: string | null, ...kids: unknown[]) => (
      <Box flexDirection="column" gap={1} padding={1} borderStyle="round" borderColor={color}>
        <Box flexDirection="column">
          <Text bold color={color}>{title}</Text>
          {sub ? <Text dimColor wrap="wrap">{sub}</Text> : null}
        </Box>
        {kids}
      </Box>
    )
    const kpi = (label: string, value: string, sub?: string, color?: string) => (
      <Box flexDirection="column" padding={1} borderStyle="round" borderColor={color ?? '#30363d'} flexGrow={1}>
        <Text dimColor>{label}</Text>
        <Text bold color={color}>{value}</Text>
        {sub ? <Text dimColor wrap="wrap">{sub}</Text> : null}
      </Box>
    )
    // botón tarjeta: título grande y una línea que explica qué hace
    const card = (a: { id: Ask; label: string; hint: string }, color: string) => {
      const [emoji, ...rest] = a.label.split(/\s+/)
      const name = rest.join(' ')
      return (
        <Button key={`ask-${a.id}`} label={isSent(a.id) ? `${name}: enviado a Claude` : name} onPress={() => askClaude($, a.id, s.slug, s.project)}>
          <Box flexDirection="column" padding={1} borderStyle="round" borderColor={isSent(a.id) ? '#3fb950' : color}>
            <Text bold color={isSent(a.id) ? '#3fb950' : undefined}>{isSent(a.id) ? `✓  ${name}: enviado a Claude` : `${emoji}  ${name}`}</Text>
            <Text dimColor wrap="wrap">{a.hint}</Text>
          </Box>
        </Button>
      )
    }
    const grid = (items: { id: Ask; label: string; hint: string }[], color: string, cols = 2) => {
      const out: unknown[] = []
      for (let i = 0; i < items.length; i += cols) {
        out.push(
          <Box key={`row-${items[i]!.id}`} flexDirection="row" gap={1}>
            {items.slice(i, i + cols).map(a => <Box key={`cell-${a.id}`} flexDirection="column" flexGrow={1} flexShrink={1} width={cols === 3 ? '33%' : '50%'}>{card(a, color)}</Box>)}
          </Box>,
        )
      }
      return out
    }
    const sentNote = asked && Date.now() - asked.at < 15000
      ? <Text color="#3fb950" wrap="wrap">{`✓ Le pedí a Claude «${ASKS.find(a => a.id === asked!.id)!.label.replace(/^\S+\s+/, '')}». Lo verás en el chat.`}</Text>
      : null

    // ---------------- encabezado (siempre visible)
    const tone = s.paused ? '#e3b341' : err ? TONE.error : mood === 'done' ? TONE.done : '#ffb38a'
    const header = Svg ? (
      <Box flexDirection="column" gap={1}>
        <Svg source={bannerSvg({ project: s.project || 'Sin video en curso', status: all.length && mood !== 'done' && !s.paused ? `${say} · listo ~${s.finishAt}` : say, pct: s.overallPct, subs: CANAL.subs, vistas: CANAL.vistas, working: mood === 'work', tone })} alt={`${s.project}: ${say}`} />
        {all.length ? <Svg source={stepperSvg(all)} alt={all.map(x => `${x.name}: ${STATUS_TXT[x.status]}`).join(', ')} /> : null}
        {all.length && mood !== 'done' ? <Text dimColor>{s.paused ? '⏸ En pausa' : `⏱ Listo aprox. a las ${s.finishAt}  ·  faltan ${dur(s.leftSec)}  ·  llevamos ${dur(s.elapsedSec)}`}</Text> : null}
      </Box>
    ) : (
      <Box flexDirection="column" padding={1} gap={1} borderStyle="round" borderColor={s.paused ? '#e3b341' : ACCENT}>
        <Box flexDirection="row" gap={1} alignItems="center">
          {Svg ? <Svg source={clawd(mood)} alt={say} width={96} height={60} /> : null}
          <Box flexDirection="column" flexGrow={1}>
            <Text dimColor>JCMR TALES · ESTUDIO</Text>
            <Text bold>{s.project || 'Sin video en curso'}</Text>
            <Text color={s.paused ? '#e3b341' : err ? TONE.error : mood === 'done' ? TONE.done : ACCENT} wrap="wrap">{say}</Text>
          </Box>
          <Box flexDirection="column" alignItems="flex-end">
            <Text dimColor>SUSCRIPTORES</Text>
            <Text bold color="#ff4f7b">{big(CANAL.subs)}</Text>
            <Text dimColor>{`${big(CANAL.vistas)} vistas`}</Text>
          </Box>
        </Box>
        {all.length ? <Progress label="Avance del video" value={Math.round(s.overallPct * 10) / 10} max={100} color={ACCENT} valueText={`${s.overallPct.toFixed(1)} %`} /> : null}
        {all.length ? <Text bold>{mood === 'done' ? '✓ Video listo' : s.paused ? '⏸ En pausa' : `Listo aprox. a las ${s.finishAt}  ·  faltan ${dur(s.leftSec)}`}</Text> : null}
      </Box>
    )

    // ---------------- pestañas
    const TABS: { id: string; label: string }[] = [
      { id: 'produccion', label: '🎬 Producción' },
      { id: 'investigar', label: '🔎 Investigar' },
      { id: 'canal', label: '📈 Canal' },
      { id: 'oficina', label: '🏢 Oficina' },
    ]
    const tabs = (
      <Box flexDirection="row" gap={1}>
        {TABS.map(x => (
          <Button key={`tab-${x.id}`} label={x.label} variant={cur_tab === x.id ? 'primary' : 'secondary'} onPress={() => update($, tab, () => x.id)} />
        ))}
      </Box>
    )

    // ---------------- PRODUCCIÓN
    const produccion = [
      section('CONTROLES', s.paused ? '#e3b341' : s.night ? '#58a6ff' : '#8b949e',
        s.paused ? 'Todo en pausa: render, montaje, voces y música quedan congelados. Al reanudar sigue donde iba.'
          : s.night ? 'Modo noche activo: pantalla apagada y equipo despierto. Mueve el mouse para volver.'
            : 'Pausa todo el estudio o deja el equipo trabajando de noche con la pantalla apagada.',
        <Box key="ctl" flexDirection="row" gap={1}>
          {s.paused
            ? <Button key="resume" variant="primary" label={s.busyAction === 'resume' ? 'Reanudando…' : '▶  Reanudar todo'} onPress={() => control($, 'resume')} />
            : <Button key="pause" label={s.busyAction === 'pause' ? 'Pausando…' : '⏸  Pausar todo'} onPress={() => control($, 'pause')} />}
          {s.night
            ? <Button key="night-off" label={s.busyAction === 'night-off' ? 'Saliendo…' : '☀  Salir del modo noche'} onPress={() => control($, 'night-off')} />
            : <Button key="night-on" label={s.busyAction === 'night-on' ? 'Activando…' : '🌙  Trabajo nocturno'} onPress={() => control($, 'night-on')} />}
        </Box>,
      ),
      section('🏭 FÁBRICA DE VIDEOS', '#d97757', 'Pulsa uno y me encargo de todo: investigo, escribo, produzco, reviso, programo en YouTube y te aviso al celular por cada video.', ...grid(FABRICA, '#d97757', 3)),
      section('🇺🇸 VIDEOS EN INGLÉS', '#58a6ff', 'Hechos desde cero en inglés (guion, voces, subtítulos y título) para llegar al público de habla inglesa.', ...grid(FABRICA_EN, '#58a6ff', 3)),
      section('✨ MÁS IDEAS PARA PRODUCIR', '#7ee787', null, ...grid(EXTRA, '#7ee787')),
      section('MEJORAR EL VIDEO ACTUAL', '#a371f7', s.project ? `Para «${s.project}»` : 'Para el video en curso', ...grid(MEJORA.filter(a => a.id !== 'siguiente'), '#a371f7')),
      section('HACERLO CRECER', '#e3b341', 'Lo que más mueve las vistas: título, primeros 3 segundos y la versión en inglés.', ...grid(CRECER, '#e3b341')),
      section('PUBLICAR', '#ff4f7b', null,
        <Box key="pub" flexDirection="row" gap={1}>
          {PUBLICA.map(a => <Button key={`ask-${a.id}`} label={isSent(a.id) ? 'Enviado a Claude ✓' : a.label} onPress={() => askClaude($, a.id, s.slug, s.project)} />)}
          <Button key="download" label={dlState?.busy ? 'Copiando…' : '⬇  Descargar video'} onPress={() => downloadVideo($, s.slug)} />
        </Box>,
        dlState && Date.now() - dlState.at < 120000 ? <Text key="dl" wrap="wrap" color={dlState.text.startsWith('✓') ? '#3fb950' : undefined}>{dlState.text}</Text> : null,
        (() => { const y = bestSlot('youtube', s.slug); return <Text key="yt" wrap="wrap">{y.booked ? `▶ YouTube: este video ya está programado para ${y.text}.` : `▶ YouTube: se programará ${y.text}.`}</Text> })(),
        ttTip && Date.now() - ttTip.at < 6 * 3600e3
          ? <Box key="tt" flexDirection="column" padding={1} borderStyle="round" borderColor="#25f4ee">
            <Text bold color="#25f4ee">♪ TikTok · mejor hora para publicar</Text>
            <Text bold>{`Publícalo ${ttTip.text}`}</Text>
            <Text dimColor wrap="wrap">En tu navegador normal: tiktok.com/tiktokstudio/upload → sube el video de Descargas\JCMR Tales → pega el texto → activa «Contenido generado por IA» → Programar → esa hora.</Text>
          </Box>
          : (() => { const k = bestSlot('tiktok', s.slug); return <Text key="tk" dimColor wrap="wrap">{k.booked ? `♪ TikTok: anotado para ${k.text}.` : `♪ TikTok: mejor hora libre ${k.text}.`}</Text> })(),
      ),
      sentNote,
    ]

    // ---------------- INVESTIGAR
    const investigar = [
      section('🧭 NICHOS Y TENDENCIAS', '#39c5cf', 'Qué temas tienen muchas vistas y poca competencia ahora mismo. Todo con datos reales de YouTube; lo que encuentre queda en isla/guias y en el repositorio.', ...grid(INVESTIGA, '#39c5cf')),
      section('🚀 VIRALIDAD', '#f778ba', 'Lo que decide si un Short despega: gancho, título, duración, hora y lo que pide la gente.', ...grid(VIRAL, '#f778ba')),
      sentNote,
      section('ÚLTIMAS GUÍAS GUARDADAS', '#8b949e', null,
        GUIAS.length
          ? <Code key="guias" source={GUIAS.map(g => `${new Date(g.at).toLocaleDateString('es-CO', { day: '2-digit', month: 'short' })}  ${g.name}`).join('\n')} language="text" />
          : <Text key="noguias" dimColor>Todavía no hay guías.</Text>,
      ),
    ]

    // ---------------- CANAL
    const lista = CANAL.lista ?? []
    const pub = lista.filter(v => v.publico)
    const top = [...pub].sort((a, b) => b.vistas - a.vistas).slice(0, 5)
    const recientes = pub.slice(0, 6)
    const prog = lista.filter(v => !v.publico && v.sale && Date.parse(v.sale) > Date.now()).sort((a, b) => Date.parse(a.sale!) - Date.parse(b.sale!))
    const dSubs = CANAL.antes && CANAL.subs !== undefined ? CANAL.subs - CANAL.antes.subs : undefined
    const mediana = (() => { const v = pub.slice(0, 10).map(x => x.vistas).sort((a, b) => a - b); return v.length ? v[Math.floor(v.length / 2)]! : 0 })()
    const canal = [
      <Box key="k1" flexDirection="row" gap={1}>
        {kpi('SUSCRIPTORES', big(CANAL.subs), dSubs !== undefined ? `${dSubs >= 0 ? '+' : ''}${dSubs} desde ${ago(CANAL.antes!.at)}` : undefined, '#ff4f7b')}
        {kpi('VISTAS TOTALES', big(CANAL.vistas), `${pub.length} videos publicados`)}
      </Box>,
      <Box key="k2" flexDirection="row" gap={1}>
        {kpi('TÍPICO (ÚLTIMOS 10)', big(mediana), 'vistas del video del medio')}
        {kpi('PROGRAMADOS', String(prog.length), prog[0]?.sale ? `el próximo sale ${whenText(Date.parse(prog[0].sale))}` : 'ninguno')}
      </Box>,
      section('📊 VISTAS DE LOS ÚLTIMOS 12 VIDEOS', '#58a6ff', 'En dorado, el más visto.', Svg ? <Svg key="bars" source={barsSvg(pub)} alt={pub.slice(0, 12).map(v => `${short(v.titulo, 30)}: ${big(v.vistas)}`).join('; ')} /> : null),
      section('🎯 METAS DEL CANAL', '#3fb950', 'Para ganar dinero con Shorts YouTube pide 1.000 suscriptores y 10 millones de vistas en 90 días (aquí se cuentan las vistas totales).',
        <Progress key="m1" label="Suscriptores" value={Math.min(1000, CANAL.subs ?? 0)} max={1000} color="#3fb950" valueText={`${big(CANAL.subs ?? 0)} de 1.000`} />,
        <Progress key="m2" label="Vistas" value={Math.min(10e6, CANAL.vistas ?? 0)} max={10e6} color="#3fb950" valueText={`${big(CANAL.vistas ?? 0)} de 10 M`} />,
      ),
      section('🗓 PRÓXIMOS 7 DÍAS', '#ff4f7b', 'Rosado: YouTube · celeste: TikTok.', Svg ? <Svg key="week" source={weekSvg([...prog.map(v => ({ at: Date.parse(v.sale!) })), ...upcoming('tiktok').map(e => ({ at: Date.parse(e.at), tiktok: true }))])} alt={`${prog.length} videos programados`} /> : null),
      section('🏆 LOS MÁS VISTOS', '#e3b341', null,
        ...top.map(v => <Progress key={`top-${v.id}`} label={short(v.titulo)} value={v.vistas} max={Math.max(1, top[0]!.vistas)} color="#e3b341" valueText={big(v.vistas)} />),
      ),
      section('🕒 ÚLTIMOS PUBLICADOS', '#58a6ff', 'Vistas por hora desde la lectura anterior: dice cuál está despegando.',
        ...recientes.map(v => (
          <Box key={`rec-${v.id}`} flexDirection="row" gap={1} justifyContent="space-between">
            <Text wrap="truncate">{short(v.titulo, 40)}</Text>
            <Text bold color={v.porHora && v.porHora >= 500 ? '#3fb950' : undefined}>{`${big(v.vistas)}${v.porHora !== undefined ? `  ·  ${v.porHora >= 0 ? '+' : ''}${big(v.porHora)}/h` : ''}`}</Text>
          </Box>
        )),
      ),
      section('📅 PROGRAMADOS EN YOUTUBE', '#ff4f7b', null,
        ...(prog.length ? prog.map(v => <Text key={`pr-${v.id}`} wrap="wrap">{`${whenText(Date.parse(v.sale!))} · ${short(v.titulo, 50)}`}</Text>) : [<Text key="nopr" dimColor>Nada programado.</Text>]),
      ),
      <Box key="cbtn" flexDirection="row" gap={1} alignItems="center">
        <Button key="canal-refresh" label={canalBusy ? 'Leyendo YouTube…' : '🔄  Actualizar ahora'} onPress={() => refreshCanal($)} />
        <Button key="ask-analizar2" label={isSent('analizar') ? 'Enviado a Claude ✓' : '📈  Analizar mis videos'} onPress={() => askClaude($, 'analizar', s.slug, s.project)} />
      </Box>,
      <Text key="cmsg" dimColor wrap="wrap">{canalMsg || `Cifras de YouTube ${ago(CANAL.at)} · se actualizan solas cada 10 min.`}</Text>,
    ]

    // ---------------- OFICINA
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
            {st.work.length ? st.work.map((w, i) => <Text key={`w-${i}`} wrap="wrap">{`• ${w}`}</Text>) : <Text dimColor>{`• ${dk.task}`}</Text>}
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
    const oficina = [
      <Box key="o1" flexDirection="row" gap={1}>
        {kpi('TRANSCURRIDO', dur(s.elapsedSec))}
        {kpi('FOTOGRAMAS HD', frames?.max ? `${nf(frames.value ?? 0)} / ${nf(frames.max)}` : '—', frames?.current ? `renderizando el ${nf(frames.current)}` : undefined)}
      </Box>,
      <Box key="o2" flexDirection="row" gap={1}>
        {kpi('VELOCIDAD', frames?.rate ? `${frames.rate} / min` : '—', frames?.rate ? `${(60 / frames.rate).toFixed(1)} s por fotograma` : 'se mide en vivo')}
        {kpi('ETAPA', cur ? `${all.indexOf(cur) + 1} de ${all.length}` : `${done} de ${all.length}`, cur?.name)}
      </Box>,
      <Text key="o3" dimColor bold>OFICINA · pulsa un agente para ver su ficha</Text>,
      Svg ? <Svg key="o4" source={directorSvg(all, !!cur && !s.paused, focus === 'director', say)} alt={say} /> : null,
      <Button key="pick-director" label={`${focus === 'director' ? '◉' : '○'}  Director · Claude Code`} onPress={() => update($, sel, () => 'director')} />,
      ...rows.map((row, ri) => (
        <Box key={`desk-row-${ri}`} flexDirection="row" gap={1}>
          {row.map((d, i) => {
            const st = all.find(x => x.id === d.id)
            return (
              <Box key={`desk-${d.id}`} flexDirection="column" gap={1} flexGrow={1}>
                {Svg ? <Svg source={deskSvg(d, st, focus === d.id, i + d.id.length)} alt={`${d.role}: ${st ? STATUS_TXT[st.status] : ''}`} /> : null}
                <Button key={`pick-${d.id}`} label={`${focus === d.id ? '◉' : '○'}  ${d.role}`} onPress={() => update($, sel, () => d.id)} />
              </Box>
            )
          })}
        </Box>
      )),
      <Text key="o5" dimColor bold>FICHA DEL AGENTE</Text>,
      detail,
    ]

    const body = cur_tab === 'investigar' ? investigar : cur_tab === 'canal' ? canal : cur_tab === 'oficina' ? oficina : produccion
    return (
      <Box flexDirection="column" padding={1} gap={1}>
        {header}
        {tabs}
        {body}
        <Text dimColor>{`${s.slug ? s.slug + '  ·  ' : ''}actualizado ${s.updated}`}</Text>
      </Box>
    )
  })
}
