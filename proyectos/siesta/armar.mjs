import fs from "node:fs";
const P="isla/projects/siesta/",R=f=>JSON.parse(fs.readFileSync(P+f,"utf8"));
const st=R("story.json"),r2=x=>+x.toFixed(2);
const GAP={n2:.15,n3:.15,n4:.18,n5:.3,p1:.18,j1:.15,p2:.2,j2:.15,p3:.25,n6:.3,n7:.25,n8:.2,j3:.3,h1:.3,j4:.4};
let t=.02;const A={},E={},W={};
for(const l of st.lines){if(l!==st.lines[0])t+=GAP[l.id]??.08;l.at=r2(t);A[l.id]=l.at;const j=R(`audio/${l.id}.json`);let en=false;W[l.id]=j.words.filter(w=>{if(w.w.startsWith("["))en=true;const q=en;if(w.w.endsWith("]"))en=false;return !q}).map(w=>({w:w.w,s:t+w.start}));t+=j.duration;E[l.id]=r2(t)}
const D=st.duration=r2(t+1.2),a=(id,o=0)=>r2(A[id]+o),e=(id,o=0)=>r2(E[id]+o);
const w=(id,p,o=0,n=0)=>{const x=W[id].filter(q=>q.w.replace(/[¡¿«…]/g,"").startsWith(p))[n];if(!x)throw Error(id+" "+p+" "+W[id].map(q=>q.w));return r2(x.s+o)};
const S=[[0,'uno'],[w('n1','y',-.05),'tu'],[a('n2',-.08),'aspira'],[w('n2','nada',-.08),'nada1'],[a('n3',-.08),'banda'],[w('n3','nada',-.08),'nada2'],[a('n4',-.08),'cohete'],[w('n4','Nada',-.12),'nada3'],[a('n5',-.15),'control'],[a('p1',-.08),'grito'],[a('j1',-.08),'roncando'],[a('p2',-.12),'ojos'],[a('j2',-.1),'quien'],[a('p3',-.14),'verdes'],[a('n6',-.15),'cocina'],
[a('n7',-.14),'veinte'],[w('n7','papá',-.05),'secreto'],[w('n7','un',-.05),'hilo'],[a('n8',-.12),'ahora'],[w('n8','el',-.05),'ronca'],[a('j3',-.1),'grito2'],[a('h1',-.15),'apagada'],[a('j4',-.22),'parte'],[e('j4',.08),'fin']]
.map((s,i,x)=>[s[0],i+1<x.length?x[i+1][0]:D,s[1]]);
for(const s of S)if(s[1]-s[0]<.5||s[1]-s[0]>2.1)console.log("ojo duración",s[2],r2(s[1]-s[0]));
fs.writeFileSync(P+"shots.json",JSON.stringify({shots:S,at:A,end:E,duration:D}));
const s=n=>{const x=S.find(x=>x[2]===n);if(!x)throw Error("plano "+n);return x[0]},f=(name,at,gain,x={})=>({name,at:r2(Math.max(0,at)),gain,...x});
st.caption_y=[{from:0,to:D,y:.76}];
const mus=M=>{st.music={gain:-16,duck:true,boost:4,duckDb:-7,sections:M.map(([name,emocion,q],i)=>({name,emocion,from:s(q),to:i+1<M.length?s(M[i+1][2]):D}))}};
st.banners=[{from:0,to:s('aspira'),text:'PAPÁ «NO» ESTÁ DORMIDO 📺',tone:'title',y:.1,scale:.8},{from:s('veinte'),to:s('hilo'),text:'20 AÑOS DESPUÉS…',tone:'info',y:.115,scale:1.15},{from:s('fin'),to:D,text:'MÁNDASELO A TU PAPÁ',tone:'title',y:.1,scale:.75}];
st.yellow=['CANAL.','COHETE','control…','VIENDO!','roncando!','ojos.','verdes.','cocina.','años','HILO…','apagada.','parte.'];
st.sfx=[f('ronquidos',0,-9,{dur:1.6}),f('pasitos_pantuflas',s('tu')+.1,-11,{dur:.8}),f('ventilador',s('aspira'),-9,{dur:.9}),f('ronquidos',s('nada1'),-9,{dur:.6}),f('desfile',s('banda'),-8,{dur:.9}),f('ronquidos',s('nada2'),-9,{dur:.6}),f('despegue_cartoon',s('cohete')+.1,-6,{dur:1.2}),f('pisada_gigante',s('cohete')+.35,-10),f('ronquidos',s('nada3'),-8,{dur:.8}),
f('riser_fear',s('control'),-13,{dur:1.2}),f('click',s('grito')-.12,-5),f('susto_golpe',s('grito')+.02,-8),f('clang',s('grito')+.3,-15),f('pop_soft',s('roncando')+.1,-12),f('medalla_brillo',s('ojos')+.2,-14),f('parpadeo_cartoon',s('quien')+.2,-11),f('nariz_ding',s('verdes')+.35,-12),f('olla',s('cocina')+.1,-10,{dur:.7}),f('risas_pueblo',s('cocina')+.6,-17,{dur:.8}),
f('clock_tick',s('veinte')+.1,-9),f('clock_tick',s('veinte')+.6,-9),f('caja_abre',s('secreto')+.1,-13,{dur:.5}),f('tela_correr',s('hilo')+.1,-11,{dur:.5}),f('pop',s('hilo')+.9,-10),f('ronquidos',s('ahora'),-9,{dur:.8}),f('pasitos_pantuflas',s('ronca')+.05,-11,{dur:.8}),f('click',s('grito2')-.1,-5),f('susto_golpe',s('grito2')+.02,-8),
f('vinilo_inicio',s('apagada')+.1,-12),f('desinflar',s('parte')+.05,-15,{dur:.5}),f('ronquidos',s('fin')+.1,-8,{dur:.9}),f('risas_ninos',s('fin')+.5,-16,{dur:.6})];
mus([['Papá ronca','comedia','uno'],['Nada lo despierta','persecucion','aspira'],['El control','intriga','control'],['Los verdes','comedia','roncando'],['El secreto','comedia','veinte'],['Lo estaba viendo','comedia','grito2']]);
fs.writeFileSync(P+"story.json",JSON.stringify(st,null,1));console.log("duración",D,"planos",S.length,"medio",r2(D/S.length));console.log(S.map(s=>s[2]+" "+s[0]).join(" | "));
