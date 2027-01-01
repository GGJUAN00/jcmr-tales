import fs from "node:fs";
const P="isla/projects/despiertos/",R=f=>JSON.parse(fs.readFileSync(P+f,"utf8"));
const st=R("story.json"),r2=x=>+x.toFixed(2);
const GAP={n2:.25,b1:.12,c1:.1,b2:.08,n3:.3,m1:.12,k1:.1,m2:.08,n4:.3,e1:.12,h1:.1,j1:.15,n5:.3,a1:.15};
let t=.02;const A={},E={},W={};
for(const l of st.lines){if(l!==st.lines[0])t+=GAP[l.id]??.08;l.at=r2(t);A[l.id]=l.at;const j=R(`audio/${l.id}.json`);let en=false;W[l.id]=j.words.filter(w=>{if(w.w.startsWith("["))en=true;const q=en;if(w.w.endsWith("]"))en=false;return !q}).map(w=>({w:w.w,s:t+w.start}));t+=j.duration;E[l.id]=r2(t)}
const D=st.duration=r2(t+1.5),a=(id,o=0)=>r2(A[id]+o),e=(id,o=0)=>r2(E[id]+o);
const w=(id,p,o=0,n=0)=>{const x=W[id].filter(q=>q.w.replace(/[¡¿«…:,.]/g,"").startsWith(p))[n];if(!x)throw Error(id+" "+p+" "+W[id].map(q=>q.w));return r2(x.s+o)};
const S=[[0,'hook'],[w('n1','CADA',-.06),'hook2'],[w('n1','después',-.06),'reloj'],[a('n2',-.1),'n85'],[w('n2','tu',-.05),'radio85'],[w('n2','debajo',-.05),'dentro'],
[a('b1',-.08),'bisa'],[a('c1',-.08),'grillos'],[a('b2',-.06),'confisca1'],
[a('n3',-.1),'n05'],[w('n3','sin',-.05),'mudo'],[a('m1',-.08),'mama1'],[w('m1','CALIENTE',-.06),'mano'],[a('k1',-.08),'global'],[a('m2',-.06),'confisca2'],
[a('n4',-.1),'n26'],[w('n4','tu',-.05),'tablet'],[w('n4','que',-.05),'parl'],[w('e1','Activando',-.06),'esconde'],[a('h1',-.08),'ronca'],[a('j1',-.08),'jc1'],[w('j1','roncas',-.05),'jc2'],[w('j1','Confiscada',-.06),'confisca3'],
[a('n5',-.1),'pasillo'],[a('a1',-.08),'abu'],[w('a1','Voy',-.05),'abu2'],[e('a1',.1),'fin']]
.map((s,i,x)=>[s[0],i+1<x.length?x[i+1][0]:D,s[1]]);
for(const s of S)if(s[1]-s[0]<.5||s[1]-s[0]>2.4)console.log("ojo duración",s[2],r2(s[1]-s[0]));
fs.writeFileSync(P+"shots.json",JSON.stringify({shots:S,at:A,end:E,duration:D}));
const s=n=>{const x=S.find(x=>x[2]===n);if(!x)throw Error("plano "+n);return x[0]},f=(name,at,gain,x={})=>({name,at:r2(Math.max(0,at)),gain,...x});
st.caption_y=[{from:0,to:D,y:.76}];
const mus=M=>{st.music={gain:-16,duck:true,boost:4,duckDb:-7,sections:M.map(([name,emocion,q],i)=>({name,emocion,from:s(q),to:i+1<M.length?s(M[i+1][2]):D}))}};
st.banners=[{from:0,to:s('n85'),text:'1985 · 2005 · 2026 🌙',tone:'title',y:.1,scale:.9},{from:s('n85'),to:s('n05'),text:'1985',tone:'info',y:.115,scale:1.3},{from:s('n05'),to:s('n26'),text:'2005',tone:'info',y:.115,scale:1.3},{from:s('n26'),to:s('pasillo'),text:'2026',tone:'info',y:.115,scale:1.3},{from:s('pasillo'),to:s('fin'),text:'3:00 a. m.',tone:'info',y:.115,scale:1.1},{from:s('fin'),to:D,text:'¿QUÉ TE CONFISCARON A TI? 👇',tone:'title',y:.1,scale:.72}];
st.yellow=['CADA','dormir?','radio…','cobija.','música?','grillos!','CONFISCADA!','volumen.','CALIENTE?','global!','vigila.','dormido.','abiertos.','Confiscada!','TODO','ganando.'];
st.sfx=[f('whoosh_quick',0,-12),f('clock_tick',s('reloj'),-10,{dur:1.2}),f('amb_casa_noche',s('n85'),-14,{dur:3.4}),f('linterna_click',s('dentro')+.1,-10),
f('puerta_cruje',s('bisa')+.05,-9,{dur:.7}),f('parpadeo_cartoon',s('grillos')+.2,-11),f('susto_golpe',s('confisca1')+.02,-8),f('whoosh_short',s('confisca1')+.15,-11),
f('whoosh_short',s('n05'),-12),f('consola_encender',s('n05')+.2,-11),f('click',s('mudo')+.3,-9),f('click',s('mudo')+.5,-9),f('pasitos_pantuflas',s('mama1'),-11,{dur:.8}),f('fire',s('mano')+.1,-14,{dur:.7}),f('ojos_pop',s('global')+.3,-10),f('susto_golpe',s('confisca2')+.02,-8),
f('whoosh_short',s('n26'),-12),f('loading_soft',s('parl'),-12,{dur:.6}),f('microondas_beep',s('esconde')+.05,-12),f('pasos_caminar',s('ronca'),-13,{dur:1.0}),f('nariz_ding',s('jc1')+.9,-12),f('susto_golpe',s('confisca3')+.02,-8),
f('whoosh_short',s('pasillo'),-12),f('pasitos_pantuflas',s('pasillo')+.2,-13,{dur:.8}),f('medalla_brillo',s('abu')+.6,-13),f('risas_ninos',s('fin')+.2,-16,{dur:.8})];
mus([['Cada generación','intriga','hook'],['1985','comedia','n85'],['2005','comedia','n05'],['2026','persecucion','n26'],['3 a. m.','intriga','pasillo'],['Gana','comedia','abu']]);
fs.writeFileSync(P+"story.json",JSON.stringify(st,null,1));console.log("duración",D,"planos",S.length,"medio",r2(D/S.length));console.log(S.map(s=>s[2]+" "+s[0]).join(" | "));
