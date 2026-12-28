// Mide nichos con las páginas públicas de búsqueda (sin cuota) y videos.list (1 unidad por 50).
// node isla/tools/nichos_web.mjs <consultas.json: [[nicho, consulta, "es"|"en"]]> <salida.json>
import fs from 'node:fs';
import {api} from './youtube.mjs';
const [,,qf,out]=process.argv,Q=JSON.parse(fs.readFileSync(qf)),db=fs.existsSync(out)?JSON.parse(fs.readFileSync(out)):{hechas:[],videos:{},canales:{}};
const UA={'user-agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36',cookie:'SOCS=CAI'};
const T0=Date.now(),cola=[];for(const[n,q,l]of Q)for(const sp of['EgQIAxAJ','EgQIBBAJ'])cola.push([n,q,l,sp]);
async function uno([n,q,l,sp]){const k=[n,q,l,sp].join('|');if(db.hechas.includes(k))return;
 const r=await fetch(`https://www.youtube.com/results?search_query=${encodeURIComponent(q)}&sp=${sp}&hl=${l}&gl=${l==='es'?'MX':'US'}`,{headers:UA,signal:AbortSignal.timeout(20000)});
 const t=await r.text(),ids=[...new Set([...t.matchAll(/"videoId":"([\w-]{11})"/g)].map(m=>m[1]))];
 if(!ids.length){console.log('vacía',r.status,q);return}
 for(const i of ids){const o=db.videos[i]??={nichos:[]};if(!o.nichos.includes(n))o.nichos.push(n)}db.hechas.push(k)}
await Promise.all([0,1,2].map(async()=>{while(cola.length){const c=cola.shift();if(Date.now()-T0>55e3)break;try{await uno(c)}catch(e){c.r=(c.r??0)+1;if(c.r<3)cola.push(c);else console.log('fallo',c[1],e.cause?.code??e.message);await new Promise(r=>setTimeout(r,1500))}}}));
const pend=Object.keys(db.videos).filter(i=>db.videos[i].v===undefined);
const secs=d=>{const m=/PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?/.exec(d)??[];return(+m[1]||0)*3600+(+m[2]||0)*60+(+m[3]||0)};
for(let i=0;i<pend.length;i+=50){const j=await(await api('https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics,contentDetails&id='+pend.slice(i,i+50).join(','))).json();
 for(const v of j.items)Object.assign(db.videos[v.id],{t:v.snippet.title,c:v.snippet.channelId,cn:v.snippet.channelTitle,f:v.snippet.publishedAt,s:secs(v.contentDetails.duration),v:+(v.statistics.viewCount??0),l:+(v.statistics.likeCount??0),k:+(v.statistics.commentCount??0),lang:v.snippet.defaultAudioLanguage??''})}
const cs=[...new Set(Object.values(db.videos).map(v=>v.c).filter(c=>c&&!db.canales[c]))];
for(let i=0;i<cs.length;i+=50){const j=await(await api('https://www.googleapis.com/youtube/v3/channels?part=statistics,snippet&id='+cs.slice(i,i+50).join(','))).json();for(const c of j.items??[])db.canales[c.id]={n:c.snippet.title,subs:+(c.statistics.subscriberCount??0),vids:+(c.statistics.videoCount??0),vistas:+(c.statistics.viewCount??0)}}
fs.writeFileSync(out,JSON.stringify(db));
const med=a=>{a=[...a].sort((x,y)=>x-y);return a.length?a[a.length>>1]:0},g={},lim=Date.now()-31*864e5;
for(const[id,v]of Object.entries(db.videos)){if(!v.t||v.s>182||+new Date(v.f)<lim)continue;for(const n of v.nichos)(g[n]??=[]).push({id,...v,subs:db.canales[v.c]?.subs??0})}
const R=Object.entries(g).map(([n,V])=>{const P=V.filter(v=>v.subs<5000),C={};for(const v of P)(C[v.c]??=[]).push(v.v);return{nicho:n,n:V.length,canales:new Set(V.map(v=>v.c)).size,mediana:med(V.map(v=>v.v)),peq:P.length,medPeq:med(P.map(v=>v.v)),medCanalPeq:med(Object.values(C).map(med)),'>10K%':Math.round(100*P.filter(v=>v.v>1e4).length/(P.length||1)),'>100K%':Math.round(100*P.filter(v=>v.v>1e5).length/(P.length||1)),max:Math.max(...V.map(v=>v.v))}}).sort((a,b)=>b.medCanalPeq-a.medCanalPeq);
if(cola.length)console.log('faltaron',cola.length,'consultas: repetir el comando');console.table(R);
