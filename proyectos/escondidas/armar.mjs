import fs from 'node:fs';
const P='isla/projects/escondidas/',R=f=>JSON.parse(fs.readFileSync(P+f,'utf8'));
const st=R('story.json'),r2=x=>+x.toFixed(2);
const GAP={n2:.04,p1:.12,n3:.08,p2:.08,n4:.1,p3:.08,n5:.15,n6:.3,j1:.1,n7:.12,n8:.12,a1:.5,n9:.25,j2:.1};
let t=.02;const A={},E={},W={};
for(const l of st.lines){if(l!==st.lines[0])t+=GAP[l.id]??.06;l.at=r2(t);A[l.id]=l.at;const j=R(`audio/${l.id}.json`);let en=false;W[l.id]=j.words.filter(w=>{if(w.w.startsWith('['))en=true;const q=en;if(w.w.endsWith(']'))en=false;return !q}).map(w=>({w:w.w,s:t+w.start}));t+=j.duration;E[l.id]=r2(t)}
const D=st.duration=r2(t+1.0),a=(id,o=0)=>r2(A[id]+o),e=(id,o=0)=>r2(E[id]+o);
const w=(id,p,o=0,n=0)=>{const x=W[id].filter(q=>q.w.replace(/[¡¿]/g,'').startsWith(p))[n];if(!x)throw Error(id+' '+p+' '+W[id].map(q=>q.w));return r2(x.s+o)};
const S=[[0,'pies'],[w('n1','detrás',-.05),'cortina'],[a('n2',-.02),'zapatos'],[a('p1',-.05),'cuenta'],[w('p1','nueve',-.06),'cuenta2'],[w('p1','Dónde',-.08),'diez'],[a('n3',-.05),'busca'],[w('n3','Debajo',-.06),'sofa'],[w('n3','En',-.06),'nevera'],[a('p2',-.04),'tampoco'],
[a('n4',-.06),'hermanita'],[w('n4','vio',-.06),'vio'],[w('n4','señaló',-.06),'senala'],[a('p3',-.05),'shh'],[w('p3','No',-.04),'guino'],
[a('n6',-.15),'veinte'],[w('n6','cuentas',-.06),'tu'],[a('j1',-.05),'diez2'],[a('n7',-.06),'zapatitos'],[w('n7','dos',-.08),'dos'],[a('n8',-.06),'cuatro'],[w('n8','hay',-.06),'cuatro2'],
[a('a1',-.12),'abuelo'],[w('a1','Vamos',-.06),'abuelo2'],[a('n9',-.12),'sonrie'],[a('j2',-.06),'refri'],[w('j2','En',-.05),'fin']]
.map((s,i,x)=>[s[0],i+1<x.length?x[i+1][0]:D,s[1]]);
for(const s of S)if(s[1]-s[0]<.5||s[1]-s[0]>2.2)console.log('ojo duración',s[2],r2(s[1]-s[0]));
fs.writeFileSync(P+'shots.json',JSON.stringify({shots:S,at:A,end:E,duration:D}));
const s=n=>S.find(x=>x[2]===n)[0];
st.banners=[{from:0,to:s('zapatos'),text:'TE ESCONDÍAS DETRÁS DE LA CORTINA',tone:'title',y:.1,scale:.78},{from:s('veinte'),to:s('diez2'),text:'20 AÑOS DESPUÉS…',tone:'info',y:.115,scale:1.15},{from:s('refri'),to:D,text:'MÁNDASELO A TU PAPÁ',tone:'title',y:.1,scale:.85}];
st.caption_y=[{from:0,to:D,y:.74}];
st.yellow=['escondidas','cortina…','zapatos','diez!','sofá.','refrigerador.','tampoco!','hermanita','cortina.','digas!','Veinte','tú.','zapatitos.','cuatro.','ganando.','refrigerador?'];
const f=(name,at,gain,x={})=>({name,at:r2(Math.max(0,at)),gain,...x});
st.sfx=[f('tela_correr',0,-12,{dur:.7}),f('risas_ninos',.35,-20,{dur:.8}),f('pop_soft',s('cortina')+.1,-12),f('bebe_risa',s('cortina')+.35,-19,{dur:.6}),f('nariz_ding',s('zapatos')+.15,-11),f('parpadeo_cartoon',s('zapatos')+.6,-12),
f('clock_tick',s('cuenta')+.1,-11),f('clock_tick',w('p1','nueve'),-11),f('bell_pop',w('p1','diez'),-9),f('whoosh_quick',s('diez')+.05,-11),f('pasos_caminar',s('busca'),-12,{dur:1}),
f('caja_abre',s('sofa')+.2,-13,{dur:.5}),f('whoosh_air',s('sofa')+.3,-15),f('puerta_cruje',s('nevera')+.05,-12,{dur:.5}),f('microondas_beep',s('tampoco')+.05,-20),f('bonk_metal',s('tampoco')+.55,-14),
f('ojos_pop',s('hermanita')+.3,-11),f('riser',s('hermanita'),-18,{dur:1.0}),f('pop_b',s('senala')+.1,-11),f('susto_golpe',s('shh')+.03,-13),f('hiss',s('shh')+.06,-20,{dur:.5}),f('nariz_ding',s('guino')+.25,-11),
f('crowd_cheer',s('guino')+.35,-21,{dur:.6}),
f('vinilo_inicio',s('veinte')-.05,-14),f('clock_tick',s('veinte')+.3,-10),f('clock_tick',s('tu')+.1,-10),f('bell_pop',w('j1','Diez'),-9),f('whoosh_quick',s('diez2')+.6,-12),
f('pop_soft',s('zapatitos')+.15,-12),f('nariz_ding',s('dos')+.1,-11),f('latido',s('cuatro'),-15,{dur:.9}),f('zoom_rayo',s('cuatro2')+.05,-13),f('pasitos_pantuflas',s('cuatro2')+.3,-15,{dur:.5}),
f('tela_correr',s('abuelo'),-13,{dur:.6}),f('hiss',s('abuelo')+.15,-19,{dur:.5}),f('abrazo_calido',s('sonrie'),-15,{dur:1.2}),
f('pasos_caminar',s('refri')+.1,-12,{dur:.9}),f('puerta_cruje',s('fin')+.2,-13,{dur:.5}),f('risas_ninos',s('fin')+.45,-15,{dur:1.1}),f('tela_correr',D-.5,-14,{dur:.4})];
const M=[['Escondido','comedia','pies'],['Papá busca','persecucion','cuenta'],['La hermanita','tension','hermanita'],['Veinte años','comedia','veinte'],['Cuatro zapatos','tension','cuatro'],['Vamos ganando','emotivo','abuelo'],['Otra vez','comedia','refri']];
st.music={gain:-16,duck:true,boost:4,duckDb:-7,sections:M.map(([name,emocion,q],i)=>({name,emocion,from:s(q),to:i+1<M.length?s(M[i+1][2]):D}))};
fs.writeFileSync(P+'story.json',JSON.stringify(st,null,1));
console.log('duración',D,'planos',S.length,'medio',r2(D/S.length));console.log(S.map(s=>s[2]+' '+s[0]).join(' | '));
