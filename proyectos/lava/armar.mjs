import fs from 'node:fs';
const P='isla/projects/lava/',R=f=>JSON.parse(fs.readFileSync(P+f,'utf8'));
const st=R('story.json'),r2=x=>+x.toFixed(2);
const GAP={n1:.12,n2:.18,n3:.12,p1:.25,n4:.2,m2:.4,j1:.18,n5:.4,j2:.15,n6:.2,n7:.25,n8:.2,n9:.12,j3:.4,h1:.25,j4:.45,h2:.35};
let t=.02;const A={},E={},W={};
for(const l of st.lines){if(l!==st.lines[0])t+=GAP[l.id]??.06;l.at=r2(t);A[l.id]=l.at;const j=R(`audio/${l.id}.json`);let en=false;W[l.id]=j.words.filter(w=>{if(w.w.startsWith('['))en=true;const q=en;if(w.w.endsWith(']'))en=false;return !q}).map(w=>({w:w.w,s:t+w.start}));t+=j.duration;E[l.id]=r2(t)}
const D=st.duration=r2(t+1.35),a=(id,o=0)=>r2(A[id]+o),e=(id,o=0)=>r2(E[id]+o);
const w=(id,p,o=0,n=0)=>{const x=W[id].filter(q=>q.w.replace(/[¡¿]/g,'').startsWith(p))[n];if(!x)throw Error(id+' '+p+' '+W[id].map(q=>q.w));return r2(x.s+o)};
const S=[[0,'grita'],[a('n1',-.06),'trapea'],[w('n1','y',-.05),'ola'],[w('n1','LAVA',-.12),'lava'],[a('n2',-.08),'ganas'],[w('n2','ir',-.05),'bano'],
[a('n3',-.06),'c1'],[w('n3','A',-.05),'c2'],[w('n3','A',-.06,1),'c3'],[a('p1',-.12),'dos'],[a('n4',-.08),'salto'],[w('n4','y…',-.3),'resbala'],[a('m2',-.12),'quien'],[a('j1',-.08),'culpa'],
[a('n5',-.1),'veinte'],[a('j2',-.06),'grita2'],[a('n6',-.08),'hijo'],[w('n6','sin',-.06),'sin'],[a('n7',-.1),'entiende'],[a('n8',-.08),'solos'],[w('n8','Los',-.06,1),'ponia'],[a('n9',-.06),'mide'],[w('n9','de',-.05),'mide2'],
[a('j3',-.25),'cayo'],[a('h1',-.12),'eslava'],[a('j4',-.25),'esquina'],[a('h2',-.12),'fin']]
.map((s,i,x)=>[s[0],i+1<x.length?x[i+1][0]:D,s[1]]);
for(const s of S)if(s[1]-s[0]<.5||s[1]-s[0]>2.1)console.log('ojo duración',s[2],r2(s[1]-s[0]));
fs.writeFileSync(P+'shots.json',JSON.stringify({shots:S,at:A,end:E,duration:D}));
const s=n=>S.find(x=>x[2]===n)[0];
st.banners=[{from:0,to:s('ola'),text:'CUANDO MAMÁ TRAPEABA',tone:'title',y:.1,scale:.85},{from:s('veinte'),to:s('hijo'),text:'20 AÑOS DESPUÉS…',tone:'info',y:.115,scale:1.15},{from:s('fin')+1.1,to:D,text:'MÁNDASELO A TU MAMÁ',tone:'title',y:.1,scale:.85}];
st.caption_y=[{from:0,to:D,y:.74}];
st.yellow=['nadie','pise!','LAVA!','baño.','cojín.','papá!','horas','pisó?','años','cojines.','entiendes.','solos.','ella.','saltos.','cayó.','lava!','salgo?'];
const f=(name,at,gain,x={})=>({name,at:r2(Math.max(0,at)),gain,...x});
st.sfx=[f('susto_golpe',0,-15),f('splash',s('trapea')+.05,-16,{dur:.6}),f('fire',s('ola'),-12,{dur:1.6}),f('riser_burst',s('ola')-.1,-16,{dur:.7}),f('gritos_ninos',s('lava')+.05,-19,{dur:.7}),
f('resbalon_boing',s('ganas')+.1,-15),f('drip',s('ganas')+.35,-9),f('drip',s('ganas')+.65,-9),f('nariz_ding',s('bano')+.1,-13),f('fire',s('bano'),-19,{dur:1}),
f('salto_banca',s('c1')+.08,-10),f('tela_correr',s('c1')+.4,-13,{dur:.3}),f('salto_banca',s('c2')+.05,-10),f('tela_correr',s('c2')+.35,-13,{dur:.3}),f('salto_banca',s('c3')+.05,-10),f('pop_soft',s('c3')+.32,-9),
f('vinilo_inicio',s('dos')-.05,-16),f('parpadeo_cartoon',s('dos')+.75,-11),f('riser',s('salto'),-17,{dur:1.2}),f('whoosh_quick',s('salto')+.1,-12),f('splash',s('resbala')+.18,-7,{dur:.8}),f('hiss',s('resbala')+.2,-17,{dur:.5}),
f('susto_golpe',s('quien'),-10),f('whoosh_short',s('culpa')+.05,-12),f('parpadeo_cartoon',s('culpa')+.45,-10),
f('clock_tick',s('veinte')+.05,-9),f('clock_tick',s('veinte')+.5,-9),f('splash',s('veinte')+.3,-20,{dur:.6}),f('susto_golpe',s('grita2'),-14),f('fire',s('hijo'),-19,{dur:1.4}),f('desinflar',s('sin')+.1,-16,{dur:.7}),
f('latido',s('entiende'),-12,{dur:1}),f('medalla_brillo',s('solos'),-14),f('tela_correr',s('ponia')+.2,-12,{dur:.3}),f('abrazo_calido',s('ponia'),-15,{dur:1.2}),f('salto_banca',s('mide2')+.05,-12),
f('silbido_abuela',s('cayo'),-16,{dur:.7}),f('tela_correr',s('cayo')+.45,-9,{dur:.4}),f('fire',s('eslava'),-13,{dur:1}),f('salto_banca',s('eslava')+.1,-10),f('risas_ninos',s('eslava')+.3,-15,{dur:.9}),
f('vinilo_inicio',s('esquina')-.05,-15),f('drip',s('esquina')+.3,-9),f('resbalon_boing',s('fin')+.1,-15),f('parpadeo_cartoon',s('fin')+1.2,-11),f('risas_ninos',D-1.2,-17,{dur:1.1})];
const M=[['Que nadie pise','comedia','grita'],['Quién pisó','comedia','quien'],['Veinte años','emotivo','veinte'],['Los ponía ella','emotivo','solos'],['Es lava','alegria','eslava']];
st.music={gain:-16,duck:true,boost:4,duckDb:-7,sections:M.map(([name,emocion,q],i)=>({name,emocion,from:s(q),to:i+1<M.length?s(M[i+1][2]):D}))};
fs.writeFileSync(P+'story.json',JSON.stringify(st,null,1));
console.log('duración',D,'planos',S.length,'medio',r2(D/S.length));console.log(S.map(s=>s[2]+' '+s[0]).join(' | '));
