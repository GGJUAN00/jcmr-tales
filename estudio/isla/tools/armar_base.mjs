// Tiempos, planos, carteles, efectos y música de un video corto.  armar(slug, {gap, tail, planos(a,w), carteles(s,D), amarillo, efectos(s,D,f), musica})
import fs from 'node:fs';
export function armar(slug, o) {
  const P = `isla/projects/${slug}/`, R = f => JSON.parse(fs.readFileSync(P + f, 'utf8'));
  const st = R('story.json'), r2 = x => +x.toFixed(2);
  let t = .02; const A = {}, E = {}, W = {};
  for (const l of st.lines) {
    if (l !== st.lines[0]) t += o.gap[l.id] ?? .1;
    l.at = r2(t); A[l.id] = l.at;
    const j = R(`audio/${l.id}.json`); let en = false;
    W[l.id] = j.words.filter(w => { if (w.w.startsWith('[')) en = true; const q = en; if (w.w.endsWith(']')) en = false; return !q }).map(w => ({ w: w.w, s: t + w.start }));
    t += j.duration; E[l.id] = r2(t);
  }
  const D = st.duration = r2(t + (o.tail ?? 1.2)), a = (id, d = 0) => r2(A[id] + d);
  const w = (id, p, d = 0, n = 0) => { const x = W[id].filter(q => q.w.replace(/[¡¿…]/g, '').startsWith(p))[n]; if (!x) throw Error(id + ' ' + p + ' ' + W[id].map(q => q.w)); return r2(x.s + d) };
  const S = o.planos(a, w).map((s, i, x) => [s[0], i + 1 < x.length ? x[i + 1][0] : D, s[1]]);
  for (const s of S) if (s[1] - s[0] < .45 || s[1] - s[0] > 2.6) console.log('ojo duración', s[2], r2(s[1] - s[0]));
  fs.writeFileSync(P + 'shots.json', JSON.stringify({ shots: S, at: A, end: E, duration: D }));
  const s = n => { const x = S.find(q => q[2] === n); if (!x) throw Error('plano ' + n); return x[0] };
  st.banners = o.carteles(s, D);
  st.caption_y = [{ from: 0, to: D, y: .74 }];
  st.yellow = o.amarillo;
  const f = (name, at, gain, x = {}) => ({ name, at: r2(Math.max(0, at)), gain, ...x });
  st.sfx = o.efectos(s, D, f);
  for (const x of st.sfx) if (!['wav', 'mp3'].some(e => fs.existsSync(`sfx/${x.name}.${e}`))) console.log('FALTA efecto', x.name);
  const M = o.musica;
  st.music = { gain: -16, duck: true, boost: 4, duckDb: -7, sections: M.map(([name, emocion, q], i) => ({ name, emocion, from: s(q), to: i + 1 < M.length ? s(M[i + 1][2]) : D })) };
  fs.writeFileSync(P + 'story.json', JSON.stringify(st, null, 1));
  console.log(slug, 'duración', D, 'planos', S.length, 'medio', r2(D / S.length));
  console.log(S.map(x => x[2] + ' ' + x[0]).join(' | '));
}
