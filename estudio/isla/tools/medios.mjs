// Fotogramas del storyboard: el 60 % de cada plano.  node isla/tools/medios.mjs isla/projects/<p> [parte de n] | nombres
import fs from 'node:fs';const [p,...r]=process.argv.slice(2);const s=JSON.parse(fs.readFileSync(p+'/shots.json')).shots.map(([a,b,n])=>[n,Math.round((a+(b-a)*.6)*30)+1]);
const m=/^(\d+)\/(\d+)$/.exec(r[0]??'');console.log((m?s.filter((_,i)=>i%m[2]==m[1]):r.length?s.filter(x=>r.includes(x[0])):s).map(x=>x[1]).join(','));
