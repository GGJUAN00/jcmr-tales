// ¿Existe ya la idea? node isla/tools/idea_exacta.mjs "consulta 1" "consulta 2" …  (páginas públicas + videos.list)
import {api} from './youtube.mjs';
const UA={'user-agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36',cookie:'SOCS=CAI'};
const cola=process.argv.slice(2),T0=Date.now();
await Promise.all([0,1].map(async()=>{while(cola.length&&Date.now()-T0<45e3){const q=cola.shift();await new Promise(r=>setTimeout(r,800));try{
 const t=await(await fetch(`https://www.youtube.com/results?search_query=${encodeURIComponent(q)}&sp=EgIQCQ%3D%3D&hl=es&gl=MX`,{headers:UA,signal:AbortSignal.timeout(20000)})).text();
 const ids=[...new Set([...t.matchAll(/"videoId":"([\w-]{11})"/g)].map(m=>m[1]))].slice(0,40);
 const j=await(await api('https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics&id='+ids.join(','))).json();
 console.log('\n## '+q+' ('+ids.length+')\n'+(j.items??[]).slice(0,14).map(v=>`${v.statistics.viewCount??0} ${v.snippet.publishedAt.slice(0,10)} ${v.id} ${v.snippet.channelTitle} | ${v.snippet.title.slice(0,90)}`).join('\n'))}catch(e){console.log('fallo',q,e.cause?.code??e.message)}}}));
if(cola.length)console.log('faltan:',cola.join(' · '));
