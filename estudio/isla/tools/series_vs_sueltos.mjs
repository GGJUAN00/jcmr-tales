// ¿Rinden más los capítulos o los videos sueltos DENTRO del mismo canal? Barato en cuota (listas de subidas).
// node isla/tools/series_vs_sueltos.mjs a.json b.json …  (salidas de nichos_web)
import fs from 'node:fs';import {api} from './youtube.mjs';
const re=/\b(parte|cap[ií]tulo|cap\.?|episodio|ep\.?|part|episode)\s*#?\s*(\d+)|\bP\.?\s?(\d+)\b/i,C={},K={};
for(const f of process.argv.slice(2)){const d=JSON.parse(fs.readFileSync(f));Object.assign(K,d.canales);for(const v of Object.values(d.videos))if(v.t&&re.test(v.t)&&(d.canales[v.c]?.subs??1e9)<30000)C[v.c]=v.cn}
const ids=Object.keys(C).slice(0,60),med=a=>{a=[...a].sort((x,y)=>x-y);return a.length?a[a.length>>1]:0};
const J=async u=>(await(await api('https://www.googleapis.com/youtube/v3/'+u)).json()).items??[];
const R=(await Promise.all(ids.map(async c=>{try{const p=await J('playlistItems?part=contentDetails&maxResults=50&playlistId=UU'+c.slice(2));if(!p.length)return;
 const v=await J('videos?part=snippet,statistics&id='+p.map(x=>x.contentDetails.videoId).join(','));
 const g={p1:[],p2:[],s:[]};for(const x of v){if(Date.now()-new Date(x.snippet.publishedAt)<2*864e5)continue;const m=re.exec(x.snippet.title),n=m?+(m[2]??m[3]):0;g[!m?'s':n<=1?'p1':'p2'].push(+(x.statistics.viewCount??0))}
 return{canal:C[c].slice(0,24),subs:K[c].subs,cap1:med(g.p1),n1:g.p1.length,cap2mas:med(g.p2),n2:g.p2.length,sueltos:med(g.s),ns:g.s.length}}catch(e){}}))).filter(Boolean);
const A=R.filter(r=>r.n1+r.n2>=3&&r.ns>=3);console.table(A.sort((a,b)=>b.cap2mas-a.cap2mas).slice(0,25));
const rel=A.map(r=>med([...Array(r.n2?1:0).fill(r.cap2mas),...Array(r.n1?1:0).fill(r.cap1)])/(r.sueltos||1));
console.log('canales comparables',A.length,'| capítulos/sueltos (mediana)',med(rel).toFixed(2),'| gana el capítulo en',rel.filter(x=>x>1.2).length,'pierde en',rel.filter(x=>x<.8).length);
const B=R.filter(r=>r.n1&&r.n2);console.log('con parte 1 y siguientes',B.length,'| parte2+/parte1 (mediana)',med(B.map(r=>r.cap2mas/(r.cap1||1))).toFixed(2));
