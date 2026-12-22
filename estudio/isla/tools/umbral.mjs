import fs from "node:fs";
const D=process.argv[2];const a=JSON.parse(fs.readFileSync(D+"/canales_nuevos.json")),m=JSON.parse(fs.readFileSync(D+"/mercado.json"));
const lim=new Date(Date.now()-3*864e5).toISOString();
const dateCh=new Set(Object.values(m.videos).filter(v=>v.nichos.some(n=>n.endsWith(':date'))).map(v=>v.c));
const es=c=>c.vids.filter(v=>/pueblo|mundo |historia|mi |una |que /i.test(v.t)).length>c.vids.length*.4;
const C=a.filter(c=>c.vids?.length>=6);
const rows=C.flatMap(c=>c.vids.filter(v=>v.s<=182&&v.s>5&&v.f<lim).map((v,i)=>({...v,i,c:c.c,es:es(c),ch:m.canales[c.c]})));
const rep=(n,R)=>{const b=[0,500,1000,2000,3000,5000,10000,15000,20000,30000,40000,60000,1e5,1e6,1e9];console.log('\n'+n,'n='+R.length);console.log(b.slice(0,-1).map((x,i)=>`${x>=1e3?x/1e3+'K':x}:${Math.round(100*R.filter(v=>v.v>=x&&v.v<b[i+1]).length/R.length)}%`).join('  '))};
rep('HISTOGRAMA todos',rows);const E=rows.filter(v=>v.es);rep('HISTOGRAMA español',E);const U=E.filter(v=>dateCh.has(v.c));rep('español, canales hallados por fecha (menos sesgo)',U);
const pct=(R)=>R.length?Math.round(100*R.filter(v=>v.v>=1e4).length/R.length)+'% pasan 10K (n='+R.length+')':'-';
const T=(n,f)=>console.log(n.padEnd(34),'SÍ',pct(E.filter(f)).padEnd(28),'NO',pct(E.filter(v=>!f(v))));
console.log('\nEspañol: probabilidad de pasar el umbral');
T('#roblox en título',v=>/#roblox/i.test(v.t));T('"en este pueblo" en título',v=>/en (este|mi) pueblo/i.test(v.t));T('"en este mundo"',v=>/en este mundo/i.test(v.t));T('título con emoji',v=>/\p{Extended_Pictographic}/u.test(v.t));T('excepto/menos yo',v=>/excepto|menos (yo|la m|el m)/i.test(v.t));T('algún hashtag',v=>/#/.test(v.t));T('título >60 caracteres',v=>v.t.length>60);
for(const [x,y] of [[5,30],[30,45],[45,60],[60,90],[90,120],[120,182]])console.log('duración',x+'-'+y,pct(E.filter(v=>v.s>=x&&v.s<y)));
for(const [x,y] of [[0,3],[3,6],[6,12],[12,25],[25,50],[50,150]])console.log('video n.º',x+1+'-'+y,pct(E.filter(v=>v.i>=x&&v.i<y)));
for(const [x,y] of [[0,6],[6,12],[12,15],[15,18],[18,21],[21,24]])console.log('hora Bogotá',x+'-'+y,pct(E.filter(v=>{const h=(new Date(v.f).getUTCHours()+19)%24;return h>=x&&h<y})));
const med=x=>{x=[...x].sort((p,q)=>p-q);return x[Math.floor(x.length/2)]};
for(const [x,y] of [[800,2500],[2500,10000],[10000,40000],[40000,300000],[300000,1e9]]){const R=E.filter(v=>v.v>=x&&v.v<y);console.log('vistas',x+'-'+y,'n',R.length,'like% mediana',(100*med(R.map(v=>v.l/v.v))).toFixed(2),'coment/1000',(1000*med(R.map(v=>v.k/v.v))).toFixed(2),'dur',med(R.map(v=>v.s)))}
