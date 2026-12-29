// Últimos 50 videos de los canales de unos videos, ordenados por vistas.  node isla/tools/canal_top.mjs id1 id2 ...
import {api} from './youtube.mjs';
const J=async u=>(await(await api('https://www.googleapis.com/youtube/v3/'+u)).json()).items??[];
const secs=d=>{const m=/PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?/.exec(d)??[];return(+m[1]||0)*3600+(+m[2]||0)*60+(+m[3]||0)};
const med=a=>{a=[...a].sort((x,y)=>x-y);return a[a.length>>1]??0};
for(const vid of process.argv.slice(2)){const[v]=await J('videos?part=snippet&id='+vid);const c=v.snippet.channelId;
 const[ch]=await J('channels?part=statistics,snippet&id='+c);
 const p=await J('playlistItems?part=contentDetails&maxResults=50&playlistId=UU'+c.slice(2));
 const V=await J('videos?part=snippet,statistics,contentDetails&id='+p.map(x=>x.contentDetails.videoId).join(','));
 const L=V.map(x=>({v:+(x.statistics.viewCount??0),s:secs(x.contentDetails.duration),f:x.snippet.publishedAt.slice(5,10),t:x.snippet.title}));
 console.log(`\n## ${ch.snippet.title} | ${ch.statistics.subscriberCount} subs | mediana últimos ${L.length}: ${med(L.map(x=>x.v))}`);
 for(const x of L.sort((a,b)=>b.v-a.v))console.log(x.v,x.s+'s',x.f,'|',x.t.slice(0,95))}
