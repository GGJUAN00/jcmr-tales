// Conexión del estudio con YouTube (YouTube Data API v3, credenciales propias del usuario).
//
//   node isla/tools/youtube.mjs auth              abre el navegador para autorizar el canal (una sola vez)
//   node isla/tools/youtube.mjs whoami            muestra el canal conectado
//   node isla/tools/youtube.mjs hora [plataforma] la mejor hora libre (no cruza con videos ya programados)
//   node isla/tools/youtube.mjs reservar tiktok <slug> [auto|ISO] [título]   anota un video en isla/calendario.json
//   node isla/tools/youtube.mjs calendario        lista lo programado en YouTube y TikTok
//   node isla/tools/youtube.mjs subir <proyecto>  sube out/<slug>.mp4 y lo programa con <proyecto>/publicar.json
//   node isla/tools/youtube.mjs estado <videoId>  estado de procesamiento y publicación
//
// Secretos fuera del proyecto, en %USERPROFILE%\.jcmr\ :
//   client_secret.json  (el que descargas de Google Cloud: cliente OAuth "App de escritorio")
//   youtube_token.json  (lo escribe `auth`; nunca se imprime)
import fs from "node:fs";
import path from "node:path";
import http from "node:http";
import crypto from "node:crypto";
import { execFile } from "node:child_process";

const HOME = process.env.USERPROFILE || process.env.HOME;
const DIR = path.join(HOME, ".jcmr");
const SECRET = path.join(DIR, "client_secret.json");
const TOKEN = path.join(DIR, "youtube_token.json");
const SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.force-ssl", "https://www.googleapis.com/auth/youtube.readonly", "https://www.googleapis.com/auth/yt-analytics.readonly"];
const studio = path.resolve(path.dirname(new URL(import.meta.url).pathname.replace(/^\/(\w:)/, "$1")), "..", "..");

const log = (m) => console.log(`[youtube] ${m}`);
const prog = (...a) => new Promise((r) => execFile("node", [path.join(studio, "isla", "tools", "progreso.mjs"), ...a], { cwd: studio }, () => r()));

function client() {
  if (!fs.existsSync(SECRET)) throw new Error(`Falta ${SECRET}. Descárgalo de Google Cloud (cliente OAuth de escritorio).`);
  const j = JSON.parse(fs.readFileSync(SECRET, "utf8"));
  const c = j.installed || j.web;
  if (!c?.client_id) throw new Error("client_secret.json no tiene client_id");
  return c;
}

async function tokenRequest(params) {
  const res = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams(params),
  });
  const j = await res.json();
  if (!res.ok) throw new Error(`Google rechazó el token: ${j.error} ${j.error_description ?? ""}`);
  return j;
}

async function accessToken() {
  if (!fs.existsSync(TOKEN)) throw new Error("El canal no está conectado: ejecuta `node isla/tools/youtube.mjs auth`.");
  const t = JSON.parse(fs.readFileSync(TOKEN, "utf8"));
  if (t.access_token && t.expires_at > Date.now() + 60000) return t.access_token;
  const c = client();
  const n = await tokenRequest({ client_id: c.client_id, client_secret: c.client_secret, refresh_token: t.refresh_token, grant_type: "refresh_token" });
  t.access_token = n.access_token;
  t.expires_at = Date.now() + n.expires_in * 1000;
  fs.writeFileSync(TOKEN, JSON.stringify(t));
  return t.access_token;
}

export async function api(url, opts = {}) {
  const res = await fetch(url, { ...opts, headers: { Authorization: `Bearer ${await accessToken()}`, ...(opts.headers ?? {}) } });
  if (!res.ok) throw new Error(`YouTube ${res.status}: ${(await res.text()).slice(0, 500)}`);
  return res;
}

