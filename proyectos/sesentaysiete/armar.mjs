import fs from 'node:fs';
const P='isla/projects/sesentaysiete/',R=f=>JSON.parse(fs.readFileSync(P+f,'utf8'));
const st=R('story.json'),r2=x=>+x.toFixed(2);
const GAP={b01:.05,m01:.05,k01:.05,n11:.18,a01:.22,n12:.2,v01:.35,a02:.35,n14:.45,n15:.35,n18:.2,g01:.15,j01:.3,n19:.3,g02:.05};
let t=.02;const A={},E={};
for(const l of st.lines){if(l!==st.lines[0])t+=GAP[l.id]??.06;l.at=r2(t);A[l.id]=l.at;t+=R(`audio/${l.id}.json`).duration;E[l.id]=r2(t)}
const D=st.duration=r2(t+.12),a=(id,o=0)=>r2(A[id]+o);
const SH=[['hook','n01',0],['hook2','n01',1.66],['regla1','n02',-.04],['regla2','n02',1.75],['cajon1','n03',-.04],['cajon2','n03',2.24],['apl1','n04',-.04],['apl2','n04',2.2],['mart1','n05',-.04],['mart2','b01',-.05],
['papa1','n06',-.04],['papa2','n06',1.15],['justo1','n07',-.04],['justo2','n07',2.72],['justo3','n07',3.76],['genial','n08',-.04],['bus','n08',1.36],['director','n08',2.8],['sopa1','n08',4.38],['sopa2','m01',.4],
['esc1','n09',-.04],['esc2','n09',1.12],['rec1','n10',-.04],['rec2','n10',.98],['cuidado','k01',-.05],['solo','n11',-.16],['senta','n11',.88],['misma','n11',2.48],['primera','a01',-.12],
['lado','n12',-.12],['domino','n12',1.6],['ojos','n12',2.98],['paso','n13',-.04],['paso2','n13',1.2],['duele','v01',-.25],['rapido','a02',-.2],['flash','n14',-.3],['exam1','n15',-.25],['exam2','n15',1.48],
['doce','n16',-.04],['corri','n16',.6],['cama','n16',1.5],['cajon3','n17',-.04],['nina1','n18',-.12],['nina2','n18',1.76],['nina3','g01',-.08],['abuela','j01',-.2],['guardo1','n19',-.18],['guardo2','n19',1.86],['gol','n20',-.04],['corre1','g02',-.03],['corre2','g02',1.46],['otro1','n21',-.04],['otro2','n21',1.65]];
const S=SH.map(([n,l,o],i)=>[i?a(l,o):0,0,n]);S.forEach((s,i)=>s[1]=i+1<S.length?S[i+1][0]:D);
for(const s of S)if(s[1]-s[0]<.6||s[1]-s[0]>2.45)console.log('ojo duración',s[2],r2(s[1]-s[0]));
fs.writeFileSync(P+'shots.json',JSON.stringify({shots:S,at:A,end:E,duration:D}));
const s0=n=>S.find(s=>s[2]===n)[0],J='🎂 EDAD DE JC',B='🎂 EDAD DE ABUELA';
const H=[['hook',J,'67'],['regla1',J,'12'],['+regla2',.62,J,'67'],['cajon1',B,'67'],['apl1','🎂 EL APLICADO','99'],['mart1','🎂 EDAD DE MARTÍN','2'],['papa1','🎂 EDAD DE PAPÁ','4'],['justo1','🎂 LA EDAD IDEAL','12'],['justo2',J,'12'],['justo3',J,'67'],['misma','🎂 LOS DOS','67'],['duele',J,'67'],['rapido',B,'67'],['flash',J,'12'],['exam1',J,'67'],['exam2',J,'12'],['nina1','🎂 LA NIÑA NUEVA','¿?'],['abuela',B,'12'],['gol','⚽ JC 0','ABUELA 9'],['corre1',B,'12'],['otro1',J,'12']]
.map(h=>h[0][0]==='+'?{from:r2(s0(h[0].slice(1))+h[1]),left:h[2],right:h[3]}:{from:s0(h[0]),left:h[1],right:h[2]});
st.hud=H.map((h,i)=>({from:h.from,to:i+1<H.length?H[i+1].from:D,left:h.left,right:h.right}));
st.banners=[{from:0,to:s0('regla1'),text:'SAQUÉ 67… Y TENGO 67 AÑOS 😳',tone:'title',y:.115,scale:.82}];
st.caption_y=[{from:0,to:1.68,y:.545},{from:1.68,to:D,y:.7}];
st.yellow=['sesenta','siete,','siete','años!','nota','edad','despiertas.','esconde','noventa','nueve.','permiso.','dos.','Cuatro.','copió.','doce.','fallar.','señor.','JC?','cuarenta','minutos.','siete.','vez?','trampa','dominó.','abiertos.','mismo','paso.','rápido.','necesario.','¡Doce!','vacía.','cajón.','niña','lentes.','moño.','rodillas?','¿Abuela?','doce','conmigo.','nueve','cero.','rápida','concentrar.'];
const f=(name,at,gain,x={})=>({name,at:r2(Math.max(0,at)),gain,...x}),s=s0;
st.sfx=[f('susto_golpe',.05,-15),f('baston_toc',s('hook2')+.3,-9),f('baston_toc',s('hook2')+1.2,-10),f('amb_salon',s('regla1'),-27,{dur:1.8}),f('papel_nota',s('regla1')+.1,-10),f('ronquidos',s('regla2'),-20,{dur:.6}),f('pop',s('regla2')+.62,-6),f('medalla_brillo',s('regla2')+.7,-17),
f('deslizar_cama',s('cajon1')+.5,-18,{dur:.8}),f('papel_crujido',s('cajon1')+.9,-14,{dur:.6}),f('puerta_cierra',s('cajon2')+.1,-20),f('medalla_brillo',s('apl1')+.9,-14),f('ronquidos',s('apl2'),-12,{dur:1.6}),f('papel_nota',s('mart1')+1.2,-11),f('bebe_risa',s('mart1')+.2,-20,{dur:1}),f('resbalon_boing',s('mart2')+.05,-19),
f('pato_cuac',s('papa1')+.65,-15),f('pop_soft',s('papa2')+.05,-11),f('risas_ninos',s('justo1'),-20,{dur:2.2}),f('lapiz_escribir',s('justo1')+.6,-15,{dur:1}),f('papel_nota',s('justo2')+.1,-12),f('pop',s('justo3')+.05,-7),
f('silbido_abuela',s('genial'),-20,{dur:1.2}),f('motor_bus',s('bus'),-18,{dur:1.4}),f('sello',s('director')+.6,-13),f('olla',s('sopa1'),-18,{dur:1.2}),f('baston_toc',s('esc1')+.2,-8),f('baston_toc',s('esc1')+.75,-8),f('clock_tick',s('esc2')+.1,-8),f('clock_tick',s('esc2')+.5,-8),f('pasos_correr',s('esc2')+.3,-13,{dur:.9}),
f('timbre_escuela',s('rec1'),-20,{dur:.8}),f('gritos_ninos',s('rec1'),-24,{dur:3}),f('whoosh_air',s('cuidado')+.05,-9),f('bonk_metal',s('cuidado')+.55,-16),f('suspiro_papel',s('solo')+.4,-15),f('pajaros_manana',s('solo'),-26,{dur:5}),f('pasitos_pantuflas',s('senta'),-13,{dur:1}),f('nariz_ding',s('misma')+.7,-13),
f('baston_toc',s('lado')+.25,-10),f('baston_toc',s('lado')+.9,-10),f('click',s('domino')+.35,-6),f('click',s('domino')+.75,-6),f('ronquidos',s('ojos')+.3,-13,{dur:1.3}),f('baston_toc',s('paso')+.3,-13),f('baston_toc',s('paso')+.9,-13),f('baston_toc',s('paso2')+.3,-13),f('baston_toc',s('paso2')+.9,-13),
f('latido',s('rapido')+.1,-16,{dur:1.6}),f('pasos_correr',s('flash'),-13,{dur:1.6}),f('lapiz_escribir',s('exam1'),-10,{dur:1.4}),f('sello',s('exam2')+.35,-9),f('pop',s('doce')+.05,-7),f('pasos_correr',s('corri'),-12,{dur:.9}),f('puerta_cruje',s('cama')-.05,-13,{dur:.8}),f('susto_golpe',s('cama')+.75,-19),f('deslizar_cama',s('cajon3')+.1,-16,{dur:.6}),f('riser',s('cajon3')+.8,-22,{dur:1.2}),
f('gritos_ninos',s('nina1'),-26,{dur:3}),f('ojos_pop',s('nina2')+.1,-12),f('medalla_brillo',s('nina2')+.85,-13),f('llaves_cuello',s('nina3')+.05,-12,{dur:.8}),f('whoosh_quick',s('abuela'),-15),f('abrazo_calido',s('guardo2')+.2,-16),f('papel_nota',s('guardo1')+.2,-11),
f('pistoletazo',s('gol')+.25,-19),f('crowd_cheer',s('gol')+.6,-17,{dur:1.3}),f('pasos_correr',s('corre1'),-13,{dur:3}),f('risas_ninos',s('corre1'),-19,{dur:2.6}),f('lapiz_escribir',s('otro1'),-12,{dur:1.5}),f('clock_tick',s('otro2')+.3,-10),f('clock_tick',s('otro2')+.8,-10),f('riser',D-.9,-20,{dur:.9})];
const M=[['Gancho','comedia','hook'],['Notas','comedia','apl1'],['Genial','alegria','genial'],['Escalera','intriga','esc1'],['Solo','triste','solo'],['Lecciones','comedia','lado'],['Paso','emotivo','paso'],['Flash','triste','flash'],['Examen','aventura','exam1'],['Cama','tension','cama'],['Nina','intriga','nina1'],['Abuela','asombro','abuela'],['Doce','emotivo','guardo1'],['Gol','alegria','gol'],['Otro','remate','otro1']];
st.music={gain:-16,duck:true,boost:4,duckDb:-7,sections:M.map(([name,emocion,q],i)=>({name,emocion,from:s0(q),to:i+1<M.length?s0(M[i+1][2]):D}))};
fs.writeFileSync(P+'story.json',JSON.stringify(st,null,1));
console.log('duración',D,'planos',S.length,'medio',r2(D/S.length));console.log(S.map(s=>s[2]+' '+s[0]).join(' | '));
