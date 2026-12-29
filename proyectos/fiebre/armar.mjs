import fs from 'node:fs';
const P='isla/projects/fiebre/',R=f=>JSON.parse(fs.readFileSync(P+f,'utf8'));
const st=R('story.json'),r2=x=>+x.toFixed(2);
const GAP={n2:.1,m1:.4,j1:.12,n3:.1,m2:.2,n4:.18,n5:.4,h1:.15,j2:.4,n6:.2,n7:.3,m3:.2,n8:.2,j3:.35,h2:.25,j4:.2};
let t=.02;const A={},E={},W={};
for(const l of st.lines){if(l!==st.lines[0])t+=GAP[l.id]??.06;l.at=r2(t);A[l.id]=l.at;const j=R(`audio/${l.id}.json`);let en=false;W[l.id]=j.words.filter(w=>{if(w.w.startsWith('['))en=true;const q=en;if(w.w.endsWith(']'))en=false;return !q}).map(w=>({w:w.w,s:t+w.start}));t+=j.duration;E[l.id]=r2(t)}
const D=st.duration=r2(t+1.9),a=(id,o=0)=>r2(A[id]+o),e=(id,o=0)=>r2(E[id]+o);
const w=(id,p,o=0)=>{const x=W[id].find(q=>q.w.replace(/[¡¿]/g,'').startsWith(p));if(!x)throw Error(id+' '+p+' '+W[id].map(q=>q.w));return r2(x.s+o)};
const S=[[0,'hook'],[w('n1','calentabas',-.03),'lampara'],[w('n1','en',-.02),'espera'],[a('n2',-.06),'sube'],[w('n2','pasó',0),'susto'],[e('n2',.08),'lee'],[w('m1','siete',-.05),'mama1'],[a('j1',-.05),'tos'],[w('j1','Me',-.05),'tos2'],
[a('n3',-.05),'frente'],[w('n3','Estaba',-.05),'fria'],[a('m2',-.06),'grave'],[w('m2','Hoy',-.05),'novas'],[a('n4',-.06),'sopa'],[w('n4','Cobija',-.04),'cobija'],[w('n4','Caricaturas',-.04),'cari'],[w('n4','El',-.05),'mejor'],
[a('n5',-.22),'veinte'],[w('n5','te',-.05),'llaman'],[a('h1',-.08),'hijo1'],[w('h1','me',-.05),'hijo1b'],[a('j2',-.3),'lee2'],[w('j2','siete',-.05),'papa1'],[a('n6',-.08),'regana'],[w('n6','y',-.1),'entiende'],
[a('n7',-.12),'supo'],[w('n7','Y',-.05),'pasillo'],[a('m3',-.06),'jefe1'],[w('m3','Me',-.08),'jefe1b'],[a('n8',-.08),'quiso'],[w('n8','quería',0),'quiso2'],[a('j3',-.16),'jefe2'],[w('j3','Me',-.08),'jefe2b'],[a('h2',-.1),'finges'],[a('j4',-.08),'gravisimo'],[e('j4',.08),'fin']]
.map((s,i,x)=>[s[0],i+1<x.length?x[i+1][0]:D,s[1]]);
for(const s of S)if(s[1]-s[0]<.5||s[1]-s[0]>2.1)console.log('ojo duración',s[2],r2(s[1]-s[0]));
fs.writeFileSync(P+'shots.json',JSON.stringify({shots:S,at:A,end:E,duration:D}));
const s=n=>S.find(x=>x[2]===n)[0];
st.banners=[{from:0,to:s('sube'),text:'PARA NO IR AL COLEGIO',tone:'title',y:.1,scale:.85},{from:s('veinte'),to:s('hijo1'),text:'20 AÑOS DESPUÉS…',tone:'info',y:.115,scale:1.15},{from:s('fin')+.2,to:D,text:'MÁNDASELO A QUIEN TE CUIDABA',tone:'title',y:.1,scale:.8}];
st.caption_y=[{from:0,to:D,y:.72},{from:s('susto')-.25,to:s('mama1')-.02,y:.83},{from:s('lee2')-.15,to:s('papa1')-.02,y:.83}];
st.yellow=['colegio…','termómetro','lámpara!','mano.','siete','grados.','fría.','gravísimo.','Sopa.','Cobija.','Caricaturas.','mejor','años','mal.','entiendes.','supo.','pasillo.','Jefe?','quería','fingiendo.','Gravísimo.'];
const f=(name,at,gain,x={})=>({name,at:r2(Math.max(0,at)),gain,...x});
st.sfx=[f('timbre_escuela',0,-15,{dur:.8}),f('tela_correr',.05,-14,{dur:.5}),f('linterna_click',s('lampara')+.05,-10),f('hiss',s('espera'),-19,{dur:.8}),f('barra_sube',s('sube'),-8,{dur:.6}),f('susto_golpe',s('susto'),-11),f('ojos_pop',s('susto')+.1,-13),
f('vinilo_inicio',s('lee')-.05,-16),f('bell_pop',s('lee')+.15,-14),f('microondas_beep',s('lee')+.1,-19,{dur:.4}),f('pop_soft',s('mama1')+.05,-14),f('parpadeo_cartoon',s('tos2')+.35,-11),
f('pop_soft',s('frente')+.35,-13),f('parpadeo_cartoon',s('fria')+.3,-11),f('nariz_ding',s('grave')+.25,-15),f('resbalon_boing',s('novas')+.1,-13),f('risas_ninos',s('novas')+.1,-20,{dur:.8}),
f('olla',s('sopa'),-14,{dur:.6}),f('tela_correr',s('cobija'),-9,{dur:.6}),f('consola_encender',s('cari'),-13,{dur:.8}),f('risas_ninos',s('mejor'),-14,{dur:1.2}),
f('clock_tick',s('veinte')+.05,-9),f('clock_tick',s('veinte')+.5,-9),f('pasos_caminar',s('veinte'),-14,{dur:1}),f('parpadeo_cartoon',s('hijo1b')+.3,-12),f('bell_pop',s('lee2')+.1,-14),f('microondas_beep',s('lee2')+.05,-19,{dur:.4}),
f('whoosh_quick',s('regana'),-13),f('latido',s('entiende'),-12,{dur:1}),f('medalla_brillo',s('supo'),-13),f('puerta_cierra',s('pasillo')+.15,-14,{dur:.6}),f('telefono_timbre',s('pasillo')+.35,-20,{dur:.5}),
f('salto_banca',s('quiso')+.15,-13),f('abrazo_calido',s('quiso2'),-13,{dur:1.2}),f('click',s('jefe2')+.05,-12),f('puerta_cruje',s('finges'),-13,{dur:.6}),f('pop_soft',s('gravisimo')+.1,-13),
f('salto_banca',s('fin')+.1,-13),f('risas_ninos',s('fin')+.2,-17,{dur:1.3}),f('microondas_beep',D-.35,-19,{dur:.3})];
const M=[['La lámpara','comedia','hook'],['Gravísimo','comedia','grave'],['Veinte años','emotivo','veinte'],['Siempre lo supo','emotivo','supo'],['Ahora tú','alegria','jefe2']];
st.music={gain:-16,duck:true,boost:4,duckDb:-7,sections:M.map(([name,emocion,q],i)=>({name,emocion,from:s(q),to:i+1<M.length?s(M[i+1][2]):D}))};
fs.writeFileSync(P+'story.json',JSON.stringify(st,null,1));
console.log('duración',D,'planos',S.length,'medio',r2(D/S.length));console.log(S.map(s=>s[2]+' '+s[0]).join(' | '));