// ---------------------------------------------------------------- autorización (una vez)
async function auth() {
  const c = client();
  fs.mkdirSync(DIR, { recursive: true });
  const verifier = crypto.randomBytes(48).toString("base64url");
  const challenge = crypto.createHash("sha256").update(verifier).digest("base64url");
  const state = crypto.randomBytes(16).toString("hex");
  const server = http.createServer();
  await new Promise((r) => server.listen(0, "127.0.0.1", r));
  const redirect = `http://127.0.0.1:${server.address().port}`;
  const url = "https://accounts.google.com/o/oauth2/v2/auth?" + new URLSearchParams({
    client_id: c.client_id, redirect_uri: redirect, response_type: "code", scope: SCOPES.join(" "),
    access_type: "offline", prompt: "consent", code_challenge: challenge, code_challenge_method: "S256", state,
  });
  log("Abriendo el navegador para que autorices el canal…");
  execFile("cmd", ["/c", "start", "", url.replace(/&/g, "^&")]);
  log("Si no se abrió solo, copia esta dirección en el navegador:\n" + url);
  const code = await new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error("No llegó la autorización en 30 minutos")), 1800000);
    server.on("request", (req, res) => {
      const q = new URL(req.url, redirect).searchParams;
      if (!q.get("code") && !q.get("error")) return res.end();
      res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
      const ok = q.get("state") === state && q.get("code");
      res.end(ok ? "<h2>Listo: el estudio quedó conectado a YouTube. Ya puedes cerrar esta pestaña.</h2>" : "<h2>No se autorizó.</h2>");
      clearTimeout(timer);
      ok ? resolve(q.get("code")) : reject(new Error(q.get("error") || "estado inválido"));
    });
  });
  server.close();
  const t = await tokenRequest({ client_id: c.client_id, client_secret: c.client_secret, code, code_verifier: verifier, redirect_uri: redirect, grant_type: "authorization_code" });
  if (!t.refresh_token) throw new Error("Google no entregó refresh_token; vuelve a ejecutar auth");
  fs.writeFileSync(TOKEN, JSON.stringify({ refresh_token: t.refresh_token, access_token: t.access_token, expires_at: Date.now() + t.expires_in * 1000 }));
  await whoami();
}

async function whoami() {
  const j = await (await api("https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true")).json();
  const ch = j.items?.[0];
  if (!ch) throw new Error("La cuenta autorizada no tiene canal");
  log(`Conectado al canal «${ch.snippet.title}» (${ch.snippet.customUrl ?? ch.id})`);
  return ch;
}

// ---------------------------------------------------------------- mejor hora, sin cruzar videos
// Audiencia hispanohablante de todos los países, en hora de Bogotá (UTC-5, sin horario de verano).
// Cada día tiene franjas en orden de preferencia. Se elige la primera franja libre empezando HOY:
//   · al menos GAP_H horas lejos de cualquier otro video de la MISMA plataforma (programado o publicado)
//   · como mucho MAX_DIA videos por día en esa plataforma
//   · con margen para procesar (YouTube 2 h, TikTok 30 min)
// Los videos programados se guardan en isla/calendario.json (lo lee también el panel /estudio).
export const SLOTS = {
  youtube: { weekday: [7, 15, 21], weekend: [7, 15, 21], leadH: 2 }, // horas fijas 7/15/21 desde el 1-ene-2027 (isla/guias/titulos-horas-enganche-1ene.md)
  tiktok: { weekday: [19, 21, 13], weekend: [12, 19, 16], leadH: 0.5 },
};
export const GAP_H = 4;
export const MAX_DIA = 3;
const CAL = path.join(studio, "isla", "calendario.json");

export function loadCal() {
  let cal = { youtube: [], tiktok: [] };
  try { cal = { ...cal, ...JSON.parse(fs.readFileSync(CAL, "utf8").replace(/^\uFEFF/, "")) }; } catch {}
  // lo que ya se subió a YouTube cuenta aunque no esté anotado
  const pdir = path.join(studio, "isla", "projects");
  for (const slug of fs.existsSync(pdir) ? fs.readdirSync(pdir) : []) {
    try {
      const m = JSON.parse(fs.readFileSync(path.join(pdir, slug, "publicar.json"), "utf8").replace(/^\uFEFF/, ""));
      if (m.programadoPara && !cal.youtube.some((e) => e.slug === slug))
        cal.youtube.push({ slug, at: m.programadoPara, titulo: m.title, url: m.url });
    } catch {}
  }
  return cal;
}
export function saveCal(cal) {
  for (const k of ["youtube", "tiktok"]) cal[k].sort((x, y) => x.at.localeCompare(y.at));
  fs.writeFileSync(CAL, JSON.stringify(cal, null, 1));
}
const bogDay = (ms) => new Date(ms - 5 * 3600e3).toISOString().slice(0, 10);

