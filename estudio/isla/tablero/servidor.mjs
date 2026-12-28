// Tablero de estadísticas del canal: node isla/tablero/servidor.mjs  →  http://localhost:4780
// Vistas, me gusta y suscriptores: YouTube Data API (cada minuto con el tablero abierto, cada 10 si nadie lo mira).
// Retención y audiencia: YouTube Analytics (cada hora; YouTube las publica con unos dos días de retraso).
import http from "node:http"; import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url";
import { api } from "../tools/youtube.mjs";
const AQUI = path.dirname(fileURLToPath(import.meta.url)), ISLA = path.join(AQUI, ".."), HIST = path.join(AQUI, "historial.jsonl"), PUERTO = 4780;
const D3 = "https://www.googleapis.com/youtube/v3/", H = 3600e3;
const J = async (u) => (await api(u)).json();
const leer = (f) => { try { return JSON.parse(fs.readFileSync(f, "utf8")); } catch { return null; } };
const hist = fs.existsSync(HIST) ? fs.readFileSync(HIST, "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l)) : [];
let vivo = null, lento = { ret: {}, aud: null, at: 0, error: null }, error = null, mirado = 0, lista = null, ultimo = 0, ocupado = false, ocupadoLento = false;

const dur = (d) => { const m = /PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?/.exec(d); return (+m[1] || 0) * 3600 + (+m[2] || 0) * 60 + (+m[3] || 0); };
const limpio = (t) => t.replace(/\s*#\S+/g, "").trim();

async function tick() {
  if (ocupado) return; ocupado = true; ultimo = Date.now();
  try {
    const ch = (await J(D3 + "channels?part=contentDetails,statistics&mine=true")).items[0];
    if (!lista || Date.now() - lista.at > 10 * 60e3) {
      const ids = []; let tok = "";
      do { const p = await J(`${D3}playlistItems?part=contentDetails&maxResults=50&playlistId=${ch.contentDetails.relatedPlaylists.uploads}${tok ? "&pageToken=" + tok : ""}`); ids.push(...p.items.map((i) => i.contentDetails.videoId)); tok = p.nextPageToken; } while (tok);
      lista = { at: Date.now(), ids };
    }
    const vs = [];
    for (let i = 0; i < lista.ids.length; i += 50) vs.push(...(await J(`${D3}videos?part=snippet,statistics,contentDetails,status&id=${lista.ids.slice(i, i + 50).join(",")}`)).items);
    vivo = { at: Date.now(), subs: +ch.statistics.subscriberCount,
      videos: vs.filter((x) => x.status.privacyStatus === "public").map((x) => ({ id: x.id, t: limpio(x.snippet.title), pub: Date.parse(x.snippet.publishedAt), s: dur(x.contentDetails.duration), v: +x.statistics.viewCount || 0, l: +x.statistics.likeCount || 0, c: +x.statistics.commentCount || 0 })).sort((a, b) => b.pub - a.pub),
      prox: vs.filter((x) => x.status.publishAt).map((x) => ({ id: x.id, t: limpio(x.snippet.title), at: Date.parse(x.status.publishAt) })).sort((a, b) => a.at - b.at) };
    const f = { at: vivo.at, subs: vivo.subs, v: Object.fromEntries(vivo.videos.map((x) => [x.id, x.v])) }, u = hist.at(-1);
    if (!u || JSON.stringify([u.subs, u.v]) !== JSON.stringify([f.subs, f.v]) || f.at - u.at > 10 * 60e3) { hist.push(f); fs.appendFileSync(HIST, JSON.stringify(f) + "\n"); }
    error = null;
  } catch (e) { error = String(e.message).slice(0, 200); }
  ocupado = false;
}

// Qué se dice en cada momento del video, para saber en qué frase se va la gente.
function frases() {
  const out = {}, dir = path.join(ISLA, "projects");
  for (const p of fs.readdirSync(dir)) {
    const pub = leer(path.join(dir, p, "publicar.json")), tl = leer(path.join(dir, p, "timeline.json"));
    if (pub?.videoId && tl?.groups) out[pub.videoId] = tl.groups.map((g) => [+((g.f0 ?? g.from ?? g.f) / 30).toFixed(2), String(g.t ?? "")]).filter((g) => g[0] >= 0);
  }
  return out;
}

async function tickLento() {
  if (ocupadoLento || !vivo) return; ocupadoLento = true;
  const base = "https://youtubeanalytics.googleapis.com/v2/reports?ids=channel==MINE&startDate=2026-12-17&endDate=" + new Date().toISOString().slice(0, 10);
  try {
    const ret = {}, fr = frases(), cola = [...vivo.videos];
    await Promise.all(Array.from({ length: 5 }, async () => { for (let x; (x = cola.shift());) {
      const f = "&filters=video==" + x.id;
      const a = (await J(base + f + "&metrics=views,engagedViews,averageViewDuration,averageViewPercentage,subscribersGained,shares")).rows?.[0];
      if (!a || !a[0]) continue;
      ret[x.id] = { v: a[0], quedan: a[1] / a[0], seg: a[2], pct: a[3], subs: a[4], comp: a[5], curva: (await J(base + f + "&dimensions=elapsedVideoTimeRatio&metrics=audienceWatchRatio")).rows ?? [], frases: fr[x.id] ?? [] };
    } }));
    const q = (s) => J(base + s).then((r) => r.rows ?? []);
    const [fuente, pais, edad, dia] = await Promise.all([q("&dimensions=insightTrafficSourceType&metrics=views&sort=-views"), q("&dimensions=country&metrics=views&sort=-views&maxResults=8"), q("&dimensions=ageGroup&metrics=viewerPercentage"), q("&dimensions=day&metrics=views&sort=day")]);
    lento = { ret, aud: { fuente, pais, edad }, hasta: dia.filter((d) => d[1] > 0).at(-1)?.[0] ?? null, at: Date.now(), error: null };
  } catch (e) { lento = { ...lento, at: Date.now(), error: String(e.message).slice(0, 200) }; }
  ocupadoLento = false;
}

const med = (a) => { a = [...a].sort((x, y) => x - y); const n = a.length; return n ? (n % 2 ? a[(n - 1) / 2] : (a[n / 2 - 1] + a[n / 2]) / 2) : 0; };
const num = (n) => Math.round(n).toLocaleString("es-CO");

// Vistas ganadas en la última hora: compara con la lectura más cercana a hace 60 min (vale entre 20 y 100 min).
function ritmo(id, v, ahora, pub) {
  if (ahora - pub < 20 * 60e3) return null;
  let m = null;
  for (const h of hist) { const e = ahora - h.at; if (h.v[id] == null || e < 20 * 60e3 || e > 100 * 60e3) continue; if (!m || Math.abs(e - H) < Math.abs(ahora - m.at - H)) m = h; }
  if (!m && ahora - pub < 100 * 60e3) m = { at: pub, v: { [id]: 0 } };
  return m ? { h: Math.max(0, (v - m.v[id]) / ((ahora - m.at) / H)), min: Math.round((ahora - m.at) / 60e3) } : null;
}

function datos() {
  if (!vivo) return { error, cargando: true };
  const ahora = vivo.at;
  const videos = vivo.videos.map((x, i) => {
    const r = ritmo(x.id, x.v, ahora, x.pub), g = r && x.v ? r.h / x.v : null, horas = (ahora - x.pub) / H;
    const estado = !r ? "midiendo" : horas < 3 ? "arrancando" : g >= .05 ? "fuerte" : g >= .01 ? "crece" : "quieto";
    const serie = [[0, 0]]; for (const h of hist) if (h.v[x.id] != null && h.at > x.pub) serie.push([+((h.at - x.pub) / H).toFixed(3), h.v[x.id]]);
    const R = lento.ret[x.id];
    return { ...x, horas, hora: r ? Math.round(r.h) : null, ventana: r?.min ?? null, estado, ranura: (vivo.videos.length - 1 - i) % 4, serie, pct: R?.pct ?? null, quedan: R?.quedan ?? null };
  });
  const horaTot = videos.some((x) => x.hora != null) ? videos.reduce((a, x) => a + (x.hora ?? 0), 0) : null, total = videos.reduce((a, x) => a + x.v, 0);
  const an = [], M = [...videos].filter((x) => x.hora).sort((a, b) => b.hora - a.hora)[0];
  if (M && horaTot) an.push(["Qué mueve el canal ahora", `«${M.t}» trae ${Math.round(M.hora / horaTot * 100)} % de las vistas de la última hora (${num(M.hora)} por hora).`]);
  const c = videos.filter((x) => x.s <= 45 && x.horas > 8), l = videos.filter((x) => x.s > 45 && x.horas > 8);
  if (c.length && l.length) an.push(["Cortos contra largos", `Tus videos de hasta 45 s tienen ${num(med(c.map((x) => x.v)))} vistas típicas (${c.length} ${c.length === 1 ? "video" : "videos"}); los más largos, ${num(med(l.map((x) => x.v)))} (${l.length}). Los cortos son también los de recuerdos de infancia, así que no se sabe cuánto pone cada cosa.`]);
  const lk = videos.filter((x) => x.v > 500).sort((a, b) => b.l / b.v - a.l / a.v);
  if (lk.length > 1) an.push(["Me gusta", `El que más gusta en proporción es «${lk[0].t}»: ${(lk[0].l / lk[0].v * 100).toFixed(1).replace(".", ",")} de cada 100 vistas. Lo típico en el canal es ${(med(lk.map((x) => x.l / x.v)) * 100).toFixed(1).replace(".", ",")}.`]);
  const R = Object.entries(lento.ret);
  if (R.length) { const q = med(R.map((r) => r[1].quedan)); an.push(["Cuántos se quedan", `En lo típico, ${Math.round(q * 100)} de cada 100 vistas son de gente que se quedó a ver; el resto deslizó. Datos de ${R.length} de ${videos.length} videos.`]); }
  const h0 = hist.find((h) => ahora - h.at <= 24 * H && h.subs != null);
  return { at: vivo.at, ahora: Date.now(), error, subs: vivo.subs, subsDesde: h0 && ahora - h0.at > 20 * 60e3 ? { n: vivo.subs - h0.subs, at: h0.at } : null, total, horaTot, videos, prox: vivo.prox, analisis: an, ret: lento.ret, aud: lento.aud, retHasta: lento.hasta ?? null, retAt: lento.at, retError: lento.error };
}

http.createServer((q, r) => {
  if (!/^(localhost|127\.0\.0\.1):4780$/.test(q.headers.host ?? "")) { r.writeHead(403).end(); return; }
  if (q.url === "/datos") { mirado = Date.now(); if (Date.now() - ultimo > 60e3) tick(); r.writeHead(200, { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" }).end(JSON.stringify(datos())); return; }
  if (q.url === "/") { r.writeHead(200, { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store" }).end(fs.readFileSync(path.join(AQUI, "index.html"))); return; }
  r.writeHead(404).end();
}).on("error", (e) => { console.log(e.code === "EADDRINUSE" ? "El tablero ya está abierto en http://localhost:4780" : e.message); process.exit(0); })
  .listen(PUERTO, "127.0.0.1", async () => {
    console.log(`Tablero en http://localhost:${PUERTO}`);
    await tick(); tickLento();
    setInterval(() => { const cada = Date.now() - mirado < 3 * 60e3 ? 60e3 : 10 * 60e3; if (Date.now() - ultimo >= cada - 1000) tick(); if (Date.now() - lento.at > H) tickLento(); }, 15e3);
  });
