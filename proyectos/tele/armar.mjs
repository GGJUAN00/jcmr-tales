import fs from 'node:fs';
const P='isla/projects/tele/',R=f=>JSON.parse(fs.readFileSync(P+f,'utf8'));
const st=R('story.json'),r2=x=>+x.toFixed(2);
const GAP={n2:.12,n3:.1,m1:.75,j1:.1,m2:.3,n4:.25,n5:.4,n6:.22,n7:.3,m3:.12,n8:.18,n9:.32,h1:.3,j2:.32,j3:.62,h2:.1,j4:.35};
let t=.02;const A={},E={},W={};
for(const l of st.lines){if(l!==st.lines[0])t+=GAP[l.id]??.06;l.at=r2(t);A[l.id]=l.at;const j=R(`audio/${l.id}.json`);W[l.id]=j.words.filter(w=>!/[\[\]]/.test(w.w)).map(w=>({w:w.w,s:t+w.start}));t+=j.duration;E[l.id]=r2(t)}
const D=st.duration=r2(t+2.0),a=(id,o=0)=>r2(A[id]+o),e=(id,o=0)=>r2(E[id]+o);
const w=(id,p,o=0)=>{const x=W[id].find(q=>q.w.replace(/[¡¿]/g,'').startsWith(p));if(!x)throw Error(id+' '+p+' '+W[id].map(q=>q.w));return r2(x.s+o)};
const S=[[0,'hook'],[w('n1','llaves',.12),'llaves'],[w('n1','y',-.05),'vuela'],[w('n1','volando',-.02),'apaga'],[a('n2',-.06),'caliente'],
[a('n3',-.05),'sopla'],[w('n3','Con',-.05),'cuaderno'],[w('n3','ventilador',-.38),'ventilador'],[e('n3',.1),'abre'],[a('m1',-.05),'mama1'],[a('j1',-.05),'sillon'],[a('m2',-.12),'reves'],
[a('n4',-.1),'toca'],[w('n4','y',-.05),'nada'],[a('n5',-.2),'veinte'],[w('n5','llegas',-.05),'llega'],[w('n5','Y',-.05),'oye'],[a('n6',-.1),'saca'],[w('n6','y',-.1),'entiende'],
[a('n7',-.1),'flash'],[a('m3',-.08),'cuenta'],[a('n8',-.1),'tiempo'],[a('n9',-.15),'sonrie'],[w('n9','sonar',-.02),'suena'],[a('h1',-.1),'hijo1'],[a('j2',-.06),'cuenta2'],[w('j2','dos',-.05),'hijo2'],[e('j2',.05),'abre2'],[a('j3',-.05),'papa1'],[a('h2',-.05),'sillon2'],[a('j4',-.15),'reves2'],[e('j4',.12),'fin']]
.map((s,i,x)=>[s[0],i+1<x.length?x[i+1][0]:D,s[1]]);
for(const s of S)if(s[1]-s[0]<.5||s[1]-s[0]>2.1)console.log('ojo duración',s[2],r2(s[1]-s[0]));
fs.writeFileSync(P+'shots.json',JSON.stringify({shots:S,at:A,end:E,duration:D}));
const s=n=>S.find(x=>x[2]===n)[0];
st.banners=[{from:0,to:s('caliente'),text:'CUANDO OÍAS LAS LLAVES',tone:'title',y:.1,scale:.8},{from:s('veinte'),to:s('oye'),text:'20 AÑOS DESPUÉS…',tone:'info',y:.115,scale:1.15},{from:s('fin')+.25,to:D,text:'MÁNDASELO A TU MAMÁ',tone:'title',y:.1,scale:.85}];
st.caption_y=[{from:0,to:D,y:.72}];
st.yellow=['llaves','volando!','caliente.','soplabas.','cuaderno.','ventilador!','tele?','Estudiando.','revés.','nada.','años','tele.','entiendes.','abrir.','tres.','tiempo.','sonar','fuerte!','llegó!'];
const f=(name,at,gain,x={})=>({name,at:r2(Math.max(0,at)),gain,...x});
st.sfx=[f('llaves_cuello',0,-7,{dur:1}),f('llaves_cuello',s('llaves')+.02,-7,{dur:.8}),f('whoosh_quick',s('vuela'),-10),f('zoom_rayo',s('vuela')+.05,-17),f('apagar',s('apaga')+.12,-9),f('hiss',s('caliente')+.12,-14,{dur:1}),f('susto_golpe',s('caliente')+.1,-14),
f('inflar_cara',s('sopla'),-13,{dur:.7}),f('papel_vuela',s('cuaderno'),-12,{dur:.8}),f('ventilador',s('ventilador'),-8,{dur:1.2}),f('whoosh_air',s('ventilador')+.1,-15),
f('puerta_cruje',s('abre'),-7,{dur:.7}),f('vinilo_inicio',s('mama1')-.1,-17),f('parpadeo_cartoon',s('sillon')+.4,-11),f('parpadeo_cartoon',s('sillon')+.75,-11),f('papel_doblar',s('reves')+.1,-13,{dur:.5}),f('nariz_ding',e('m2',.02),-15),
f('hiss',s('toca')+.35,-19,{dur:.7}),f('latido',s('nada'),-14,{dur:1}),f('pop_soft',s('nada')+.5,-14),
f('clock_tick',s('veinte')+.05,-9),f('clock_tick',s('veinte')+.5,-9),f('pasos_caminar',s('llega'),-13,{dur:1}),f('risas_ninos',s('oye'),-22,{dur:1.2}),f('llavero_cae',s('saca')+.15,-13,{dur:.7}),f('latido',s('entiende'),-12,{dur:1}),
f('medalla_brillo',s('flash'),-13),f('llaves_cuello',s('cuenta')+.02,-13,{dur:1.3}),f('llaves_cuello',s('suena'),-3,{dur:1.3}),f('salto_banca',s('hijo1')+.05,-13),f('papel_vuela',s('hijo2'),-11,{dur:.7}),f('zoom_rayo',s('hijo2'),-19),
f('llaves_cuello',s('cuenta2'),-13,{dur:1.3}),f('puerta_cruje',s('abre2'),-7,{dur:.6}),f('parpadeo_cartoon',s('sillon2')+.4,-11),f('parpadeo_cartoon',s('sillon2')+.75,-11),f('papel_doblar',s('reves2')+.1,-13,{dur:.5}),f('nariz_ding',e('j4',.02),-14),
f('abrazo_calido',s('fin'),-12,{dur:1.6}),f('hiss',s('fin')+.35,-19,{dur:.7}),f('llaves_cuello',D-.55,-12,{dur:.5})];
const M=[['Carrera','comedia','hook'],['Descubierto','comedia','abre'],['Veinte años','emotivo','veinte'],['Uno dos tres','emotivo','flash'],['Ahora tú','alegria','suena']];
st.music={gain:-16,duck:true,boost:4,duckDb:-7,sections:M.map(([name,emocion,q],i)=>({name,emocion,from:s(q),to:i+1<M.length?s(M[i+1][2]):D}))};
fs.writeFileSync(P+'story.json',JSON.stringify(st,null,1));
console.log('duración',D,'planos',S.length,'medio',r2(D/S.length));console.log(S.map(s=>s[2]+' '+s[0]).join(' | '));
