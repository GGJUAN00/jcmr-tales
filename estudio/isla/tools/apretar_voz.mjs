// Aprieta la narración: recorta silencios entre palabras y acelera sin cambiar el tono.
//   node isla/tools/apretar_voz.mjs isla/projects/<p> [tempo=1.15] [pausa=0.10]
// Lee audio_original/ y escribe audio/ (mp3 + json con los tiempos corregidos).
import fs from 'node:fs';import {spawnSync} from 'node:child_process';
const FF='node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe',SR=44100;
const [P,t='1.15',g='0.10']=process.argv.slice(2),T=+t,G=+g;
const wav=o=>{const h=Buffer.alloc(44),n=o.length*2;h.write('RIFF',0);h.writeUInt32LE(36+n,4);h.write('WAVEfmt ',8);h.writeUInt32LE(16,16);h.writeUInt16LE(1,20);h.writeUInt16LE(1,22);h.writeUInt32LE(SR,24);h.writeUInt32LE(SR*2,28);h.writeUInt16LE(2,32);h.writeUInt16LE(16,34);h.write('data',36);h.writeUInt32LE(n,40);return Buffer.concat([h,Buffer.from(o.buffer)])};
const story=JSON.parse(fs.readFileSync(P+'/story.json'));let tot=0,nw=0;
for(const l of story.lines){
 const j=JSON.parse(fs.readFileSync(`${P}/audio_original/${l.id}.json`));
 const r=spawnSync(FF,['-loglevel','error','-i',`${P}/audio_original/${l.id}.mp3`,'-ac','1','-ar',''+SR,'-c:a','pcm_s16le','-f','wav','pipe:1'],{maxBuffer:1e9});if(r.status)throw Error(l.id+': '+r.stderr);
 const h=r.stdout.indexOf('data')+8;
 const a=new Int16Array(Uint8Array.from(r.stdout.subarray(h,h+((r.stdout.length-h)&~1))).buffer);if(!a.length)throw Error('audio vacío '+l.id);
 // tramos con voz medidos en la onda (ventanas de 10 ms)
 const N=SR/100,k=Math.floor(a.length/N),e=[];for(let i=0;i<k;i++){let s=0;for(let q=0;q<N;q++)s+=a[i*N+q]**2;e.push(Math.sqrt(s/N))}
 const th=Math.max(60,Math.max(...e)*0.018),on=e.map(x=>x>th),keep=new Array(k).fill(false);
 for(let i=0;i<k;i++)if(on[i])for(let q=-3;q<=5;q++)if(i+q>=0&&i+q<k)keep[i+q]=true;
 let seg=[],i=0;while(i<k){if(!keep[i]){i++;continue}let b=i;while(i<k&&keep[i])i++;seg.push([b,i])}
 // conserva hasta G segundos de cada silencio
 const m=Math.round(G*100);for(let q=0;q<seg.length-1;q++){const gap=seg[q+1][0]-seg[q][1];seg[q][1]+=Math.min(gap,m)}
 const map=x=>{const f=x*100;let o=0;for(const[b,c]of seg){if(f<b)return o/100/T;if(f<=c)return(o+f-b)/100/T;o+=c-b}return o/100/T};
 const len=seg.reduce((s,[b,c])=>s+(c-b)*N,0),out=new Int16Array(len);let o=0;const F=132;
 for(const[b,c]of seg){const n=(c-b)*N;for(let q=0;q<n;q++){const w=Math.min(1,q/F,(n-1-q)/F);out[o+q]=a[b*N+q]*w}o+=n}
 const w=spawnSync(FF,['-loglevel','error','-y','-f','wav','-i','pipe:0','-af',`atempo=${T}`,'-c:a','libmp3lame','-b:a','192k',`${P}/audio/${l.id}.mp3`],{input:wav(out)});
 if(w.status)throw Error(String(w.stderr));
 const d=len/SR/T;j.duration=+d.toFixed(3);j.words=j.words.map(x=>({...x,start:+map(x.start).toFixed(3),end:+map(x.end).toFixed(3)}));
 fs.writeFileSync(`${P}/audio/${l.id}.json`,JSON.stringify(j,null,1));
 const n=j.words.filter(x=>!/^\[/.test(x.w)&&/[\p{L}\d]/u.test(x.w)).length;tot+=d;nw+=n;console.log(l.id,d.toFixed(2),(n/d).toFixed(1));
}
console.log('total',tot.toFixed(1),'s ·',(nw/tot).toFixed(2),'palabras/s');