/** Por qué una hora no sirve (o null si está libre). */
export function conflict(platform, at, cal, exceptSlug) {
  const t = at.getTime();
  const others = (cal[platform] || []).filter((e) => e.slug !== exceptSlug);
  const near = others.find((e) => Math.abs(new Date(e.at).getTime() - t) < GAP_H * 3600e3);
  if (near) return `queda a menos de ${GAP_H} h de «${near.titulo || near.slug}» (${fmt(new Date(near.at))})`;
  if (others.filter((e) => bogDay(new Date(e.at).getTime()) === bogDay(t)).length >= MAX_DIA) return `ese día ya hay ${MAX_DIA} videos`;
  return null;
}

export function bestTime(platform = "youtube", now = new Date(), cal = loadCal(), exceptSlug) {
  const s = SLOTS[platform];
  const bog = new Date(now.getTime() - 5 * 3600e3);
  for (let d = 0; d < 21; d++) {
    const local = new Date(Date.UTC(bog.getUTCFullYear(), bog.getUTCMonth(), bog.getUTCDate() + d));
    const wd = local.getUTCDay();
    for (const h of wd === 0 || wd === 6 ? s.weekend : s.weekday) {
      const at = new Date(local.getTime() + (h + 5) * 3600e3);
      if (at.getTime() - now.getTime() < s.leadH * 3600e3) continue;
      if (conflict(platform, at, cal, exceptSlug)) continue;
      return at;
    }
  }
  throw new Error("sin franja libre en 3 semanas");
}

function reservar(platform, slug, when, titulo, url) {
  const cal = loadCal();
  cal[platform] = (cal[platform] || []).filter((e) => e.slug !== slug);
  cal[platform].push({ slug, at: when.toISOString(), titulo, ...(url ? { url } : {}) });
  saveCal(cal);
}
const fmt = (d) => d.toLocaleString("es-CO", { timeZone: "America/Bogota", weekday: "long", day: "numeric", month: "long", hour: "numeric", minute: "2-digit" });

