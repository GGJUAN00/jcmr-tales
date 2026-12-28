import fs from 'node:fs';
const P='isla/projects/control/',R=f=>JSON.parse(fs.readFileSync(P+f,'utf8'));
const st=R('story.json'),r2=x=>+x.toFixed(2);
const GAP={h1:.02,j1:.22,n2:.18,h2:.12,n3:.3,n4:.45,h3:.25,n5:.5,n6:1.75,a1:.3,j2:.55,a2:.22};
let t=.02;const A={},E={},W={};
for(const l of st.lines){if(l!==st.lines[0])t+=GAP[l.id]??.06;l.at=r2(t);A[l.id]=l.at;const j=R(`audio/${l.id}.json`);W[l.id]=j.words.filter(w=>!/[\[\]]/.test(w.w)&&!(l.id==='h2'&&w.end-w.start<.01)).map(w=>({w:w.w,s:t+w.start}));t+=j.duration;E[l.id]=r2(t)}
const D=st.duration=r2(t+1.9),a=(id,o=0)=>r2(A[id]+o),e=(id,o=0)=>r2(E[id]+o);
const w=(id,p,o=0)=>{const x=W[id].find(q=>q.w.startsWith(p));if(!x)throw Error(id+' '+p);return r2(x.s+o)};
const S=[[0,'hook'],[w('n1','control',-.05),'cable'],[a('h1',-.05),'gane'],[w('h1','¡Gané!',.82),'tele1'],[a('j1',.45),'crack'],[a('n2'),'gol'],[w('n2','Era',-.05),'tele2'],[a('h2',-.05),'seis'],[a('h2',1.45),'seis2'],
[a('n3',-.1),'dias1'],[w('n3','todas',-.02),'dias2'],[w('n3','Y',-.12),'verdad'],[w('n3','le',.25),'enchufe'],
[a('n4',-.2),'quince'],[w('n4','te',-.05),'mudas'],[w('n4','Y',-.05),'caja'],[w('n4','está',-.1),'saca'],[w('n4','Con',-.08),'nota'],
[a('h3',-.1),'lee'],[w('h3','no',.0),'escribe'],[w('h3','Pero',-.1),'nota2'],[w('h3','ya',.0),'llora'],
[a('n5',-.25),'movil'],[w('n5','sola',-.05),'pantalla'],[e('n5',.25),'toc'],[e('n5',1.0),'abre'],[a('n6',-.05),'alto'],[w('n6','alto',.1),'alto2'],
[a('a1',-.12),'toma'],[w('a1','Este',.05),'toma2'],[a('j2',-.35),'jala'],[w('j2','¿y',-.05),'jala2'],[a('a2',-.1),'gano'],[e('a2',.05),'fin']]
.map((s,i,x)=>[s[0],i+1<x.length?x[i+1][0]:D,s[1]]);
for(const s of S)if(s[1]-s[0]<.5||s[1]-s[0]>2.3)console.log('ojo duración',s[2],r2(s[1]-s[0]));
fs.writeFileSync(P+'shots.json',JSON.stringify({shots:S,at:A,end:E,duration:D}));
const s=n=>S.find(x=>x[2]===n)[0];
st.banners=[{from:0,to:s('tele1'),text:'EL CONTROL DESCONECTADO',tone:'title',y:.1,scale:.8},{from:s('quince'),to:s('caja'),text:'15 AÑOS DESPUÉS…',tone:'info',y:.115,scale:1.15},{from:s('fin')+.25,to:D,text:'MÁNDASELO A TU HERMANO',tone:'title',y:.1,scale:.85}];
st.caption_y=[{from:0,to:D,y:.72}];
st.yellow=['desconectado.','¡Gané!','crack.','gol.','carreras.','sesenta','siete','cero!','nunca','verdad.','después,','control.','nota.','conectado.','juegas','conmigo.','¿jugamos?','alto','tuyo.','cable?','gano','yo.'];
const f=(name,at,gain,x={})=>({name,at:r2(Math.max(0,at)),gain,...x});
st.sfx=[f('consola_encender',.02,-14,{dur:1}),f('whoosh_quick',s('cable'),-13),f('nariz_ding',w('n1','desconectado.',.45),-13),f('salto_banca',s('gane'),-13),f('gritos_ninos',s('gane')+.1,-24,{dur:1.5}),f('susto_golpe',s('tele1'),-20),
f('parpadeo_cartoon',s('crack')+.5,-12),f('resbalon_boing',s('gol')+.15,-15),f('crowd_cheer',s('gol')+.9,-22,{dur:1}),f('vinilo_inicio',s('tele2'),-14),f('pop',s('seis'),-12),f('pop_b',s('seis')+.5,-14),f('pop_c',s('seis')+.95,-14),f('whoosh_short',s('seis2'),-14),
f('pajaros_manana',s('dias1'),-20,{dur:1.6}),f('ronquidos',s('dias2'),-18,{dur:1.2}),f('latido',s('enchufe'),-14,{dur:.9}),
f('clock_tick',s('quince')+.05,-10),f('clock_tick',s('quince')+.55,-10),f('cremallera',s('mudas')+.1,-18,{dur:.6}),f('caja_abre',s('caja'),-9),f('papel_crujido',s('caja')+.45,-15,{dur:.6}),f('medalla_brillo',s('saca')+.1,-10),f('papel_doblar',s('nota'),-9,{dur:.7}),
f('lapiz_escribir',s('escribe'),-13,{dur:1}),f('latido',s('llora'),-15,{dur:1}),f('click',s('pantalla')+.25,-9),f('whoosh_air',s('pantalla')+.7,-15),f('toc_toc_toc',s('toc')+.02,-6,{dur:.9}),f('puerta_cruje',s('abre'),-10,{dur:.7}),f('pisada_gigante',s('alto')+.05,-13),f('resbalon_boing',s('alto2')+.1,-17),
f('whoosh_quick',s('toma2'),-15),f('deslizar_cama',s('jala'),-16,{dur:.4}),f('susto_golpe',s('jala2')+.1,-13),f('nariz_ding',s('gano')+1.0,-11),f('consola_encender',s('fin'),-13,{dur:1}),f('abrazo_calido',s('fin')+.2,-13,{dur:1.6})];
const M=[['Juego','comedia','hook'],['Vacaciones','calma','dias1'],['Años después','emotivo','quince'],['Reencuentro','emotivo','toc'],['Revancha','alegria','toma']];
st.music={gain:-16,duck:true,boost:4,duckDb:-7,sections:M.map(([name,emocion,q],i)=>({name,emocion,from:s(q),to:i+1<M.length?s(M[i+1][2]):D}))};
fs.writeFileSync(P+'story.json',JSON.stringify(st,null,1));
console.log('duración',D,'planos',S.length,'medio',r2(D/S.length));console.log(S.map(s=>s[2]+' '+s[0]).join(' | '));
