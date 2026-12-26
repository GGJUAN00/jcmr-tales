// Montaje: tiempos de cada línea, planos (shots.json), marcador, efectos y música. Se puede repetir sin perder nada.
import fs from 'node:fs';
const P='isla/projects/papahijo/',R=f=>JSON.parse(fs.readFileSync(P+f,'utf8'));
const st=R('story.json'),r2=x=>+x.toFixed(2);
const GAP={n08:.12,p01:.18,j01:.12,p02:.2,n09:.15,j02:.08,p03:.1,n10:.1,n14:.08,n15:.2,n16:.2,p04:.15,j03:.3,p05:.2,n17:.62,n18:.18,n19:.15,n20:.12,p06:.25,n21:.2};
let t=.02;const A={},E={};
for(const l of st.lines){if(l!==st.lines[0])t+=GAP[l.id]??.06;l.at=r2(t);A[l.id]=l.at;const m=R(`audio/${l.id}.json`);t+=m.duration;E[l.id]=r2(t)}
const D=st.duration=r2(t+.12);const a=(id,o=0)=>r2(A[id]+o);
const SH=[['hook','n01',0],['hook2','n02',-.05],['duelo','n02',1.55],['pierde','n0r',-.05],['pista','n0r',1.12],['corb1','n03',0],['corb2','n03',1.6],
['abu1','n04',0],['abu2','n04',1.72],['tio1','n05',0],['tio2','n05',1.4],['mama1','n06',0],['mama2','n06',2.0],['jc412','n07',0],['nevera','n07',2.2],['manana','n08',0],
['cielo','p01',-.08],['azul','j01',-.05],['perdi1','p02',-.05],['perdi2','p02',1.3],
['raro','n09',-.05],['micro','n09',.6],['corb3','n09',2.52],['dormir','j02',-.04],['cinco','p03',-.05],
['broc1','n10',-.02],['broc2','n10',1.05],['cuarto1','n10',2.05],['cuarto2','n10',3.4],['tienda1','n10',4.98],['tienda2','n10',6.3],
['rey','n11',0],['tel1','n11',1.2],['jefe1','n12',0],['cuentas','n12',.9],['gotera','n12',2.02],['jefe2','n12',2.82],['tareas','n13',0],['cansado','n13',2.25],
['hechas','n14',0],['ultima','n14',1.15],['zoom','n14',3.08],['jugar','n15',-.1],['jugar_jc','n15',1.0],
['corre','n16',-.12],['reloj','n16',.88],['piso','n16',2.3],['naves','n16',3.5],['pide','p04',-.08],['sabias','j03',-.2],['tiempo','p05',-.12],['hijos_si','p05',1.88],['silencio','p05',2.95],
['proposito','n17',-.08],['apaga','n18',-.08],['juegan1','n18',.92],['juegan2','n18',2.05],['ocho','n19',-.06],['suena','n19',2.25],['mira1','n20',-.04],['mira2','n20',1.18],
['cinco4a','p06',-.12],['cinco4b','p06',1.85],['eco1','n21',-.1],['eco2','n21',2.05],['ocho_veces','n22',-.03],['loop','n22',1.28]];
const S=SH.map(([n,l,o],i)=>[i?a(l,o):0,0,n]);S.forEach((s,i)=>s[1]=i+1<S.length?S[i+1][0]:D);
for(const s of S)if(s[1]-s[0]<.45)console.log('plano corto',s);
fs.writeFileSync(P+'shots.json',JSON.stringify({shots:S,at:A,end:E,duration:D},null,0));
const s0=n=>S.find(s=>s[2]===n)[0],s1=n=>S.find(s=>s[2]===n)[1];
const H=24*3600;
st.hud=[
{from:0,to:s0('abu1'),left:'👶 HIJO: PAPÁ',c0:H,c1:H-9},
{from:s0('abu1'),to:s0('tio1'),left:'👶 HIJA: ABUELA',c0:19*3600+722,c1:19*3600+718},
{from:s0('tio1'),to:s0('mama1'),left:'👶 HIJO: TÍO',c0:7*3600+65,c1:7*3600+62},
{from:s0('mama1'),to:s0('jc412'),left:'👑 MAMÁ',right:'INVICTA'},
{from:s0('jc412'),to:s0('cielo'),left:'👶 HIJO: JC',right:'412 VECES'},
{from:s0('corb3'),to:s0('rey'),left:'👶 HIJO: PAPÁ',c0:H,c1:14*3600},
{from:s0('rey'),to:s0('tareas'),left:'👔 PAPÁ: JC',c0:13*3600,c1:6*3600},
{from:s0('tareas'),to:s1('hechas'),left:'📋 TAREAS',n0:12,n1:46,total:47},
{from:s0('ultima'),to:s0('corre'),left:'📋 TAREAS',n0:46,n1:46,total:47},
{from:s0('corre'),to:s0('proposito'),left:'👶 HIJO: PAPÁ',c0:600,c1:576},
{from:s0('apaga'),to:s0('ocho'),left:'👶 HIJO: PAPÁ',c0:560,c1:0},
{from:s0('eco1'),to:D,left:'👶 HIJO: PAPÁ',c0:H,c1:H-7}];
st.banners=[{from:0,to:s0('duelo'),text:'MI PAPÁ ES MI HIJO HOY 😳',tone:'title',y:.115,scale:.84}];
st.caption_y=[{from:0,to:D,y:.7}];
st.names=['JC'];
st.yellow=['hijo','razón','lista','perdió','corbata','perro','llaves','invicta','cuatrocientas','verde','azul','perdí','microondas','brócoli','cama','cereal','rey','teléfono','jefe','tareas','recreos','tres','jugar','diez','papá?','propósito','mejores','ocho','cinco'];
const f=(name,at,gain,x={})=>({name,at:r2(Math.max(0,at)),gain,...x});
st.sfx=[f('amb_patio',0,-30,{dur:s0('micro')}),f('pajaros_manana',s0('duelo'),-26,{dur:4}),
f('helice_gorra',0,-13,{dur:1.6}),f('pop',s0('hook2')+.1,-12),f('lapiz_escribir',s0('pista')+.15,-13,{dur:.8}),f('whoosh_quick',s0('duelo'),-15),f('corbata_vuela',s0('corb1')+1.1,-9),f('pop_b',s0('corb2')+.15,-11),
f('risas_ninos',s0('abu2')+.2,-22,{dur:1.4}),f('ladrido',s0('tio1')+.5,-12),f('llavero_cae',s0('tio2')+.4,-11),f('medalla_brillo',s0('mama1')+.3,-13),f('susto_golpe',s0('mama2')+.05,-13),
f('lapiz_escribir',s0('nevera'),-12,{dur:1}),f('riser',s0('manana'),-20,{dur:.9}),f('whoosh_air',s0('cielo'),-15),f('vinilo_inicio',s0('perdi1')+.1,-19,{dur:.8}),f('corbata_vuela',s0('perdi2')+.05,-8),
f('microondas_beep',s0('micro')+.2,-13),f('sello',s0('corb3')+.75,-11),f('whoosh_quick',s0('dormir'),-13),f('resbalon_boing',s0('cinco')+.1,-17),
f('pop_soft',s0('broc1')+.3,-10),f('papel_crujido',s0('broc2')+.05,-15,{dur:.7}),f('deslizar_cama',s0('cuarto2'),-13,{dur:1.3}),f('amb_tienda',s0('tienda1'),-24,{dur:s0('rey')-s0('tienda1')}),f('susto_golpe',s0('tienda1')+.35,-15),f('medalla_brillo',s0('tienda2'),-15),
f('telefono_timbre',s0('tel1')+.05,-9,{dur:1.15}),f('telefono_timbre',s0('jefe1'),-15,{dur:.8}),f('papel_crujido',s0('cuentas')+.1,-12),f('drip',s0('gotera')+.15,-6),f('drip',s0('gotera')+.55,-8),f('telefono_timbre',s0('jefe2')+.05,-10,{dur:1}),
f('papel_vuela',s0('tareas')+.05,-13),f('clock_tick',s0('tareas')+.9,-14),f('resbalon_boing',s0('cansado')+.1,-18),f('lapiz_escribir',s0('hechas'),-12,{dur:.9}),f('latido',s0('zoom'),-13,{dur:1.6}),f('pop_soft',s0('jugar')+.1,-14),
f('pasos_correr',s0('corre'),-13,{dur:.95}),f('clock_tick',s0('reloj')+.1,-10),f('clock_tick',s0('reloj')+.8,-10),f('coin_cling',s0('naves')+.2,-24),f('abrazo_calido',s0('proposito'),-17),
f('apagar',s0('apaga')+.3,-11),f('risas_ninos',s0('juegan1'),-19,{dur:2.2}),f('whoosh_air',s0('juegan2'),-17),
f('corbata_vuela',s0('ocho')+.7,-9),f('telefono_timbre',s0('suena')+.1,-9,{dur:1.4}),f('telefono_timbre',s0('mira1')+.1,-17,{dur:1.6}),f('vinilo_inicio',s0('cinco4b'),-19,{dur:.8}),
f('corbata_vuela',s0('eco1')+.5,-9),f('risas_pueblo',s0('eco2'),-23,{dur:2}),f('helice_gorra',s0('loop')-.1,-14,{dur:1.3}),f('amb_patio',s0('ocho'),-28,{dur:D-s0('ocho')})];
const M=[['Regla','comedia','hook'],['Invicta','comedia','mama1'],['Duelo','tension','manana'],['Reyes','comedia','raro'],['Tareas','persecucion','tel1'],['Última','triste','ultima'],['Carrera','climax','corre'],['Juegas','emotivo','piso'],['Juegan','alegria','apaga'],['Ocho','intriga','suena'],['Remate','remate','eco1']];
st.music={gain:-16,duck:true,boost:4,duckDb:-7,sections:M.map(([name,emocion,s],i)=>({name,emocion,from:s0(s),to:i+1<M.length?s0(M[i+1][2]):D}))};
fs.writeFileSync(P+'story.json',JSON.stringify(st,null,1));
console.log('duración',D,'planos',S.length,'medio',r2(D/S.length));console.log(S.map(s=>s[2]+' '+s[0]).join(' | '));