// ---------------------------------------------------------------- subir y programar
async function upload(projArg) {
  const proj = path.resolve(projArg);
  const slug = path.basename(proj);
  const metaFile = path.join(proj, "publicar.json");
  const meta = JSON.parse(fs.readFileSync(metaFile, "utf8"));
  const file = path.join(studio, "out", `${slug}.mp4`);
  if (!fs.existsSync(file)) throw new Error(`No existe ${file}`);
  if (!meta.aprobado) throw new Error("publicar.json no está aprobado (\"aprobado\": true) — revísalo antes de subir");
  if (meta.videoId) throw new Error(`Este video ya se subió: https://youtu.be/${meta.videoId}`);
  const cal = loadCal();
  const when = meta.publishAt && meta.publishAt !== "auto" ? new Date(meta.publishAt) : bestTime("youtube", new Date(), cal, slug);
  const why = conflict("youtube", when, cal, slug);
  if (why) throw new Error(`La hora ${fmt(when)} ${why}. Libre más cercana: ${fmt(bestTime("youtube", new Date(), cal, slug))} — usa "publishAt": "auto"`);
  if (when.getTime() - Date.now() < 2 * 3600e3) throw new Error("La hora programada debe estar al menos 2 horas en el futuro");
  await whoami();
  for (const t of [meta.title, meta.en?.title]) if (t && [...t].length > 100 || t && t.length > 100) throw new Error(`El título tiene ${t.length} caracteres y YouTube admite 100: ${t}`);
  const body = {
    snippet: { title: meta.title, description: meta.description, tags: meta.tags ?? [], categoryId: String(meta.categoryId ?? 1), defaultLanguage: meta.lang ?? "es", defaultAudioLanguage: meta.lang ?? "es" },
    status: { privacyStatus: "private", publishAt: when.toISOString(), selfDeclaredMadeForKids: !!meta.madeForKids, containsSyntheticMedia: !!meta.syntheticMedia, embeddable: true },
    ...(meta.en ? { localizations: { es: { title: meta.title, description: meta.description }, en: { title: meta.en.title, description: meta.en.description } } } : {}),
  };
  const size = fs.statSync(file).size;
  await prog("log", "montaje", `Subiendo a YouTube (${(size / 1e6).toFixed(0)} MB), programado para ${fmt(when)}`);
  const init = await api("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status" + (meta.en ? ",localizations" : ""), {
    method: "POST",
    headers: { "Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Length": String(size), "X-Upload-Content-Type": "video/mp4" },
    body: JSON.stringify(body),
  });
  const session = init.headers.get("location");
  const CH = 8 * 1024 * 1024;
  const fd = fs.openSync(file, "r");
  let sent = 0, result = null, lastPct = -10;
  while (sent < size) {
    const n = Math.min(CH, size - sent);
    const buf = Buffer.alloc(n);
    fs.readSync(fd, buf, 0, n, sent);
    let res;
    for (let tries = 0; ; tries++) {
      try {
        res = await fetch(session, { method: "PUT", headers: { Authorization: `Bearer ${await accessToken()}`, "Content-Length": String(n), "Content-Range": `bytes ${sent}-${sent + n - 1}/${size}` }, body: buf });
        if (res.status >= 500 && tries < 5) throw new Error(`servidor ${res.status}`);
        break;
      } catch (e) {
        if (tries >= 5) throw e;
        log(`reintento (${e.message})`);
        await new Promise((r) => setTimeout(r, 2000 * (tries + 1)));
      }
    }
    if (res.status === 308) {
      const r = res.headers.get("range");
      sent = r ? +r.split("-")[1] + 1 : sent + n;
    } else if (res.ok) {
      result = await res.json();
      sent = size;
    } else {
      throw new Error(`YouTube ${res.status}: ${(await res.text()).slice(0, 400)}`);
    }
    const pct = Math.floor((sent / size) * 100);
    if (pct - lastPct >= 10) { log(`subido ${pct} %`); lastPct = pct; }
  }
  fs.closeSync(fd);
  meta.videoId = result.id;
  meta.url = `https://youtu.be/${result.id}`;
  meta.programadoPara = when.toISOString();
  meta.subidoEl = new Date().toISOString();
  fs.writeFileSync(metaFile, JSON.stringify(meta, null, 1));
  reservar("youtube", slug, when, meta.title, meta.url);
  log(`Listo: ${meta.url} · se publica ${fmt(when)} (hora de Bogotá)`);
  await prog("log", "montaje", `En YouTube: ${meta.url} · se publica ${fmt(when)}`);
}

async function stats() {
  const ch = await (await api("https://www.googleapis.com/youtube/v3/channels?part=contentDetails,statistics&mine=true")).json();
  const c = ch.items[0]; const up = c.contentDetails.relatedPlaylists.uploads;
  console.log("CANAL", JSON.stringify(c.statistics));
  let ids = [], tok = "";
  do { const p = await (await api(`https://www.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults=50&playlistId=${up}${tok ? "&pageToken=" + tok : ""}`)).json(); ids.push(...p.items.map(i => i.contentDetails.videoId)); tok = p.nextPageToken; } while (tok);
  for (let i = 0; i < ids.length; i += 50) {
    const v = await (await api(`https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics,contentDetails,status&id=${ids.slice(i, i + 50).join(",")}`)).json();
    for (const x of v.items) console.log([x.snippet.publishedAt.slice(0,16), x.status.privacyStatus, x.contentDetails.duration, x.statistics.viewCount||0, x.statistics.likeCount||0, x.statistics.commentCount||0, x.id, x.snippet.title].join(" | "));
  }
}

