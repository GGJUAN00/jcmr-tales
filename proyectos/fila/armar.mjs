import fs from 'node:fs';
const P='isla/projects/fila/',R=f=>JSON.parse(fs.readFileSync(P+f,'utf8'));
const st=R('story.json'),r2=x=>+x.toFixed(2);
const GAP={n1:.12,n2:.22,c1:.12,n3:.18,j1:.2,n4:.15,c2:.3,j2:.2,m2:.35,n5:.4,j3:.25,m3:.3,m4:.2,n6:.4,j4:.2,h1:.4};
let t=.02;const A={},E={},W={};
for(const l of st.lines){if(l!==st.lines[0])t+=GAP[l.id]??.06;l.at=r2(t);A[l.id]=l.at;const j=R(`audio/${l.id}.json`);let en=false;W[l.id]=j.words.filter(w=>{if(w.w.startsWith('['))en=true;const q=en;if(w.w.endsWith(']'))en=false;return !q}).map(w=>({w:w.w,s:t+w.start}));t+=j.duration;E[l.id]=r2(t)}
const D=st.duration=r2(t+1.15),a=(id,o=0)=>r2(A[id]+o),e=(id,o=0)=>r2(E[id]+o);
const w=(id,p,o=0,n=0)=>{const x=W[id].filter(q=>q.w.replace(/[¡¿]/g,'').startsWith(p))[n];if(!x)throw Error(id+' '+p+' '+W[id].map(q=>q.w));return r2(x.s+o)};
const S=[[0,'uno'],[a('n1',-.06),'sola'],[w('n1','la',-.05),'vida'],[a('n2',-.1),'nueve'],[w('n2','Parpadeabas',-.05),'nadie'],[a('c1',-.08),'siguiente'],[a('n3',-.1),'cero'],[w('n3','cero',-.05),'bolsillo'],[w('n3','y',-.05),'lechuga'],
[a('j1',-.1),'pase'],[a('n4',-.08),'todos'],[w('n4','Hasta',-.06),'astro'],[a('c2',-.2),'jefe'],[w('c2','o',-.08),'tarjeta'],[a('j2',-.1),'grito'],[a('m2',-.25),'llego'],[w('m2','Ni',-.06),'demore'],
[a('n5',-.2),'veinte'],[a('j3',-.12),'pregunta'],[a('m3',-.15),'nada'],[w('m3','Estaba',-.06),'galletas'],[a('m4',-.1),'mirando'],[a('n6',-.2),'toca'],[a('j4',-.1),'yavengo'],[a('h1',-.3),'calma'],[w('h1','mi',-.05),'senora'],[e('h1',.05),'fin']]
.map((s,i,x)=>[s[0],i+1<x.length?x[i+1][0]:D,s[1]]);
for(const s of S)if(s[1]-s[0]<.5||s[1]-s[0]>2.1)console.log('ojo duración',s[2],r2(s[1]-s[0]));
fs.writeFileSync(P+'shots.json',JSON.stringify({shots:S,at:A,end:E,duration:D}));
const s=n=>S.find(x=>x[2]===n)[0];
st.banners=[{from:0,to:s('nueve'),text:'CUANDO MAMÁ TE DEJABA EN LA FILA',tone:'title',y:.1,scale:.8},{from:s('veinte'),to:s('pregunta'),text:'20 AÑOS DESPUÉS…',tone:'info',y:.115,scale:1.15},{from:s('fin'),to:D,text:'MÁNDASELO A TU MAMÁ',tone:'title',y:.1,scale:.75}];
st.caption_y=[{from:0,to:D,y:.76}];
st.yellow=['vengo!','VIDA.','nueve','nadie.','Siguiente!','cero','lechuga.','astronauta.','tarjeta?','Mamááá!','demoré.','años','faltaba?','Nada,','galletas,','miedo.','galletas.'];
const f=(name,at,gain,x={})=>({name,at:r2(Math.max(0,at)),gain,...x});
st.sfx=[f('susto_golpe',0,-14),f('bell_pop',.1,-13),f('whoosh_quick',.75,-9),f('pasos_correr',.7,-11,{dur:.6}),f('puf',s('sola'),-60),f('parpadeo_cartoon',s('sola')+.25,-11),f('latido',s('sola')+.2,-13,{dur:.8}),
f('riser_fear',s('vida'),-15,{dur:1}),f('clang',s('vida')+.15,-13),f('bonk_metal',s('vida')+.5,-13),f('crowd_panic',s('nueve'),-24,{dur:.8}),f('whoosh_air',s('nadie')+.1,-9),f('pop',s('nadie')+.12,-9),f('pop_b',s('nadie')+.24,-10),f('pop_c',s('nadie')+.36,-10),f('drip',s('nadie')+.9,-11),
f('bell_pop',s('siguiente')+.02,-8),f('susto_golpe',s('siguiente'),-10),f('vinilo_inicio',s('cero'),-14),f('pop_soft',s('bolsillo')+.2,-10),f('drip',s('bolsillo')+.5,-10),f('nariz_ding',s('lechuga')+.25,-10),
f('tela_correr',s('pase')+.1,-14,{dur:.5}),f('pasos_correr',s('todos'),-10,{dur:1.3}),f('whoosh_quick',s('todos')+.2,-11),f('whoosh_quick',s('todos')+.7,-11),f('campanadas_medianoche',s('astro'),-60),f('medalla_brillo',s('astro')+.1,-12),f('despegue_cartoon',s('astro')+.35,-15,{dur:.7}),
f('riser_burst',s('jefe')-.1,-12,{dur:1.1}),f('pisada_gigante',s('jefe')+.1,-6),f('susto_golpe',s('tarjeta')+.03,-10),f('latido',s('tarjeta')+.1,-10,{dur:.7}),f('zoom_rayo',s('grito'),-12),f('gritos_ninos',s('grito')+.1,-20,{dur:.8}),
f('vinilo_inicio',s('llego')-.03,-10),f('campanadas_tres',s('llego')+.1,-60),f('pop',s('llego')+.1,-10),f('desinflar',s('demore')+.15,-14,{dur:.8}),f('clock_tick',s('veinte')+.1,-9),f('clock_tick',s('veinte')+.6,-9),f('clock_tick',s('veinte')+1.1,-9),
f('medalla_brillo',s('nada')+.2,-15),f('abrazo_calido',s('galletas'),-14,{dur:1.4}),f('medalla_brillo',s('mirando')+.3,-15),f('pop_soft',s('toca')+.1,-12),f('whoosh_quick',s('yavengo')+.8,-9),f('pasos_correr',s('yavengo')+.75,-11,{dur:.6}),
f('parpadeo_cartoon',s('calma')+.3,-10),f('vinilo_inicio',s('senora'),-13),f('nariz_ding',s('senora')+.45,-11),f('risas_ninos',s('fin')+.45,-14,{dur:.8}),f('banco_revienta',s('fin')+.2,-13,{dur:.8}),f('resbalon_boing',s('fin')+.15,-12)].filter(x=>x.gain>-50);
const M=[['Ya vengo','tension','uno'],['La fila avanza','persecucion','nueve'],['Pase usted','comedia','cero'],['La cajera gigante','miedo','jefe'],['Ni me demoré','comedia','llego'],['Detrás de las galletas','emotivo','nada'],['Te toca a ti','comedia','yavengo']];
st.music={gain:-16,duck:true,boost:4,duckDb:-7,sections:M.map(([name,emocion,q],i)=>({name,emocion,from:s(q),to:i+1<M.length?s(M[i+1][2]):D}))};
fs.writeFileSync(P+'story.json',JSON.stringify(st,null,1));
console.log('duración',D,'planos',S.length,'medio',r2(D/S.length));console.log(S.map(s=>s[2]+' '+s[0]).join(' | '));
