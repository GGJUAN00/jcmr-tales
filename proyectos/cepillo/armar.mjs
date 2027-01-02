import fs from 'node:fs';
const P='isla/projects/cepillo/',R=f=>JSON.parse(fs.readFileSync(P+f,'utf8'));
const st=R('story.json'),r2=x=>+x.toFixed(2);
const GAP={n1:.12,n2:.12,j1:.12,n3:.15,m2:.35,n4:.2,n5:.4,h1:.15,n6:.2,n7:.12,n8:.3,n9:.15,j2:.3,n10:.35,h2:.2,j3:.3};
let t=.02;const A={},E={},W={};
for(const l of st.lines){if(l!==st.lines[0])t+=GAP[l.id]??.06;l.at=r2(t);A[l.id]=l.at;const j=R(`audio/${l.id}.json`);let en=false;W[l.id]=j.words.filter(w=>{if(w.w.startsWith('['))en=true;const q=en;if(w.w.endsWith(']'))en=false;return !q}).map(w=>({w:w.w,s:t+w.start}));t+=j.duration;E[l.id]=r2(t)}
const D=st.duration=r2(t+1.2),a=(id,o=0)=>r2(A[id]+o);
const w=(id,p,o=0,n=0)=>{const x=W[id].filter(q=>q.w.replace(/[¡¿]/g,'').startsWith(p))[n];if(!x)throw Error(id+' '+p+' '+W[id].map(q=>q.w));return r2(x.s+o)};
const S=[[0,'grito'],[a('n1',-.06),'corre'],[w('n1','MOJAR',-.15),'moja'],[a('n2',-.06),'agua'],[w('n2','Lo',-.05,1),'sacude'],[w('n2','Y',-.05),'sonido'],[a('j1',-.08),'chiqui'],
[a('n3',-.08),'toca'],[w('n3','cepillo',-.1),'dedo'],[a('m2',-.12),'mojado'],[a('n4',-.08),'cama'],[w('n4','invicto',-.12),'invicto'],
[a('n5',-.1),'veinte'],[w('n5','tu',-.05),'hijo'],[a('h1',-.08),'jura'],[a('n6',-.06),'toca2'],[w('n6','Miras',-.05),'pasta'],[a('n7',-.06),'igual'],[w('n7','Desde',-.08),'lunes'],
[a('n8',-.1),'entiende'],[w('n8','Tu',-.05),'recuerdo'],[a('n9',-.06),'revisa'],[w('n9','y',-.05),'gana'],[a('j2',-.1),'mojado2'],
[a('n10',-.15),'noche'],[a('h2',-.12),'pillado'],[a('j3',-.12),'fin'],[w('j3','chiqui',-.05,0),'fin2']]
.map((s,i,x)=>[s[0],i+1<x.length?x[i+1][0]:D,s[1]]);
for(const s of S)if(s[1]-s[0]<.5||s[1]-s[0]>2.6)console.log('ojo duración',s[2],r2(s[1]-s[0]));
fs.writeFileSync(P+'shots.json',JSON.stringify({shots:S,at:A,end:E,duration:D}));
const s=n=>S.find(x=>x[2]===n)[0];
st.banners=[{from:0,to:s('moja'),text:'CUANDO MAMÁ PREGUNTABA',tone:'title',y:.1,scale:.85},{from:s('veinte'),to:s('jura'),text:'20 AÑOS DESPUÉS…',tone:'info',y:.115,scale:1.15},{from:s('fin2')+.4,to:D,text:'MÁNDASELO A TU MAMÁ',tone:'title',y:.1,scale:.85}];
st.caption_y=[{from:0,to:D,y:.74}];
st.yellow=['dientes?','MOJAR','agua.','sacudías.','sonido!','chiqui!','cepillo…','Mojado.','invicto.','años','lavé!','pasta…','lunes.','entiendes.','cepillo.','ganar.','noche…','chiqui.'];
const f=(name,at,gain,x={})=>({name,at:r2(Math.max(0,at)),gain,...x});
st.sfx=[f('susto_golpe',0,-15),f('whoosh_quick',s('corre'),-11),f('pasos_caminar',s('corre')+.1,-12,{dur:.8}),f('splash',s('moja')+.1,-15,{dur:.8}),
f('drip',s('agua')+.2,-9),f('drip',s('agua')+.5,-9),f('whoosh_short',s('sacude')+.05,-13),f('drip',s('sacude')+.3,-10),f('drip',s('sacude')+.45,-10),f('nariz_ding',s('sonido')+.1,-13),
f('pop_soft',s('chiqui')+.05,-10),f('riser',s('toca'),-18,{dur:1.6}),f('latido',s('toca')+.2,-12,{dur:1.2}),f('parpadeo_cartoon',s('dedo')+.3,-11),
f('medalla_brillo',s('mojado')+.2,-14),f('salto_banca',s('cama')+.1,-11),f('medalla_brillo',s('invicto')+.1,-12),f('risas_ninos',s('invicto')+.3,-19,{dur:.8}),
f('clock_tick',s('veinte')+.05,-9),f('clock_tick',s('veinte')+.5,-9),f('pasitos_pantuflas',s('hijo')+.05,-12,{dur:.8}),f('parpadeo_cartoon',s('jura')+.5,-11),
f('drip',s('toca2')+.2,-9),f('whoosh_short',s('pasta')+.05,-14),f('vinilo_inicio',s('igual')-.05,-15),f('nariz_ding',s('lunes')+.25,-13),
f('latido',s('entiende'),-12,{dur:1}),f('whoosh_short',s('recuerdo'),-15),f('medalla_brillo',s('revisa')+.3,-15),f('abrazo_calido',s('gana'),-15,{dur:1.2}),
f('medalla_brillo',s('mojado2')+.2,-14),f('clock_tick',s('noche')+.05,-11),f('splash',s('noche')+.3,-19,{dur:.6}),
f('susto_golpe',s('pillado'),-11),f('parpadeo_cartoon',s('pillado')+1.2,-10),f('pop_soft',s('fin')+.2,-10),f('pop_soft',s('fin')+1.1,-10),f('pop_soft',s('fin')+2.0,-10),f('risas_ninos',D-1.1,-17,{dur:1})];
const M=[['Te lavaste','comedia','grito'],['Ella tocaba','intriga','toca'],['Invicto','comedia','mojado'],['Veinte años','emotivo','veinte'],['Te dejaba ganar','emotivo','entiende'],['Esa noche','comedia','noche']];
st.music={gain:-16,duck:true,boost:4,duckDb:-7,sections:M.map(([name,emocion,q],i)=>({name,emocion,from:s(q),to:i+1<M.length?s(M[i+1][2]):D}))};
fs.writeFileSync(P+'story.json',JSON.stringify(st,null,1));
console.log('duración',D,'planos',S.length,'medio',r2(D/S.length));console.log(S.map(s=>s[2]+' '+s[0]).join(' | '));