// Retención real por video (YouTube Analytics): % medio visto y cuánta gente sigue en cada punto.
async function retencion(outFile) {
  const ch = await (await api("https://www.googleapis.com/youtube/v3/channels?part=contentDetails&mine=true")).json();
  const pl = ch.items[0].contentDetails.relatedPlaylists.uploads;
  const l = await (await api(`https://www.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults=50&playlistId=${pl}`)).json();
  const v = await (await api(`https://www.googleapis.com/youtube/v3/videos?part=snippet,contentDetails,status&id=${l.items.map((i) => i.contentDetails.videoId).join(",")}`)).json();
  const hoy = new Date().toISOString().slice(0, 10), base = "https://youtubeanalytics.googleapis.com/v2/reports?ids=channel==MINE&startDate=2026-12-17&endDate=" + hoy;
  const res = await Promise.all(v.items.filter((i) => i.status.privacyStatus === "public").map(async (i) => {
    const f = "&filters=video==" + i.id;
    try {
      const a = await (await api(base + f + "&metrics=views,engagedViews,averageViewDuration,averageViewPercentage,subscribersGained,shares")).json();
      const r = await (await api(base + f + "&dimensions=elapsedVideoTimeRatio&metrics=audienceWatchRatio")).json();
      const m = /PT(?:(\d+)M)?(?:(\d+)S)?/.exec(i.contentDetails.duration);
      return { id: i.id, t: i.snippet.title, s: (+m[1] || 0) * 60 + (+m[2] || 0), a: a.rows?.[0] ?? null, curva: r.rows ?? [] };
    } catch (e) { return { id: i.id, t: i.snippet.title, error: String(e.message).slice(0, 300) }; }
  }));
  if (outFile) fs.writeFileSync(outFile, JSON.stringify(res));
  for (const x of res) {
    if (x.error || !x.a) { log(`${x.t.slice(0, 40)} · ${x.error ?? "sin datos aún"}`); continue; }
    const en = (q) => { const c = x.curva.find((k) => k[0] >= q); return c ? Math.round(c[1] * 100) + "%" : "-"; };
    log(`${x.t.slice(0, 40)} | ${x.s}s | vistas ${x.a[0]} con interés ${x.a[1]} | media ${x.a[2]}s = ${Math.round(x.a[3])}% | a los 3 s ${en(3 / x.s)} · 25% ${en(.25)} · 50% ${en(.5)} · 75% ${en(.75)} · final ${en(.97)} | subs ${x.a[4]} comp ${x.a[5]}`);
  }
}

// De dónde llega la gente (todo el canal): fuente, país, edad y suscriptores.
async function audiencia() {
  const base = "https://youtubeanalytics.googleapis.com/v2/reports?ids=channel==MINE&startDate=2026-12-17&endDate=" + new Date().toISOString().slice(0, 10);
  const q = { fuente: "&dimensions=insightTrafficSourceType&metrics=views,engagedViews,averageViewPercentage&sort=-views", pais: "&dimensions=country&metrics=views,engagedViews,averageViewPercentage&sort=-views&maxResults=12", edad: "&dimensions=ageGroup,gender&metrics=viewerPercentage", suscritos: "&dimensions=subscribedStatus&metrics=views,engagedViews", dia: "&dimensions=day&metrics=views,engagedViews,likes,shares,comments,subscribersGained" };
  await Promise.all(Object.entries(q).map(async ([k, v]) => { try { const r = await (await api(base + v)).json(); console.log(k + ": " + (r.rows ?? []).map((x) => x.join("/")).join("  ")); } catch (e) { console.log(k + ": " + e.message.slice(0, 200)); } }));
}

async function estado(id) {
  const j = await (await api(`https://www.googleapis.com/youtube/v3/videos?part=status,processingDetails,snippet&id=${id}`)).json();
  const v = j.items?.[0];
  if (!v) throw new Error("No encontré ese video en el canal");
  log(`«${v.snippet.title}» · privacidad ${v.status.privacyStatus} · se publica ${v.status.publishAt ? fmt(new Date(v.status.publishAt)) : "—"} · procesamiento ${v.processingDetails?.processingStatus ?? "?"} · subida ${v.status.uploadStatus}`);
}

