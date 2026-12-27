// Pista de voz en otro idioma con la misma duración, música y efectos del video original.
//   node isla/tools/pista_idioma.mjs <proyecto> <proyecto_en>   → isla/projects/<proyecto>/timeline_en.json (solo audio)
import fs from 'node:fs';import {spawnSync} from 'node:child_process';
const [A,B]=process.argv.slice(2),FF='node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe';
const R=f=>JSON.parse(fs.readFileSync(f,'utf8')),t=R(`isla/projects/${A}/timeline.json`),out=`public/isla/${A}/en`;fs.mkdirSync(out,{recursive:true});
t.lines.forEach((l,i)=>{const j=R(`isla/projects/${B}/audio/${l.id}.json`),fin=i+1<t.lines.length?t.lines[i+1].f0-1:t.durationInFrames,hueco=(fin-l.f0)/30,k=Math.max(1,j.duration/hueco);
 if(k>1.2)console.log('OJO muy rápido',l.id,k.toFixed(2));
 const r=spawnSync(FF,['-loglevel','error','-y','-i',`isla/projects/${B}/audio/${l.id}.mp3`,'-af',`atempo=${k.toFixed(4)}`,'-c:a','libmp3lame','-b:a','192k',`${out}/${l.id}.mp3`]);if(r.status)throw Error(String(r.stderr));
 const a=t.audio.filter(x=>x.src.endsWith(`/${l.id}.mp3`)&&!x.src.includes('/sfx/'));if(a.length!==1)throw Error('voz no encontrada '+l.id);
 a[0].src=`isla/${A}/en/${l.id}.mp3`;delete a[0].durationInFrames;console.log(l.id,'tempo',k.toFixed(2),'hueco',hueco.toFixed(2))});
fs.writeFileSync(`isla/projects/${A}/timeline_en.json`,JSON.stringify(t));
