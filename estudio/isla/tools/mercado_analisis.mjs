// node isla/tools/mercado_analisis.mjs <mercado.json> — resume el mercado por nicho
import fs from "node:fs";
const d=JSON.parse(fs.readFileSync(process.argv[2]));const now=Date.now();
const V=Object.entries(d.videos).map(([id,v])=>({id,...v,ch:d.canales[v.c]||{subs:0,f:v.f,n_v:0},dias:Math.max(1,(now-new Date(v.f))/864e5)})).filter(v=>v.s<=182&&v.s>3);
const med=a=>{a=[...a].sort((x,y)=>x-y);return a.length?a[Math.floor(a.length/2)]:0};const p=(a,q)=>{a=[...a].sort((x,y)=>x-y);return a[Math.floor(a.length*q)]||0};
const K=n=>n>=1e6?(n/1e6).toFixed(1)+'M':n>=1e3?(n/1e3).toFixed(1)+'K':String(Math.round(n));
const N=[...new Set(V.flatMap(v=>v.nichos))];
console.log('NICHO | n | mediana v | p90 | max | dur med | like% | com/1000 | canales<10K subs con >100K');
for(const n of N.sort()){const a=V.filter(v=>v.nichos.includes(n));if(!a.length)continue;const sm=a.filter(v=>v.ch.subs<10000);
console.log([n,a.length,K(med(a.map(v=>v.v))),K(p(a.map(v=>v.v),.9)),K(Math.max(...a.map(v=>v.v))),med(a.map(v=>v.s)),(100*med(a.map(v=>v.l/(v.v||1)))).toFixed(1),(1000*med(a.map(v=>v.k/(v.v||1)))).toFixed(2),sm.filter(v=>v.v>1e5).length+'/'+sm.length].join(' | '))}
const dt=V.filter(v=>v.nichos.some(n=>n.endsWith(':date')));
console.log('\nMUESTRA SIN SESGO (por fecha) n='+dt.length+' por duración');
for(const [a,b] of [[4,20],[20,35],[35,46],[46,61],[61,90],[90,182]]){const x=dt.filter(v=>v.s>=a&&v.s<b);console.log(a+'-'+b,x.length,'mediana',K(med(x.map(v=>v.v))),'p90',K(p(x.map(v=>v.v),.9)),'>10K',Math.round(100*x.filter(v=>v.v>1e4).length/(x.length||1))+'%')}
const sm=dt.filter(v=>v.ch.subs<1000);console.log('canales <1000 subs: n',sm.length,'mediana',K(med(sm.map(v=>v.v))),'% >2000 vistas',Math.round(100*sm.filter(v=>v.v>2000).length/(sm.length||1)),'% >10K',Math.round(100*sm.filter(v=>v.v>1e4).length/(sm.length||1)));
console.log('\nDESPEGUES DE CANALES PEQUEÑOS (<20K subs, >150K vistas)');
for(const v of V.filter(v=>v.ch.subs<20000&&v.v>150000).sort((a,b)=>b.v-a.v).slice(0,45))console.log([K(v.v),v.s+'s','subs '+K(v.ch.subs),'canal '+v.ch.f?.slice(0,7),'vids '+v.ch.n_v,(100*v.l/v.v).toFixed(1)+'%',v.f.slice(5,10),v.lang,v.nichos[0].split(':')[0],v.id,v.cn,v.t.slice(0,90)].join(' | '));
