import {spawnSync,spawn} from 'node:child_process';import fs from 'node:fs';
const FF='node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe';
const W=72,H=128;
const syl=w=>(w.toLowerCase().normalize('NFC').replace(/qu|gu(?=[eiéí])/g,'k').replace(/y$/,'i').match(/[íú]|[aeoáéó]?[iuü]?[aeoáéó][iuy]?|[iuü]+/g)||[]).length;
for(const p of process.argv.slice(2)){
 const t=JSON.parse(fs.readFileSync(`isla/projects/${p}/timeline.json`)),s=JSON.parse(fs.readFileSync(`isla/projects/${p}/story.json`));
 const words=s.lines.flatMap(l=>l.text.replace(/\[[^\]]*\]/g,'').split(/\s+/).filter(x=>/[\p{L}\d]/u.test(x)));
 const sy=words.reduce((a,w)=>a+syl(w),0),d=t.durationInFrames/30;
 const L=t.lines, dur=L.reduce((a,l)=>a+((l.f1??l.end??0)-(l.f0??l.start??0)),0);
 if(p==process.argv[2])console.log('line sample',JSON.stringify(L[0]).slice(0,300));
 const r=spawnSync(FF,['-hide_banner','-loglevel','error','-i',`out/${p}.mp4`,'-an','-vf',`scale=${W}:${H}`,'-c:v','rawvideo','-pix_fmt','rgb24','-f','image2pipe','pipe:1'],{maxBuffer:3e9});
 const b=r.stdout;if(!b?.length){console.log(p,'noframes',String(r.stderr).slice(0,300));continue}
 const n=b.length/(W*H*3);let lum=0,sat=0,df=[],prev=null;
 for(let i=0;i<n;i++){const f=b.subarray(i*W*H*3,(i+1)*W*H*3);let l=0,sa=0,di=0;for(let k=0;k<f.length;k+=3){const R=f[k],G=f[k+1],B=f[k+2],mx=Math.max(R,G,B),mn=Math.min(R,G,B);l+=.2126*R+.7152*G+.0722*B;sa+=mx?(mx-mn)/mx:0;if(prev)di+=(Math.abs(R-prev[k])+Math.abs(G-prev[k+1])+Math.abs(B-prev[k+2]))/3}
 const m=W*H;lum+=l/m/255;sat+=sa/m;df.push(di/m);prev=f}
 const cuts=[];for(let i=2;i<n;i++){const loc=[...df.slice(Math.max(1,i-6),i),...df.slice(i+1,i+7)].sort((a,b)=>a-b);const med=loc[loc.length>>1];if(df[i]>14&&df[i]>med*3&&(!cuts.length||i-cuts.at(-1)>5))cuts.push(i)}
 const e=[0,...cuts,n],sh=e.slice(1).map((x,i)=>(x-e[i])/30).sort((a,b)=>a-b);
 const inshot=df.filter((_,i)=>i>0&&!cuts.some(c=>Math.abs(c-i)<2)).sort((a,b)=>a-b);const mean=inshot.reduce((a,b)=>a+b,0)/inshot.length;
 console.log(p,'dur',d.toFixed(1),'words',words.length,'wps',(words.length/d).toFixed(2),'syl/s',(sy/d).toFixed(2),'| cuts',cuts.length,'per10s',(cuts.length/d*10).toFixed(1),'medianShot',sh[sh.length>>1].toFixed(2),'max',sh.at(-1).toFixed(1),'>2s',(sh.filter(x=>x>2).length/sh.length*100).toFixed(0)+'%','| luma',(lum/n).toFixed(3),'sat',(sat/n).toFixed(3),'inshotdiff',mean.toFixed(2),'first3s cuts',cuts.filter(c=>c<90).length,'lineSecs',dur);
}
