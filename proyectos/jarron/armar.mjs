import fs from "node:fs";
const P="isla/projects/jarron/",R=f=>JSON.parse(fs.readFileSync(P+f,"utf8"));
const st=R("story.json"),r2=x=>+x.toFixed(2);
const GAP={n1:.15,n2:.2,m1:.35,j2:.25,m2:.35,n3:.25,j3:.35,n4:.35,n5:.35,j4:.25,m3:.3,n6:.2,a1:.4,m4:.25,j5:.08,a2:.35};
let t=.02;const A={},E={},W={};
for(const l of st.lines){if(l!==st.lines[0])t+=.72*(GAP[l.id]??.06);l.at=r2(t);A[l.id]=l.at;const j=R(`audio/${l.id}.json`);let en=false;W[l.id]=j.words.filter(w=>{if(w.w.startsWith("["))en=true;const q=en;if(w.w.endsWith("]"))en=false;return !q}).map(w=>({w:w.w,s:t+w.start}));t+=j.duration;E[l.id]=r2(t)}
const D=st.duration=r2(t+1.1),a=(id,o=0)=>r2(A[id]+o),e=(id,o=0)=>r2(E[id]+o);
const w=(id,p,o=0,n=0)=>{const x=W[id].filter(q=>q.w.replace(/[¡¿«]/g,"").startsWith(p))[n];if(!x)throw Error(id+" "+p+" "+W[id].map(q=>q.w));return r2(x.s+o)};
const S=[[0,'uno'],[a('n1',-.06),'vida'],[w('n1','y',-.05),'bomba'],[a('n2',-.1),'goma'],[w('n2','con',-.05,1),'cinta'],[w('n2','con',-.05,2),'chicle'],[a('m1',-.25),'mira'],[a('j2',-.12),'siempre'],[a('m2',-.2),'dulce'],[w('m2','no',-.06),'enojar'],
[a('n3',-.12),'trampa'],[a('j3',-.2),'fuiyo'],[a('n4',-.2),'grito'],[w('n4','Miró',-.05),'risa'],[a('n5',-.2),'veinte'],[a('j4',-.12),'perdon'],[a('m3',-.15),'roto'],[w('m3','Lo',-.06),'yo'],[a('n6',-.1),'pelota'],[w('n6','Y',-.05),'chicle2'],
[a('a1',-.25),'abuela'],[a('m4',-.12),'nada'],[a('j5',-.05),'asi'],[a('a2',-.2),'dulce2'],[w('a2','no',-.06),'enojar2'],[e('a2',.05),'fin']]

.map((s,i,x)=>[s[0],i+1<x.length?x[i+1][0]:D,s[1]]);
for(const s of S)if(s[1]-s[0]<.5||s[1]-s[0]>2.1)console.log("ojo duración",s[2],r2(s[1]-s[0]));
fs.writeFileSync(P+"shots.json",JSON.stringify({shots:S,at:A,end:E,duration:D}));
const s=n=>S.find(x=>x[2]===n)[0],f=(name,at,gain,x={})=>({name,at:r2(Math.max(0,at)),gain,...x});
st.caption_y=[{from:0,to:D,y:.76}];
const mus=M=>{st.music={gain:-16,duck:true,boost:4,duckDb:-7,sections:M.map(([name,emocion,q],i)=>({name,emocion,from:s(q),to:i+1<M.length?s(M[i+1][2]):D}))}};
st.banners=[{from:0,to:s('goma'),text:'CUANDO ROMPÍAS EL JARRÓN DE MAMÁ',tone:'title',y:.1,scale:.8},{from:s('veinte'),to:s('perdon'),text:'20 AÑOS DESPUÉS…',tone:'info',y:.115,scale:1.15},{from:s('fin'),to:D,text:'MÁNDASELO A TU MAMÁ',tone:'title',y:.1,scale:.75}];
st.yellow=['VIDA.','chicle!','jarrón?','enojar.','PELIGROSA','yo.','risa.','años','roto.','YO,','chicle.','MI'];
st.sfx=[f('bonk_metal',0,-12),f('whoosh_quick',.1,-11),f('banco_revienta',.45,-6,{dur:1}),f('susto_golpe',.45,-13),f('latido',s('vida')+.1,-11,{dur:.9}),f('clock_tick',s('bomba')+.1,-7),f('clock_tick',s('bomba')+.5,-7),f('clock_tick',s('bomba')+.9,-7),f('riser_fear',s('bomba'),-15,{dur:1}),
f('rebobinar',s('goma')+.05,-13,{dur:.6}),f('pop',s('goma')+.45,-10),f('cremallera',s('cinta')+.1,-12,{dur:.5}),f('pop_b',s('cinta')+.4,-10),f('inflar_cara',s('chicle')+.05,-13,{dur:.6}),f('frasco_pop',s('chicle')+.6,-9),
f('pisada_gigante',s('mira'),-9),f('vinilo_inicio',s('mira')+.05,-13),f('parpadeo_cartoon',s('siempre')+.1,-11),f('coin_cling',s('siempre')+1.1,-10),f('medalla_brillo',s('dulce')+.1,-13),f('riser_fear',s('enojar'),-14,{dur:1}),
f('susto_golpe',s('trampa'),-9),f('metal_suelta',s('trampa')+.25,-11),f('latido',s('trampa')+.8,-11,{dur:.8}),f('drip',s('fuiyo')+.1,-9),f('desinflar',s('grito')+.1,-16,{dur:.7}),f('parpadeo_cartoon',s('risa')+.35,-11),f('nariz_ding',s('risa')+.9,-12),
f('clock_tick',s('veinte')+.1,-9),f('clock_tick',s('veinte')+.6,-9),f('clock_tick',s('veinte')+1.1,-9),f('pop_soft',s('perdon')+.2,-12),f('vinilo_inicio',s('yo')-.03,-9),f('susto_golpe',s('yo'),-13),
f('bonk_metal',s('pelota')+.05,-12),f('banco_revienta',s('pelota')+.4,-9,{dur:.8}),f('inflar_cara',s('chicle2')+.15,-13,{dur:.6}),f('frasco_pop',s('chicle2')+.75,-9),f('puerta_cruje',s('abuela')-.05,-10,{dur:.7}),f('pisada_gigante',s('abuela')+.1,-9),
f('parpadeo_cartoon',s('nada')+.1,-11),f('parpadeo_cartoon',s('asi')+.1,-11),f('coin_cling',s('asi')+.75,-11),f('medalla_brillo',s('dulce2')+.1,-13),f('riser_burst',s('enojar2'),-13,{dur:1.1}),f('metal_suelta',s('fin')+.05,-9),f('latido',s('fin')+.2,-9,{dur:.6}),f('clang_fuerte',D-.18,-8)];
mus([['Diez segundos','tension','uno'],['Goma y chicle','persecucion','goma'],['Siempre fue así','comedia','mira'],['La trampa','miedo','trampa'],['Se aguanta la risa','comedia','grito'],['Perdón mamá','emotivo','perdon'],['La abuela','comedia','abuela']]);

fs.writeFileSync(P+"story.json",JSON.stringify(st,null,1));
console.log("duración",D,"planos",S.length,"medio",r2(D/S.length));console.log(S.map(s=>s[2]+" "+s[0]).join(" | "));