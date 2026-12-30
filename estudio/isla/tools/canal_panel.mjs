// Guarda en isla/canal.json las cifras del canal para el panel del estudio.
// node isla/tools/canal_panel.mjs   (lo corre el panel cada 10 min y con el botón «Actualizar»)
import fs from "node:fs";
import { api } from "./youtube.mjs";
const OUT = new URL("../canal.json", import.meta.url);
let prev = {};
try { prev = JSON.parse(fs.readFileSync(OUT, "utf8")); } catch {}
const ch = await (await api("https://www.googleapis.com/youtube/v3/channels?part=contentDetails,statistics&mine=true")).json();
const c = ch.items[0], up = c.contentDetails.relatedPlaylists.uploads;
let ids = [], tok = "";
do {
  const p = await (await api(`https://www.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults=50&playlistId=${up}${tok ? "&pageToken=" + tok : ""}`)).json();
  ids.push(...p.items.map((i) => i.contentDetails.videoId)); tok = p.nextPageToken;
} while (tok);
const videos = [];
for (let i = 0; i < ids.length; i += 50) {
  const v = await (await api(`https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics,contentDetails,status&id=${ids.slice(i, i + 50).join(",")}`)).json();
  for (const x of v.items) {
    const m = /PT(?:(\d+)M)?(?:(\d+)S)?/.exec(x.contentDetails.duration) ?? [];
    const pub = x.status.privacyStatus === "public";
    videos.push({
      id: x.id, titulo: x.snippet.title, publico: pub,
      sale: pub ? x.snippet.publishedAt : (x.status.publishAt ?? null),
      seg: (+m[1] || 0) * 60 + (+m[2] || 0),
      vistas: +(x.statistics.viewCount || 0), likes: +(x.statistics.likeCount || 0), comentarios: +(x.statistics.commentCount || 0),
    });
  }
}
// Vistas por hora desde la lectura anterior (si hay una de hace al menos 5 min).
const antes = prev.at && Date.now() - Date.parse(prev.at) > 5 * 60e3 ? prev : prev.antes;
if (antes?.at) {
  const h = (Date.now() - Date.parse(antes.at)) / 3600e3;
  const prevList = Array.isArray(antes.lista) ? antes.lista : Array.isArray(antes.videos) ? antes.videos : [];
  const old = Object.fromEntries(prevList.map((v) => [v.id, v.vistas]));
  for (const v of videos) if (old[v.id] !== undefined && h > 0) v.porHora = Math.round((v.vistas - old[v.id]) / h);
}
const s = c.statistics;
const out = {
  at: new Date().toISOString(),
  subs: +s.subscriberCount, vistas: +s.viewCount, videos: videos.length,
  lista: videos.sort((a, b) => String(b.sale ?? "").localeCompare(String(a.sale ?? ""))),
  antes: antes ? { at: antes.at, subs: antes.subs, videos: (Array.isArray(antes.lista) ? antes.lista : Array.isArray(antes.videos) ? antes.videos : []).map((v) => ({ id: v.id, vistas: v.vistas })) } : undefined,
};
// la próxima lectura compara contra esta
out.antes = prev.at && Date.now() - Date.parse(prev.at) > 5 * 60e3 ? { at: prev.at, subs: prev.subs, videos: (prev.lista ?? []).map((v) => ({ id: v.id, vistas: v.vistas })) } : out.antes;
fs.writeFileSync(OUT, JSON.stringify(out, null, 1));
console.log(`OK: ${out.subs} suscriptores · ${out.vistas} vistas · ${out.videos} videos`);
