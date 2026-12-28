// Transcribe las voces de un proyecto para comprobar qué se oye: node isla/tools/oir.mjs isla/projects/<p> [ids…]
import fs from 'node:fs';const [p,...ids]=process.argv.slice(2),k=process.env.ELEVENLABS_API_KEY;if(!k)throw Error('falta la clave');
const st=JSON.parse(fs.readFileSync(p+'/story.json'));
const cola=[];let libres=3;const turno=async f=>{while(!libres)await new Promise(r=>cola.push(r));libres--;try{return await f()}finally{libres++;cola.shift()?.()}};
await Promise.all(st.lines.filter(l=>!ids.length||ids.includes(l.id)).map(l=>turno(async()=>{const f=['mp3','wav'].map(e=>`${p}/audio/${l.id}.${e}`).find(x=>fs.existsSync(x));const d=new FormData();d.append('model_id','scribe_v1');d.append('file',new Blob([fs.readFileSync(f)]),f.split('/').pop());
const r=await fetch('https://api.elevenlabs.io/v1/speech-to-text',{method:'POST',headers:{'xi-api-key':k},body:d});const j=await r.json();console.log(l.id,'|',r.ok?j.text:r.status+' '+JSON.stringify(j).slice(0,120),'|',l.text)})));
