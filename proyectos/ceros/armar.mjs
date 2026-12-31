import fs from "node:fs";
const P="isla/projects/ceros/",R=f=>JSON.parse(fs.readFileSync(P+f,"utf8"));
const st=R("story.json"),r2=x=>+x.toFixed(2);
const GAP={n2:.25,b1:.12,b2:.12,n3:.3,m1:.12,m2:.1,n4:.3,e1:.15,j1:.3,a1:.2,h1:.2,a2:.15};
let t=.02;const A={},E={},W={};
for(const l of st.lines){if(l!==st.lines[0])t+=GAP[l.id]??.08;l.at=r2(t);A[l.id]=l.at;const j=R(`audio/${l.id}.json`);let en=false;W[l.id]=j.words.filter(w=>{if(w.w.startsWith("["))en=true;const q=en;if(w.w.endsWith("]"))en=false;return !q}).map(w=>({w:w.w,s:t+w.start}));t+=j.duration;E[l.id]=r2(t)}
const D=st.duration=r2(t+1.4),a=(id,o=0)=>r2(A[id]+o),e=(id,o=0)=>r2(E[id]+o);
const w=(id,p,o=0,n=0)=>{const x=W[id].filter(q=>q.w.replace(/[¡¿«…:,.]/g,"").startsWith(p))[n];if(!x)throw Error(id+" "+p+" "+W[id].map(q=>q.w));return r2(x.s+o)};
const S=[[0,'hook'],[w('n1','CERO',-.06),'cero'],[a('n2',-.1),'n85'],[w('n2','convertía',-.05),'dibuja'],[w('n2','un',-.05),'ocho'],
[a('b1',-.08),'bisa'],[a('b2',-.08),'gira'],[w('b2','Como',-.06),'castigo'],
[a('n3',-.1),'n05'],[w('n3','falsificabas',-.05),'firma'],[w('n3','cien',-.06),'cien'],[a('m1',-.08),'mama1'],[a('m2',-.06),'castigado'],
[a('n4',-.1),'n26'],[w('n4','bloquea',-.05),'bloquea'],[w('n4','celular',-.06),'bloq'],[a('e1',-.08),'parlante'],[w('e1','cero',-.06),'todos'],
[a('j1',-.08),'jc1'],[w('j1','en',-.05),'jc2'],[a('a1',-.08),'abu1'],[w('a1','Pues',-.05),'caja'],[a('h1',-.08),'infinito'],[w('h1','infinito',-.06),'inf2'],[a('a2',-.08),'cenar'],[e('a2',.15),'fin']]
.map((s,i,x)=>[s[0],i+1<x.length?x[i+1][0]:D,s[1]]);
for(const s of S)if(s[1]-s[0]<.5||s[1]-s[0]>2.3)console.log("ojo duración",s[2],r2(s[1]-s[0]));
fs.writeFileSync(P+"shots.json",JSON.stringify({shots:S,at:A,end:E,duration:D}));
const s=n=>{const x=S.find(x=>x[2]===n);if(!x)throw Error("plano "+n);return x[0]},f=(name,at,gain,x={})=>({name,at:r2(Math.max(0,at)),gain,...x});
st.caption_y=[{from:0,to:D,y:.76}];
const mus=M=>{st.music={gain:-16,duck:true,boost:4,duckDb:-7,sections:M.map(([name,emocion,q],i)=>({name,emocion,from:s(q),to:i+1<M.length?s(M[i+1][2]):D}))}};
st.banners=[{from:0,to:s('n85'),text:'1985 · 2005 · 2026 🤫',tone:'title',y:.1,scale:.9},{from:s('n85'),to:s('n05'),text:'1985',tone:'info',y:.115,scale:1.3},{from:s('n05'),to:s('n26'),text:'2005',tone:'info',y:.115,scale:1.3},{from:s('n26'),to:s('jc1'),text:'2026',tone:'info',y:.115,scale:1.3},{from:s('fin'),to:D,text:'¿CÓMO LO ESCONDÍAS TÚ? 👇',tone:'title',y:.1,scale:.75}];
st.yellow=['CERO…','OCHO.','ocho?','INFINITO.','castigo.','firma…','veces.','mí!','CASTIGADO!','celular.','cero.','listos.','TODOS.','infinito','cenar!'];
st.sfx=[f('whoosh_quick',0,-12),f('susto_golpe',s('cero')+.02,-9),f('lapiz_escribir',s('dibuja')+.05,-8,{dur:1.0}),f('pop',s('ocho')+.05,-10),f('parpadeo_cartoon',s('bisa')+.15,-11),f('papel_crujido',s('gira')+.1,-9,{dur:.6}),f('nariz_ding',s('gira')+.7,-11),f('sello',s('castigo')+.25,-8),
f('whoosh_short',s('n05'),-12),f('lapiz_escribir',s('n05')+.2,-9,{dur:1.6}),f('papel_vuela',s('cien')+.1,-11,{dur:.7}),f('medalla_brillo',s('mama1')+.2,-14),f('susto_golpe',s('castigado')+.02,-8),f('papel_vuela',s('castigado')+.15,-10,{dur:.7}),
f('whoosh_short',s('n26'),-12),f('click',s('bloquea')+.3,-8),f('click',s('bloquea')+.6,-8),f('microondas_beep',s('bloq')+.1,-12),f('loading_soft',s('parlante'),-12,{dur:.6}),f('zoom_rayo',s('todos')+.02,-11),f('medalla_brillo',s('jc1')+.3,-15),
f('pasitos_pantuflas',s('abu1'),-11,{dur:.8}),f('caja_abre',s('caja')+.05,-9,{dur:.5}),f('papel_vuela',s('caja')+.25,-10,{dur:.8}),f('ojos_pop',s('infinito')+.4,-10),f('pasos_correr',s('cenar')+.1,-9,{dur:.8}),f('risas_ninos',s('fin')+.2,-16,{dur:.8})];
mus([['Cada generación','intriga','hook'],['1985','comedia','n85'],['2005','comedia','n05'],['2026','persecucion','n26'],['La caja','comedia','jc1']]);
fs.writeFileSync(P+"story.json",JSON.stringify(st,null,1));console.log("duración",D,"planos",S.length,"medio",r2(D/S.length));console.log(S.map(s=>s[2]+" "+s[0]).join(" | "));
