import fs from "node:fs";
const P="isla/projects/yanosvamos/",R=f=>JSON.parse(fs.readFileSync(P+f,"utf8"));
const st=R("story.json"),r2=x=>+x.toFixed(2);
const GAP={n1:.12,n2:.2,t1:.2,n3:.22,j1:.3,m2:.12,n4:.25,n5:.4,j2:.25,m3:.35,n6:.2,j3:.3,m4:.35,n7:.35,j4:.2,h1:.4};
let t=.02;const A={},E={},W={};
for(const l of st.lines){if(l!==st.lines[0])t+=.72*(GAP[l.id]??.06);l.at=r2(t);A[l.id]=l.at;const j=R(`audio/${l.id}.json`);let en=false;W[l.id]=j.words.filter(w=>{if(w.w.startsWith("["))en=true;const q=en;if(w.w.endsWith("]"))en=false;return !q}).map(w=>({w:w.w,s:t+w.start}));t+=j.duration;E[l.id]=r2(t)}
const D=st.duration=r2(t+1.15),a=(id,o=0)=>r2(A[id]+o),e=(id,o=0)=>r2(E[id]+o);
const w=(id,p,o=0,n=0)=>{const x=W[id].filter(q=>q.w.replace(/[¡¿«]/g,"").startsWith(p))[n];if(!x)throw Error(id+" "+p+" "+W[id].map(q=>q.w));return r2(x.s+o)};
const S=[[0,'uno'],[a('n1',-.06),'dice'],[w('n1','y',-.05),'eterno'],[a('n2',-.1),'sala'],[w('n2','En',-.05),'puerta'],[w('n2','Y',-.05),'otravez'],[a('t1',-.1),'mejor'],[a('n3',-.1),'noche'],[w('n3','Caía',-.05),'nieve'],[w('n3','y',-.05),'dino'],
[a('j1',-.15),'ya'],[a('m2',-.06),'segundito'],[a('n4',-.12),'mueble'],[w('n4','eras',-.05),'mueble2'],[a('n5',-.2),'veinte'],[a('j2',-.12),'pregunta'],[a('m3',-.2),'deti'],[a('n6',-.1),'diente'],[w('n6','De',-.05,1),'dibujos'],[w('n6','De',-.05,2),'orgullo'],
[a('j3',-.15),'doshoras'],[a('m4',-.15),'cinco'],[w('m4','y',-.05),'vecina'],[a('n7',-.2),'ahora'],[a('j4',-.1),'despide'],[a('h1',-.25),'almohada'],[e('h1',.05),'fin']]

.map((s,i,x)=>[s[0],i+1<x.length?x[i+1][0]:D,s[1]]);
for(const s of S)if(s[1]-s[0]<.5||s[1]-s[0]>2.1)console.log("ojo duración",s[2],r2(s[1]-s[0]));
fs.writeFileSync(P+"shots.json",JSON.stringify({shots:S,at:A,end:E,duration:D}));
const s=n=>S.find(x=>x[2]===n)[0],f=(name,at,gain,x={})=>({name,at:r2(Math.max(0,at)),gain,...x});
st.caption_y=[{from:0,to:D,y:.76}];
const mus=M=>{st.music={gain:-16,duck:true,boost:4,duckDb:-7,sections:M.map(([name,emocion,q],i)=>({name,emocion,from:s(q),to:i+1<M.length?s(M[i+1][2]):D}))}};
st.banners=[{from:0,to:s('sala'),text:'CUANDO MAMÁ DECÍA «YA NOS VAMOS»',tone:'title',y:.1,scale:.8},{from:s('veinte'),to:s('pregunta'),text:'20 AÑOS DESPUÉS…',tone:'info',y:.115,scale:1.15},{from:s('fin'),to:D,text:'MÁNDASELO A TU MAMÁ',tone:'title',y:.1,scale:.75}];
st.yellow=['vamos!','ETERNIDAD.','mejor!','DINOSAURIOS.','segundito!','muebles.','años','ti,','diente.','dibujos.','orgullosa','vecina.','almohada.'];
st.sfx=[f('campanita_puerta',0,-11),f('whoosh_quick',.15,-11),f('pop_soft',s('dice')+.2,-11),f('riser',s('eterno'),-15,{dur:.9}),f('clock_tick_fuerte',s('eterno')+.2,-11),f('clock_tick_fuerte',s('eterno')+.6,-11),f('pop',s('sala')+.1,-10),f('pop_b',s('puerta')+.05,-10),f('pop_c',s('otravez')+.05,-10),f('resbalon_boing',s('otravez')+.4,-13),
f('vinilo_inicio',s('mejor'),-12),f('whoosh_air',s('noche')+.05,-11),f('campanadas_tres',s('noche')+.2,-16,{dur:.8}),f('nieve_pasos',s('nieve')+.05,-12,{dur:.8}),f('pisada_gigante',s('dino')+.05,-5),f('gemido_dragon',s('dino')+.3,-8,{dur:1.1}),f('susto_golpe',s('dino')+.25,-13),
f('drip',s('ya')+.1,-11),f('nariz_ding',s('segundito')+.4,-12),f('vinilo_inicio',s('mueble'),-13),f('tela_correr',s('mueble2')+.1,-11,{dur:.5}),f('linterna_click',s('mueble2')+.7,-7),f('clock_tick',s('veinte')+.1,-9),f('clock_tick',s('veinte')+.6,-9),f('clock_tick',s('veinte')+1.1,-9),
f('medalla_brillo',s('deti')+.2,-14),f('papel_vuela',s('diente')+.05,-12,{dur:.7}),f('camera_shutter',s('diente')+.35,-12),f('camera_shutter',s('dibujos')+.2,-12),f('abrazo_calido',s('orgullo'),-14,{dur:1.3}),f('medalla_brillo',s('orgullo')+.3,-15),
f('desinflar',s('cinco')+.1,-14,{dur:.7}),f('whoosh_quick',s('vecina')+.1,-10),f('susto_golpe',s('vecina')+.3,-12),f('pop_soft',s('ahora')+.1,-12),f('campanita_puerta',s('despide'),-12),f('parpadeo_cartoon',s('almohada')+.2,-11),f('pop',s('almohada')+.8,-10),f('ronquidos',s('fin')+.1,-10,{dur:.9}),f('risas_ninos',s('fin')+.45,-17,{dur:.6})];
mus([['Ya nos vamos','comedia','uno'],['Otra vez en la sala','persecucion','sala'],['Los dinosaurios','miedo','noche'],['Un segundito','comedia','ya'],['De ti','emotivo','pregunta'],['La vecina','comedia','cinco']]);

fs.writeFileSync(P+"story.json",JSON.stringify(st,null,1));
console.log("duración",D,"planos",S.length,"medio",r2(D/S.length));console.log(S.map(s=>s[2]+" "+s[0]).join(" | "));