// Montaje: tiempos de cada línea, planos (shots.json), marcador, efectos y música. Se puede repetir sin perder nada.
import fs from 'node:fs';
const P='isla/projects/copias/',R=f=>JSON.parse(fs.readFileSync(P+f,'utf8'));
const st=R('story.json'),r2=x=>+x.toFixed(2);
const GAP={m01:.05,m02:.1,j01:.12,n12:.22,j02:.08,m03:.15,n14:.4,n15:.35,a01:.12,n17:.1,j03:.12,n19:.4,n20:.15,a02:.55,j04:.15,a03:.12,n21:.12,j05:.08,m04:.15,n24:.25,n25:.18};
let t=.02;const A={},E={};
for(const l of st.lines){if(l!==st.lines[0])t+=GAP[l.id]??.06;l.at=r2(t);A[l.id]=l.at;const m=R(`audio/${l.id}.json`);t+=m.duration;E[l.id]=r2(t)}
const D=st.duration=r2(t+.12);const a=(id,o=0)=>r2(A[id]+o);
const SH=[['hook','n01',0],['hook2','n01',1.1],['yavoy','n02',-.04],['aparece','n02',2.0],['sale','n02',3.7],['uno1','n03',-.04],['uno2','n03',2.4],
['tio1','n04',-.03],['tio2','n04',2.22],['papa1','n05',-.03],['papa1b','n05',1.42],['papa2','n05',2.6],['plom1','n06',-.03],['plom2','n06',.6],['plom3','n06',1.68],['mama1','n07',-.03],['mama2','n07',1.15],
['feliz','n08',-.03],['siete','n08',1.36],['doce','n08',2.76],['quince','n08',3.98],['nota','n09',-.03],['nevera','n09',1.85],['abraza','n10',-.03],['rico','m01',-.05],['celos','n11',-.03],
['comer','m02',-.08],['yavoy2','j01',-.06],['nuevo','n12',-.2],['mesa1','n13',-.03],['mesa2','n13',.92],['real','j02',-.04],['verdad1','m03',-.08],['verdad2','m03',1.36],['duele','n14',-.3],
['flor','n15',-.22],['sigue1','n15',1.4],['sigue2','n15',2.95],['cruza','n16',-.03],['toca','n16',.88],['abre','n16',1.84],['puntual','a01',-.05],
['flores1','n17',-.05],['flores2','n17',1.18],['dos','n17',2.26],['hace','n18',-.03],['dijo','n18',2.15],['primero','n19',-.2],['vio','n20',-.08],['daflor','n20',.84],['desap','n20',1.66],
['espera','a02',-.35],['sabias','j04',-.08],['claro1','a03',-.06],['claro2','a03',1.4],['platos','n21',-.05],['van1','n21',1.08],['van2','n21',2.4],['doce2','n22',-.03],
['cocino','n23',-.03],['ven','j05',-.05],['voy','m04',-.08],['dosm','n24',-.15],['sentada','n24',1.98],['papa40','n25',-.1]];
const S=SH.map(([n,l,o],i)=>[i?a(l,o):0,0,n]);S.forEach((s,i)=>s[1]=i+1<S.length?S[i+1][0]:D);
for(const s of S)if(s[1]-s[0]<.6||s[1]-s[0]>2.4)console.log('ojo duración',s[2],r2(s[1]-s[0]));
fs.writeFileSync(P+'shots.json',JSON.stringify({shots:S,at:A,end:E,duration:D},null,0));
const s0=n=>S.find(s=>s[2]===n)[0];
const JCc='👥 COPIAS DE JC';
st.hud=[{from:0,to:s0('tio1'),left:JCc,right:'23'},{from:s0('tio1'),to:s0('papa1'),left:'👥 COPIAS DEL TÍO',right:'1'},{from:s0('papa1'),to:s0('plom1'),left:'👥 COPIAS DE PAPÁ',right:'4'},
{from:s0('plom1'),to:s0('mama1'),left:'👥 DEL PLOMERO',n0:80,n1:300},{from:s0('mama1'),to:s0('feliz'),left:'👥 COPIAS DE MAMÁ',right:'0'},{from:s0('feliz'),to:a('n12',-.05),left:JCc,right:'23'},
{from:a('n12',-.05),to:s0('hace'),left:JCc,right:'24'},{from:s0('hace'),to:s0('primero'),left:JCc,right:'0'},{from:s0('primero'),to:s0('vio'),left:JCc,right:'1'},{from:s0('vio'),to:a('n20',1.95),left:JCc,right:'24'},{from:a('n20',1.95),to:s0('van1'),left:JCc,right:'23'},
{from:s0('van1'),to:s0('doce2'),left:JCc,n0:23,n1:2},{from:s0('doce2'),to:s0('voy'),left:JCc,right:'1'},{from:s0('voy'),to:s0('dosm')+.3,left:'👥 COPIAS DE MAMÁ',right:'0'},{from:s0('dosm')+.3,to:s0('papa40'),left:'👥 COPIAS DE MAMÁ',right:'1'},{from:s0('papa40'),to:D,left:'👥 COPIAS DE PAPÁ',right:'40'}];
st.banners=[{from:0,to:s0('yavoy'),text:'HAY 23 COPIAS DE MÍ 😳',tone:'title',y:.115,scale:.84}];
st.caption_y=[{from:0,to:D,y:.7}];
st.names=['JC'];
st.yellow=['veintitrés','copias','voy»','voy!','voy.','otro','uno','flor.','abdominales.','sofá.','Trescientas','tarde.','Cero.','basura.','tarea.','nota,','rico!','Veinticuatro.','silla.','verdad','nunca','flor…','abuela.','domingos.','dos.','domingo?».','primero','desapareció.','esperaba.','platos.','mamás.','sentada.','cuarenta.'];
const f=(name,at,gain,x={})=>({name,at:r2(Math.max(0,at)),gain,...x});
const pops=(n0,n,paso,g)=>Array.from({length:n},(_,i)=>f(i%2?'pop_b':'pop',n0+i*paso,g));
st.sfx=[f('amb_patio',0,-30,{dur:s0('yavoy')}),f('risas_ninos',0,-21,{dur:1.6}),f('pop',.05,-10),f('whoosh_quick',s0('hook2'),-14),f('pop',a('n02',2.9),-7),f('pasos_correr',s0('sale'),-14,{dur:.9}),
f('pajaros_manana',s0('uno1'),-24,{dur:3.5}),f('pasos_caminar',s0('uno1'),-17,{dur:2.2}),f('pesas_caen',s0('tio1')+.5,-15),f('medalla_brillo',s0('tio2')+.15,-12),f('drip',s0('papa1')+.05,-9),f('clang',s0('papa1')+1.55,-15),f('resbalon_boing',s0('papa2')+.1,-18),
f('toc_toc_toc',s0('plom1'),-12,{dur:.6}),f('estampida_pequena',s0('plom2'),-13,{dur:1.6}),f('clock_tick',s0('plom3')+.1,-10),f('clock_tick',s0('plom3')+.55,-10),f('sello',a('n07',.72),-10),f('whoosh_quick',s0('mama2'),-14),
f('tarareo',s0('feliz'),-20,{dur:1.3}),f('papel_crujido',s0('siete')+.1,-13,{dur:.6}),f('lapiz_escribir',s0('doce'),-11,{dur:1}),f('splash',s0('quince')+.1,-15),f('medalla_brillo',s0('nota')+.7,-12),f('papel_nota',s0('nevera')+.5,-10),f('abrazo_calido',s0('abraza'),-15),f('olfateo',s0('rico')+.05,-13,{dur:.7}),
f('megafono',s0('comer'),-22,{dur:.5}),f('pop',a('n12',-.05),-5),f('estampida_pequena',s0('mesa1')-.1,-17,{dur:1.2}),f('pop_soft',s0('mesa2')+.3,-10),f('latido',s0('verdad2'),-13,{dur:1.6}),f('susto_golpe',s0('duele')+.28,-17),
f('pajaros_manana',s0('flor'),-22,{dur:4.5}),f('pop_soft',a('n15',2.2),-9),f('pasos_caminar',s0('sigue1'),-15,{dur:1.5}),f('whoosh_short',s0('sigue2'),-15),f('pasos_caminar',s0('cruza'),-15,{dur:.9}),f('toc_toc_toc',s0('toca')+.1,-8,{dur:.8}),f('puerta_cruje',s0('abre')-.05,-13,{dur:.9}),
f('campanita_puerta',s0('flores1'),-21),f('telefono_timbre',s0('hace')-.02,-19,{dur:.7}),f('riser',s0('dijo'),-22,{dur:.9}),f('pop',s0('primero')+.12,-10),f('susto_golpe',s0('vio')+.1,-19),f('papel_doblar',s0('daflor')+.1,-22,{dur:.6}),f('pop_soft',a('n20',1.95),-5),f('medalla_brillo',a('n20',2.1),-19),
f('risas_pueblo',s0('claro2'),-29,{dur:1.5}),f('splash',s0('platos')+.1,-19),f('vaso_cae',s0('platos')+.75,-24),...pops(s0('van1')+.1,9,.16,-10),f('papel_crujido',s0('van2')+.05,-14,{dur:.5}),f('pop_b',s0('van2')+.75,-7),f('lapiz_escribir',s0('doce2')+.1,-12,{dur:1.2}),
f('olla',s0('cocino'),-17,{dur:1.2}),f('pop',a('n24',.12),-6),f('suspiro_papel',s0('sentada')+.3,-18),f('pop_c',s0('papa40')+.05,-8),...pops(s0('papa40')+.6,5,.12,-11),f('amb_patio',s0('papa40'),-28,{dur:D-s0('papa40')})];
const M=[['Copias','comedia','hook'],['Pueblo','comedia','tio1'],['Perfecto','alegria','feliz'],['Celos','intriga','nota'],['Cena','persecucion','comer'],['Verdad','triste','verdad1'],['Sigo','intriga','flor'],['Abuela','emotivo','abre'],['Primero','triste','hace'],['Flor','emotivo','vio'],['Platos','alegria','claro1'],['Mamá','emotivo','dosm'],['Remate','remate','papa40']];
st.music={gain:-16,duck:true,boost:4,duckDb:-7,sections:M.map(([name,emocion,s],i)=>({name,emocion,from:s0(s),to:i+1<M.length?s0(M[i+1][2]):D}))};
fs.writeFileSync(P+'story.json',JSON.stringify(st,null,1));
console.log('duración',D,'planos',S.length,'medio',r2(D/S.length));console.log(S.map(s=>s[2]+' '+s[0]).join(' | '));
