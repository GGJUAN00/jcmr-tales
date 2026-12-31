import fs from 'node:fs';
const P='isla/projects/luz/',R=f=>JSON.parse(fs.readFileSync(P+f,'utf8'));
const st=R('story.json'),r2=x=>+x.toFixed(2);
const GAP={n1:.12,n2:.18,p2:.15,n3:.3,j1:.25,p3:.2,n4:.2,g1:.25,n5:.4,j2:.25,p4:.35,p5:.3,n6:.4,h1:.35,j3:.2};
let t=.02;const A={},E={},W={};
for(const l of st.lines){if(l!==st.lines[0])t+=GAP[l.id]??.06;l.at=r2(t);A[l.id]=l.at;const j=R(`audio/${l.id}.json`);let en=false;W[l.id]=j.words.filter(w=>{if(w.w.startsWith('['))en=true;const q=en;if(w.w.endsWith(']'))en=false;return !q}).map(w=>({w:w.w,s:t+w.start}));t+=j.duration;E[l.id]=r2(t)}
const D=st.duration=r2(t+.95),a=(id,o=0)=>r2(A[id]+o),e=(id,o=0)=>r2(E[id]+o);
const w=(id,p,o=0,n=0)=>{const x=W[id].filter(q=>q.w.replace(/[¡¿]/g,'').startsWith(p))[n];if(!x)throw Error(id+' '+p+' '+W[id].map(q=>q.w));return r2(x.s+o)};
const S=[[0,'uno'],[a('n1',-.06),'prende'],[w('n1','y',-.05),'apoca'],[a('n2',-.1),'suda'],[w('n2','frenaba',-.05),'frena'],[w('n2','y',-.05),'heli'],[a('p2',-.08),'carcel'],[a('n3',-.18),'zapato'],[a('j1',-.12),'ilegal'],[a('p3',-.1),'existe'],
[a('n4',-.12),'cabeza'],[a('g1',-.15),'juez'],[w('g1','por',-.08),'celda'],[a('n5',-.2),'veinte'],[a('j2',-.15),'pregunta'],[a('p4',-.2),'no'],[w('p4','Es',-.06),'conluz'],[w('p4','cara',-.12),'perdido'],[a('p5',-.15),'creias'],
[a('n6',-.2),'ahora'],[a('h1',-.2),'vaca'],[w('h1','ya',-.05),'tresveces'],[a('j3',-.1),'fin']]
.map((s,i,x)=>[s[0],i+1<x.length?x[i+1][0]:D,s[1]]);
for(const s of S)if(s[1]-s[0]<.5||s[1]-s[0]>2.1)console.log('ojo duración',s[2],r2(s[1]-s[0]));
fs.writeFileSync(P+'shots.json',JSON.stringify({shots:S,at:A,end:E,duration:D}));
const s=n=>S.find(x=>x[2]===n)[0];
st.banners=[{from:0,to:s('suda'),text:'LA LUZ PROHIBIDA DEL CARRO',tone:'title',y:.1,scale:.85},{from:s('veinte'),to:s('pregunta'),text:'20 AÑOS DESPUÉS…',tone:'info',y:.115,scale:1.15},{from:s('fin')+.4,to:D,text:'MÁNDASELO A TU PAPÁ',tone:'title',y:.1,scale:.75}];
st.caption_y=[{from:0,to:D,y:.76}];
st.yellow=['luz!','APOCALIPSIS.','helicópteros.','cárcel!','zapato.','ilegal?','juez.','lucecita!','años','perdido.','todo.','tú.','vaca','veces.'];
const f=(name,at,gain,x={})=>({name,at:r2(Math.max(0,at)),gain,...x});
st.sfx=[f('susto_golpe',0,-13),f('pop',.05,-10),f('pop_b',s('prende')+.45,-8),f('nariz_ding',s('prende')+.5,-14),f('riser_burst',s('apoca')-.2,-11,{dur:1.1}),f('pisada_gigante',s('apoca')+.25,-8),f('clang',s('apoca')+.5,-14),
f('drip',s('suda')+.2,-9),f('drip',s('suda')+.6,-10),f('latido',s('suda'),-13,{dur:.8}),f('resbalon_boing',s('frena'),-12),f('whoosh_quick',s('frena')+.02,-8),f('despegue_cartoon',s('heli'),-13,{dur:1.1}),f('whoosh_air',s('heli')+.1,-9),f('susto_golpe',s('heli')+.02,-11),
f('gritos_ninos',s('carcel')+.05,-24,{dur:.8}),f('zoom_rayo',s('carcel'),-13),f('vinilo_inicio',s('zapato')-.02,-10),f('pop_soft',s('zapato')+.4,-10),f('parpadeo_cartoon',s('ilegal')+.2,-12),f('riser_fear',s('existe'),-15,{dur:1.4}),f('latido',s('existe')+.3,-12,{dur:.8}),
f('whoosh_air',s('cabeza'),-10),f('pisada_gigante',s('cabeza')+.8,-9),f('clang',s('juez')+.25,-8),f('susto_golpe',s('juez')+.25,-11),f('clang',s('juez')+.75,-10),f('bonk_metal',s('celda')+.05,-8),f('parpadeo_cartoon',s('celda')+.6,-12),
f('clock_tick',s('veinte')+.1,-9),f('clock_tick',s('veinte')+.6,-9),f('clock_tick',s('veinte')+1.1,-9),f('medalla_brillo',s('no')+.2,-15),f('pop_b',s('conluz')+.1,-10),f('tela_correr',s('perdido'),-13,{dur:.6}),f('desinflar',s('perdido')+.5,-14,{dur:.7}),
f('abrazo_calido',s('creias'),-14,{dur:1.5}),f('medalla_brillo',s('creias')+.4,-15),f('whoosh_quick',s('ahora'),-12),f('pop_soft',s('vaca')+.3,-10),f('nariz_ding',s('tresveces')+.3,-10),f('vinilo_inicio',s('tresveces')-.02,-14),f('susto_golpe',s('fin'),-10),f('pop',s('fin')+.62,-8),f('risas_ninos',s('fin')+.75,-14,{dur:.8})];
const M=[['La luz prohibida','tension','uno'],['Helicópteros','persecucion','suda'],['Un zapato','comedia','zapato'],['El juez','miedo','cabeza'],['La pregunta','emotivo','veinte'],['Manejas tú','comedia','ahora']];
st.music={gain:-16,duck:true,boost:4,duckDb:-7,sections:M.map(([name,emocion,q],i)=>({name,emocion,from:s(q),to:i+1<M.length?s(M[i+1][2]):D}))};
fs.writeFileSync(P+'story.json',JSON.stringify(st,null,1));
console.log('duración',D,'planos',S.length,'medio',r2(D/S.length));console.log(S.map(s=>s[2]+' '+r2(s[0])).join(' | '));
