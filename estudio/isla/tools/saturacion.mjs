// Demanda contra saturación: node isla/tools/saturacion.mjs <salida de "mercado" con order=date y hasta=5>
import fs from 'node:fs';const d=JSON.parse(fs.readFileSync(process.argv[2]));const med=a=>{a=[...a].sort((x,y)=>x-y);return a.length?a[a.length>>1]:0};
const es=t=>/[áéíóúñ¿¡]|\b(el|la|los|las|mi|que|de|en|un|una|con|por|si)\b/i.test(t);
const g={};for(const[id,v]of Object.entries(d.videos)){if(v.s>182||!es(v.t))continue;for(const k of v.nichos){(g[k.replace(/:date$/,'')]??=[]).push({id,...v,subs:d.canales[v.c]?.subs??0})}}
const R=Object.entries(g).map(([n,V])=>{const t=V.map(v=>+new Date(v.f)),dias=Math.max(.05,(Math.max(...t)-Math.min(...t))/864e5),P=V.filter(v=>v.subs<10000);
return{nicho:n,n:V.length,canales:new Set(V.map(v=>v.c)).size,porDia:+(V.length/dias).toFixed(1),mediana:med(V.map(v=>v.v)),peq:P.length,medPeq:med(P.map(v=>v.v)),'peq>2K%':Math.round(100*P.filter(v=>v.v>2e3).length/(P.length||1)),'peq>10K%':Math.round(100*P.filter(v=>v.v>1e4).length/(P.length||1)),max:Math.max(...V.map(v=>v.v))}});
console.table(R.sort((a,b)=>b['peq>10K%']-a['peq>10K%']));
if(process.argv[3])for(const r of R.slice(0,+process.argv[3])){console.log('\n##',r.nicho);for(const v of g[r.nicho].sort((a,b)=>b.v-a.v).slice(0,7))console.log(v.v,v.s+'s','subs',v.subs,v.f.slice(5,10),v.id,v.cn,'|',v.t)}
