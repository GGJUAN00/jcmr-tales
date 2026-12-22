// Pone el panel en un proyecto nuevo.  node isla/tools/panel_nuevo.mjs <slug> "Título"
import fs from 'node:fs';
const [slug,title]=process.argv.slice(2),f='isla/progreso.json',p=JSON.parse(fs.readFileSync(f,'utf8'));
fs.mkdirSync('isla/historial_panel',{recursive:true});fs.writeFileSync(`isla/historial_panel/${p.slug??'anterior'}.json`,JSON.stringify(p,null,1));
const now=new Date().toISOString();
p.project=title;p.slug=slug;p.startedAt=now;p.cmd='';p.log=[];
// minutos típicos de cada etapa: sin esto el panel supone 5 min por etapa y el tiempo restante sale mal
const EST={guion:5,voz:3,musica:2,sfx:3,personajes:20,storyboard:20,render:160,montaje:15};
p.stages=p.stages.map(({id,name,agent})=>({id,name,agent,status:'pending',files:[],detail:'',est:EST[id]??5}));
fs.writeFileSync(f,JSON.stringify(p,null,1));console.log(Object.keys(p).join(' '),'|',p.stages.map(s=>s.id).join(' '));
