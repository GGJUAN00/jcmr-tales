import fs from 'node:fs';
const P='isla/projects/tres/',R=f=>JSON.parse(fs.readFileSync(P+f,'utf8'));
const st=R('story.json'),r2=x=>+x.toFixed(2);
const GAP={n1:.1,m2:.22,n2:.25,n3:.15,n4:.2,p1:.15,m3:.3,j1:.12,n5:.4,j2:.15,h1:.35,n6:.45,j3:.35,m4:.25,m5:.3,j4:.12};
let t=.02;const A={},E={},W={};
for(const l of st.lines){if(l!==st.lines[0])t+=GAP[l.id]??.06;l.at=r2(t);A[l.id]=l.at;const j=R(`audio/${l.id}.json`);let en=false;W[l.id]=j.words.filter(w=>{if(w.w.startsWith('['))en=true;const q=en;if(w.w.endsWith(']'))en=false;return !q}).map(w=>({w:w.w,s:t+w.start}));t+=j.duration;E[l.id]=r2(t)}
const D=st.duration=r2(t+.95),a=(id,o=0)=>r2(A[id]+o),e=(id,o=0)=>r2(E[id]+o);
const w=(id,p,o=0,n=0)=>{const x=W[id].filter(q=>q.w.replace(/[¡¿]/g,'').startsWith(p))[n];if(!x)throw Error(id+' '+p+' '+W[id].map(q=>q.w));return r2(x.s+o)};
const S=[[0,'uno'],[a('n1',-.06),'alarma'],[w('n1','y',-.05),'planeta'],[a('m2',-.14),'dosm'],[a('n2',-.1),'lab'],[w('n2','Ni',-.06),'ciencia'],
[a('n3',-.08),'cielo'],[w('n3','chancla',-.05),'chancla'],[w('n3','Otros',-.08),'otros'],[w('n3','llegaba',-.05),'abuela'],[a('n4',-.1),'papa'],[w('n4','ya',-.05),'platos'],[a('p1',-.1),'caso'],
[a('m3',-.2),'medio'],[a('j1',-.08),'corre'],[a('n5',-.15),'veinte'],[a('j2',-.1),'cuenta'],[a('h1',-.2),'pregunta'],[a('n6',-.3),'duda'],[w('n6','de',-.05,0)>w('n6','cuenta')?w('n6','de',-.05,0):w('n6','de',-.05,1),'idea'],
[a('j3',-.2),'llama'],[a('m4',-.12),'mamatel'],[w('m4','Por',-.06),'invento'],[w('m4','dos',-.1),'invento2'],[a('m5',-.18),'regano'],[w('m5','Uno',-.12),'unomas'],[a('j4',-.06),'fin']]
.map((s,i,x)=>[s[0],i+1<x.length?x[i+1][0]:D,s[1]]);
for(const s of S)if(s[1]-s[0]<.5||s[1]-s[0]>2.1)console.log('ojo duración',s[2],r2(s[1]-s[0]));
fs.writeFileSync(P+'shots.json',JSON.stringify({shots:S,at:A,end:E,duration:D}));
const s=n=>S.find(x=>x[2]===n)[0];
st.banners=[{from:0,to:s('planeta'),text:'CUANDO MAMÁ CONTABA HASTA TRES',tone:'title',y:.1,scale:.8},{from:s('veinte'),to:s('pregunta'),text:'20 AÑOS DESPUÉS…',tone:'info',y:.115,scale:1.15},{from:s('unomas'),to:D,text:'MÁNDASELO A TU MAMÁ',tone:'title',y:.1,scale:.85}];
st.caption_y=[{from:0,to:D,y:.76}];
st.yellow=['Uno!','PELIGRO.','Dos!','tres?','científicos','chancla','abuela.','platos.','acaso.','medio!','voy!','años','idea.','inventé','medio.','llamado?'];
const f=(name,at,gain,x={})=>({name,at:r2(Math.max(0,at)),gain,...x});
st.sfx=[f('susto_golpe',0,-14),f('bell_pop',w('m1','Uno'),-9),f('parpadeo_cartoon',s('alarma')+.1,-11),f('latido',s('alarma')+.2,-14,{dur:.8}),f('timbre_escuela',s('planeta'),-19,{dur:.9}),f('crowd_panic',s('planeta')+.05,-17,{dur:1.3}),
f('susto_golpe',s('dosm')+.05,-10),f('bell_pop',a('m2'),-9),f('drip',s('dosm')+.5,-10),f('metal_suelta',s('lab')+.1,-15,{dur:.8}),f('riser_fear',s('lab'),-17,{dur:1.4}),f('lapiz_escribir',s('ciencia'),-13,{dur:.6}),f('pop_soft',s('ciencia')+.5,-10),
f('riser',s('cielo'),-15,{dur:1.1}),f('hollin_caida',s('cielo')+.2,-16,{dur:.8}),f('pisada_gigante',s('chancla')+.22,-5),f('crowd_panic',s('chancla')+.3,-20,{dur:.6}),f('toc_toc_toc',s('otros')+.05,-8),f('puerta_cruje',s('abuela')-.05,-12,{dur:.5}),f('whoosh_air',s('abuela'),-13),f('campanadas_medianoche',s('abuela')+.1,-14,{dur:1.1}),
f('despegue_cartoon',s('papa')+.2,-11,{dur:.7}),f('whoosh_quick',s('papa')+.4,-10),f('splash',s('platos')+.05,-14,{dur:.7}),f('olla',s('platos')+.3,-15,{dur:.5}),f('nariz_ding',s('caso')+.55,-12),
f('susto_golpe',s('medio')+.08,-9),f('bell_pop',w('m3','medio'),-9),f('drip',s('medio')+.6,-10),f('pasos_correr',s('corre'),-9,{dur:.7}),f('resbalon_boing',s('corre')+.65,-12),
f('clock_tick',s('veinte')+.1,-9),f('clock_tick',s('veinte')+.6,-9),f('bell_pop',w('j2','Uno'),-9),f('bell_pop',w('j2','Dos'),-9),f('vinilo_inicio',s('pregunta')-.05,-14),f('parpadeo_cartoon',s('duda')+.15,-10),f('ojos_pop',s('duda')+.35,-11),f('pop_b',s('idea')+.2,-12),f('pop_c',s('idea')+.5,-12),f('pop_b',s('idea')+.8,-12),
f('telefono_timbre',s('llama')-.1,-17,{dur:.6}),f('medalla_brillo',s('mamatel')+.2,-15),f('abrazo_calido',s('invento'),-15,{dur:1.2}),f('drip',s('invento')+.4,-11),f('bell_pop',s('invento2')+.15,-11),
f('vinilo_inicio',s('regano')-.05,-12),f('susto_golpe',s('unomas')+.05,-9),f('bell_pop',w('m5','Uno'),-8),f('pasos_correr',s('fin')+.05,-8,{dur:1}),f('risas_ninos',s('fin')+.7,-14,{dur:1}),f('puerta_cierra',D-.35,-13)];
const M=[['Mamá empieza a contar','tension','uno'],['El misterio del tres','comedia','lab'],['Dos y medio','persecucion','medio'],['Veinte años','comedia','veinte'],['No tienes ni idea','emotivo','duda'],['Uno otra vez','persecucion','regano']];
st.music={gain:-16,duck:true,boost:4,duckDb:-7,sections:M.map(([name,emocion,q],i)=>({name,emocion,from:s(q),to:i+1<M.length?s(M[i+1][2]):D}))};
fs.writeFileSync(P+'story.json',JSON.stringify(st,null,1));
console.log('duración',D,'planos',S.length,'medio',r2(D/S.length));console.log(S.map(s=>s[2]+' '+s[0]).join(' | '));
