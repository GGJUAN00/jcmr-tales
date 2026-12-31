import fs from "node:fs";
const P="isla/projects/semilla/",R=f=>JSON.parse(fs.readFileSync(P+f,"utf8"));
const st=R("story.json"),r2=x=>+x.toFixed(2);
const GAP={n1:.1,n2:.22,n3:.15,n4:.12,n5:.15,j1:.3,n6:.3,j2:.12,h2:.3,n7:.25,j3:.15,h3:.25,a1:.35};
let t=.02;const A={},E={},W={};
for(const l of st.lines){if(l!==st.lines[0])t+=GAP[l.id]??.08;l.at=r2(t);A[l.id]=l.at;const j=R(`audio/${l.id}.json`);let en=false;W[l.id]=j.words.filter(w=>{if(w.w.startsWith("["))en=true;const q=en;if(w.w.endsWith("]"))en=false;return !q}).map(w=>({w:w.w,s:t+w.start}));t+=j.duration;E[l.id]=r2(t)}
const D=st.duration=r2(t+1.2),a=(id,o=0)=>r2(A[id]+o),e=(id,o=0)=>r2(E[id]+o);
const w=(id,p,o=0,n=0)=>{const x=W[id].filter(q=>q.w.replace(/[¡¿«…]/g,"").startsWith(p))[n];if(!x)throw Error(id+" "+p+" "+W[id].map(q=>q.w));return r2(x.s+o)};
const S=[[0,'uno'],[a('n1',-.06),'juro'],[w('n1','que',-.05),'arbol'],[a('n2',-.12),'creiste'],[a('n3',-.08),'agua'],[w('n3','para',-.05),'regarlo'],[a('n4',-.08),'sol'],[w('n4','para',-.05),'crezca'],[a('n5',-.08),'ramas'],[w('n5','y',-.05),'pajaro'],[a('j1',-.2),'testamento'],
[a('n6',-.18),'veinte'],[w('n6','por',-.05),'reclamas'],[a('j2',-.06),'tres'],[w('j2','por',-.05),'mentira'],[a('h2',-.2),'comoque'],[a('n7',-.14),'el'],[w('n7','sin',-.05),'sinprobar'],[a('j3',-.1),'quien'],[a('h3',-.14),'elabuelo'],[a('a1',-.25),'abuelo'],[e('a1',.12),'fin']]
.map((s,i,x)=>[s[0],i+1<x.length?x[i+1][0]:D,s[1]]);
for(const s of S)if(s[1]-s[0]<.5||s[1]-s[0]>2.1)console.log("ojo duración",s[2],r2(s[1]-s[0]));
fs.writeFileSync(P+"shots.json",JSON.stringify({shots:S,at:A,end:E,duration:D}));
const s=n=>{const x=S.find(x=>x[2]===n);if(!x)throw Error("plano "+n);return x[0]},f=(name,at,gain,x={})=>({name,at:r2(Math.max(0,at)),gain,...x});
st.caption_y=[{from:0,to:D,y:.76}];
const mus=M=>{st.music={gain:-16,duck:true,boost:4,duckDb:-7,sections:M.map(([name,emocion,q],i)=>({name,emocion,from:s(q),to:i+1<M.length?s(M[i+1][2]):D}))}};
st.banners=[{from:0,to:s('creiste'),text:'SI TE TRAGAS UNA SEMILLA… 🍉',tone:'title',y:.1,scale:.8},{from:s('veinte'),to:s('tres'),text:'20 AÑOS DESPUÉS…',tone:'info',y:.115,scale:1.15},{from:s('fin'),to:D,text:'MÁNDASELO A TU HERMANO',tone:'title',y:.1,scale:.75}];
st.yellow=['SEMILLA?!','ÁRBOL','regarlo.','creciera.','GRATIS!','sandías.','años','mentira!','mentira?','sandía.','abuelo.'];
st.sfx=[f('mordisco',0,-10),f('susto_golpe',.12,-11),f('whoosh_quick',s('juro')+.05,-12),f('riser',s('arbol'),-16,{dur:.8}),f('crujido_pan',s('arbol')+.25,-10,{dur:.5}),f('pop',s('arbol')+.6,-9),f('parpadeo_cartoon',s('creiste')+.2,-11),
f('whoosh_short',s('agua')+.1,-11),f('splash',s('regarlo')+.15,-13,{dur:.7}),f('pasos_correr',s('sol')+.05,-11,{dur:.8}),f('resbalon_boing',s('crezca')+.2,-13),f('crujido_pan',s('ramas')+.1,-11,{dur:.5}),f('pop_b',s('ramas')+.35,-9),f('pop_c',s('ramas')+.6,-9),f('aleteo',s('pajaro')+.05,-11,{dur:.6}),f('silbido_abuela',s('pajaro')+.6,-14,{dur:.6}),
f('papel_crujido',s('testamento')+.1,-12,{dur:.5}),f('clock_tick',s('veinte')+.1,-9),f('clock_tick',s('veinte')+.6,-9),f('whoosh_quick',s('reclamas')+.1,-12),f('pop_soft',s('mentira')+.1,-11),f('susto_golpe',s('comoque')+.25,-12),f('desinflar',s('comoque')+.7,-15,{dur:.6}),
f('frasco_pop',s('el')+.15,-11),f('whoosh_air',s('sinprobar')+.05,-12),f('nariz_ding',s('elabuelo')+.3,-13),f('puerta_cruje',s('abuelo')+.05,-13,{dur:.5}),f('pop',s('abuelo')+.3,-9),f('aleteo',s('fin')+.05,-12,{dur:.6}),f('risas_ninos',s('fin')+.35,-15,{dur:.8})];
mus([['La semilla','comedia','uno'],['No regar el árbol','persecucion','agua'],['El testamento','comedia','testamento'],['Era mentira','intriga','comoque'],['El abuelo','comedia','elabuelo']]);
fs.writeFileSync(P+"story.json",JSON.stringify(st,null,1));console.log("duración",D,"planos",S.length,"medio",r2(D/S.length));console.log(S.map(s=>s[2]+" "+s[0]).join(" | "));