// Cambia solo la hora de salida de un video programado (sigue privado hasta esa hora).
// node isla/tools/youtube.mjs reprogramar <slug> <ISO>
async function reprogramar(slug, iso) {
  const pj = path.join(studio, "isla", "projects", slug, "publicar.json");
  const meta = JSON.parse(fs.readFileSync(pj, "utf8").replace(/^\uFEFF/, ""));
  const id = (meta.videoId || /youtu\.be\/([\w-]+)/.exec(meta.url || "")?.[1]);
  if (!id) throw new Error("sin videoId en " + pj);
  const when = new Date(iso);
  if (when.getTime() - Date.now() < 30 * 60e3) throw new Error("la hora nueva tiene que ser al menos 30 min en el futuro");
  const j = await (await api(`https://www.googleapis.com/youtube/v3/videos?part=status&id=${id}`)).json();
  const st = j.items?.[0]?.status;
  if (!st) throw new Error("no encontré el video " + id);
  if (st.privacyStatus !== "private" || !st.publishAt) throw new Error("ese video ya no está programado (está " + st.privacyStatus + ")");
  const body = { id, status: { privacyStatus: "private", publishAt: when.toISOString(), selfDeclaredMadeForKids: !!st.selfDeclaredMadeForKids, embeddable: st.embeddable ?? true, license: st.license, publicStatsViewable: st.publicStatsViewable ?? true, ...(st.containsSyntheticMedia !== undefined ? { containsSyntheticMedia: st.containsSyntheticMedia } : {}) } };
  const u = await (await api("https://www.googleapis.com/youtube/v3/videos?part=status", { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) })).json();
  if (!u.status?.publishAt) throw new Error("YouTube no aceptó el cambio: " + JSON.stringify(u).slice(0, 300));
  meta.programadoPara = u.status.publishAt; meta.publishAt = u.status.publishAt;
  fs.writeFileSync(pj, JSON.stringify(meta, null, 2));
  const cal = loadCal();
  const e = cal.youtube.find((x) => x.slug === slug);
  if (e) e.at = new Date(u.status.publishAt).toISOString(); else cal.youtube.push({ slug, at: new Date(u.status.publishAt).toISOString(), titulo: meta.title, url: meta.url });
  saveCal(cal);
  log(`«${meta.title}» ahora sale ${fmt(new Date(u.status.publishAt))}`);
}

// Cambia el título (español y, si hay, inglés) de un video ya subido, sin tocar lo demás.
// node isla/tools/youtube.mjs retitular <slug> "título es" ["título en"]
async function retitular(slug, es, en) {
  const pj = path.join(studio, "isla", "projects", slug, "publicar.json");
  const meta = JSON.parse(fs.readFileSync(pj, "utf8").replace(/^\uFEFF/, ""));
  const id = (meta.videoId || /youtu\.be\/([\w-]+)/.exec(meta.url || "")?.[1]);
  if (!id || !es) throw new Error("uso: retitular <slug> <título es> [título en]");
  const j = await (await api(`https://www.googleapis.com/youtube/v3/videos?part=snippet,localizations&id=${id}`)).json();
  const it = j.items?.[0]; if (!it) throw new Error("no encontré el video " + id);
  const sn = it.snippet, loc = it.localizations ?? null;
  const body = { id, snippet: { title: es, description: sn.description, tags: sn.tags ?? [], categoryId: sn.categoryId, defaultLanguage: sn.defaultLanguage, defaultAudioLanguage: sn.defaultAudioLanguage } };
  if (loc) { body.localizations = loc; const dl = sn.defaultLanguage || "es"; if (loc[dl]) loc[dl].title = es; if (en && loc.en && dl !== "en") loc.en.title = en; }
  const u = await (await api("https://www.googleapis.com/youtube/v3/videos?part=snippet" + (loc ? ",localizations" : ""), { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) })).json();
  if (u.snippet?.title !== es) throw new Error("YouTube no aceptó el título: " + JSON.stringify(u).slice(0, 300));
  meta.tituloAnterior ??= meta.title; meta.title = es; if (en && meta.en) meta.en.title = en;
  fs.writeFileSync(pj, JSON.stringify(meta, null, 2));
  const cal = loadCal(); const e = cal.youtube.find((x) => x.slug === slug); if (e) { e.titulo = es; saveCal(cal); }
  log(`${slug}: «${es}»` + (en && loc?.en ? ` · en: «${en}»` : ""));
}

// Medidor de mercado: node isla/tools/youtube.mjs mercado <consultas.json> <salida.json>
// consultas: [{nicho, q, lang, dias, order}] · cada búsqueda gasta 100 unidades de cuota (10.000 al día). Solo lectura.
async function mercado(qFile, outFile) {
  const qs = JSON.parse(fs.readFileSync(qFile, "utf8"));
  const db = fs.existsSync(outFile) ? JSON.parse(fs.readFileSync(outFile, "utf8")) : { hechas: [], videos: {}, canales: {} };
  const secs = (d) => { const m = /P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?/.exec(d) ?? []; return (+m[1] || 0) * 86400 + (+m[2] || 0) * 3600 + (+m[3] || 0) * 60 + (+m[4] || 0); };
  for (const x of qs) {
    const k = [x.nicho, x.q, x.lang, x.dias, x.order].join("|");
    if (db.hechas.includes(k)) continue;
    const u = new URL("https://www.googleapis.com/youtube/v3/search");
    const f = { part: "id", type: "video", videoDuration: "short", maxResults: 50, q: x.q, relevanceLanguage: x.lang, order: x.order ?? "viewCount", publishedAfter: new Date(Date.now() - x.dias * 864e5).toISOString() };
    if (x.hasta) f.publishedBefore = new Date(Date.now() - x.hasta * 864e5).toISOString();
    for (const [a, b] of Object.entries(f)) u.searchParams.set(a, b);
    let ids;
    try { ids = (await (await api(u)).json()).items.map((i) => i.id.videoId); }
    catch (e) { log("se detiene: " + e.message.slice(0, 200)); break; }
    if (ids.length) {
      const v = await (await api("https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics,contentDetails&id=" + ids.join(","))).json();
      for (const i of v.items) {
        const o = db.videos[i.id] ??= { nichos: [] };
        if (!o.nichos.includes(x.nicho + ":" + (x.order ?? "viewCount"))) o.nichos.push(x.nicho + ":" + (x.order ?? "viewCount"));
        Object.assign(o, { t: i.snippet.title, c: i.snippet.channelId, cn: i.snippet.channelTitle, f: i.snippet.publishedAt, s: secs(i.contentDetails.duration), v: +(i.statistics.viewCount ?? 0), l: +(i.statistics.likeCount ?? 0), k: +(i.statistics.commentCount ?? 0), lang: i.snippet.defaultAudioLanguage ?? i.snippet.defaultLanguage ?? "" });
      }
    }
    db.hechas.push(k); fs.writeFileSync(outFile, JSON.stringify(db));
  }
  const falta = [...new Set(Object.values(db.videos).map((v) => v.c))].filter((c) => !db.canales[c]);
  for (let i = 0; i < falta.length; i += 50) {
    const c = await (await api("https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics&id=" + falta.slice(i, i + 50).join(","))).json();
    for (const y of c.items ?? []) db.canales[y.id] = { n: y.snippet.title, h: y.snippet.customUrl, f: y.snippet.publishedAt, pais: y.snippet.country ?? "", subs: +(y.statistics.subscriberCount ?? 0), vis: +(y.statistics.viewCount ?? 0), n_v: +(y.statistics.videoCount ?? 0) };
  }
  fs.writeFileSync(outFile, JSON.stringify(db));
  log(`${db.hechas.length} consultas · ${Object.keys(db.videos).length} videos · ${Object.keys(db.canales).length} canales → ${outFile}`);
}

// Historia de canales: node isla/tools/youtube.mjs canales <ids separados por coma> <salida.json> (1 unidad por cada 50 videos)
async function canales(ids, outFile) {
  const out = await Promise.all(ids.split(",").map(async (c) => {
    if (c.startsWith("@")) { const h = await (await api("https://www.googleapis.com/youtube/v3/channels?part=id&forHandle=" + encodeURIComponent(c))).json(); c = h.items?.[0]?.id; if (!c) return { c: "UC", error: "no encontrado" }; }
    const vids = []; let tok = "";
    try {
      do {
        const p = await (await api("https://www.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults=50&playlistId=UU" + c.slice(2) + (tok ? "&pageToken=" + tok : ""))).json();
        const v = await (await api("https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics,contentDetails&id=" + p.items.map((i) => i.contentDetails.videoId).join(","))).json();
        for (const i of v.items) { const m = /T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$/.exec(i.contentDetails.duration.split("T")[1] ?? "") ?? []; vids.push({ id: i.id, t: i.snippet.title, f: i.snippet.publishedAt, s: (+m[1] || 0) * 3600 + (+m[2] || 0) * 60 + (+m[3] || 0), v: +(i.statistics.viewCount ?? 0), l: +(i.statistics.likeCount ?? 0), k: +(i.statistics.commentCount ?? 0), cat: i.snippet.categoryId, tags: (i.snippet.tags ?? []).slice(0, 15), d: (i.snippet.description ?? "").slice(0, 300), lang: i.snippet.defaultAudioLanguage ?? "" }); }
        tok = p.nextPageToken;
      } while (tok && vids.length < 200);
    } catch (e) { return { c, error: e.message.slice(0, 80) }; }
    return { c, vids: vids.sort((a, b) => a.f.localeCompare(b.f)) };
  }));
  fs.writeFileSync(outFile, JSON.stringify(out)); log(out.length + " canales → " + outFile);
}

const [cmd, arg] = process.argv.slice(2);
try {
  if (cmd === "auth") await auth();
  else if (cmd === "whoami") await whoami();
  else if (cmd === "hora") { const p = arg || "youtube"; const ex = process.argv[4]; const w = bestTime(p, new Date(), loadCal(), ex); log(`Mejor hora libre ${p}: ${fmt(w)} (Bogotá) = ${w.toISOString()} UTC`); }
  else if (cmd === "reservar") {
    // node isla/tools/youtube.mjs reservar tiktok <slug> [auto|ISO] ["título"]
    const [, , , , slug, iso = "auto", titulo] = process.argv;
    if (!["youtube", "tiktok"].includes(arg) || !slug) throw new Error("uso: reservar youtube|tiktok <slug> [auto|ISO] [título]");
    const cal = loadCal();
    const when = iso === "auto" ? bestTime(arg, new Date(), cal, slug) : new Date(iso);
    const why = conflict(arg, when, cal, slug);
    if (why) throw new Error(`${fmt(when)} ${why}. Libre más cercana: ${fmt(bestTime(arg, new Date(), cal, slug))}`);
    reservar(arg, slug, when, titulo || slug);
    log(`Reservado ${arg} · ${slug} · ${fmt(when)} (Bogotá) = ${when.toISOString()}`);
  }
  else if (cmd === "calendario") {
    const cal = loadCal(); saveCal(cal);
    for (const k of ["youtube", "tiktok"]) for (const e of cal[k]) log(`${k.padEnd(7)} ${fmt(new Date(e.at))} · ${e.titulo || e.slug}`);
  }
  else if (cmd === "borrar") {
    // borrar <videoId>: SOLO un video privado que aún no se publicó (para cambiar una versión programada). No se puede deshacer.
    const v = (await (await api("https://www.googleapis.com/youtube/v3/videos?part=status,snippet&id=" + arg)).json()).items?.[0];
    if (!v) throw new Error("No existe el video " + arg);
    if (v.status.privacyStatus !== "private") throw new Error("Solo se borran videos privados sin publicar; este está " + v.status.privacyStatus);
    await api("https://www.googleapis.com/youtube/v3/videos?id=" + arg, { method: "DELETE" });
    log(`Borrado: «${v.snippet.title}» (${arg})`);
  }
  else if (cmd === "subir") await upload(arg);
  else if (cmd === "estado") await estado(arg);
  else if (cmd === "reprogramar") await reprogramar(arg, process.argv[4]);
  else if (cmd === "retitular") await retitular(arg, process.argv[4], process.argv[5]);
  else if (cmd === "stats") await stats();
  else if (cmd === "audiencia") await audiencia();
  else if (cmd === "retencion") await retencion(arg);
  else if (cmd === "canales") await canales(arg, process.argv[4]);
  else if (cmd === "mercado") await mercado(arg, process.argv[4]);
  else if (/youtube\.mjs$/.test(process.argv[1] ?? "")) console.log("uso: auth | whoami | hora [youtube|tiktok] [slug] | reservar youtube|tiktok <slug> [auto|ISO] [título] | calendario | subir <proyecto> | estado <videoId>");
} catch (e) {
  console.error(`[youtube] ERROR: ${e.message}`);
  process.exit(1);
}
