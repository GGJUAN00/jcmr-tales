// Repositorio público JCMR Tales: copia lo publicable a ../jcmr-tales, revisa que no haya secretos, y sube cambios y videos.
//   node isla/tools/repo.mjs armar             copia y genera README, baúl y bitácora (no sube nada)
//   node isla/tools/repo.mjs subir "mensaje"    armar + commit + push
//   node isla/tools/repo.mjs videos [slug…]     sube al baúl (Releases) los videos que falten; los no estrenados quedan en borrador
import fs from "node:fs";import path from "node:path";import {spawnSync} from "node:child_process";
const DUENO="GGJUAN00",REPO="jcmr-tales",FULL=`${DUENO}/${REPO}`,D=path.resolve("..",REPO),J=f=>JSON.parse(fs.readFileSync(f,"utf8"));
const ahora=Date.now(),cal=J("isla/calendario.json").youtube;
const estreno=Object.fromEntries(cal.map(e=>[e.slug,Date.parse(e.at)]));
// una pista de idioma (<video>_en) sale solo cuando ya salió su video
const publico=s=>/_en$/.test(s)?publico(s.slice(0,-3)):!(s in estreno)?!fs.existsSync(`isla/projects/${s}/publicar.json`)&&s!=="papahijo"&&s!=="examen":estreno[s]<=ahora;
const EXTRA=[{slug:"piloto_isla_guacamaya",titulo:"Piloto: Isla Guacamaya",at:"2026-12-17T23:00:00Z"}];
const videos=[...EXTRA,...cal].filter(v=>fs.existsSync(`out/${v.slug}.mp4`));
const run=(c,a,o={})=>{const r=spawnSync(c,a,{encoding:"utf8",maxBuffer:1e8,...o});if(r.status!==0&&!o.ok)throw Error(`${c} ${a.slice(0,4).join(" ")}: ${r.stderr||r.error}`);return(r.stdout||"").trim()};
const TXT=/\.(md|mjs|js|ts|tsx|py|json|ps1|html|txt|css)$/;
const PROHIBIDO=[/sk_[a-z0-9]{20,}/i,/AIza[\w-]{30,}/,/ya29\.[\w-]+/,/GOCSPX-[\w-]+/,/gh[pousr]_\w{20,}/,/"(refresh_token|client_secret|access_token)"\s*:\s*"[^"]{8,}"/,/BEGIN [A-Z ]*PRIVATE KEY/];
const limpia=s=>s.replace(/(file:\/\/\/)?[A-Z]:[\\/]+Users[\\/]+Usuario[\\/][^'"\s)]*?blocky-studio[\\/]*/gi,"./").replace(/([\\/]+Users[\\/]+)Usuario/gi,"$1<usuario>").replace(/[\w.+-]+@(gmail|hotmail|outlook|yahoo)\.\w+/gi,"<correo>");
let n=0;const copia=(a,b)=>{const to=path.join(D,b);fs.mkdirSync(path.dirname(to),{recursive:true});
  if(TXT.test(a)){const s=limpia(fs.readFileSync(a,"utf8"));const m=PROHIBIDO.find(r=>r.test(s));if(m)throw Error(`POSIBLE SECRETO en ${a} (${m}): no se sube nada`);fs.writeFileSync(to,s)}else fs.copyFileSync(a,to);n++};
const arbol=(a,b,ok)=>{for(const e of fs.readdirSync(a,{withFileTypes:true})){const p=`${a}/${e.name}`;if(e.isDirectory()){if(!/^(__pycache__|frames|stills|logs|audio|audio_original|musica|node_modules|types|png|pruebas)$/.test(e.name))arbol(p,`${b}/${e.name}`,ok)}else if(ok(p))copia(p,`${b}/${e.name}`)}};
const fecha=ms=>new Date(ms).toLocaleDateString("es",{timeZone:"America/Bogota",day:"numeric",month:"short",year:"numeric"});

function armar(){
  fs.mkdirSync(D,{recursive:true});
  for(const e of fs.readdirSync(D))if(e!==".git"&&e!=="imagenes")fs.rmSync(path.join(D,e),{recursive:true,force:true});   // carpeta generada por este script
  const todosFuera=cal.every(e=>Date.parse(e.at)<=ahora);
  for(const f of fs.readdirSync("isla/guias"))copia(`isla/guias/${f}`,`investigacion/guias/${f}`);
  arbol("reports","investigacion/informes",p=>/\.md$/.test(p));arbol("research_notes/Nichos virales de Shorts animados","investigacion/datos",p=>/\.(md|json)$/.test(p));
  copia("../guia-canal-aventuras.md","investigacion/guias/inicio-del-canal.md");copia("isla/guia-cuentas-y-publicacion.md","investigacion/guias/cuentas-y-publicacion.md");
  for(const f of fs.readdirSync("isla/guiones"))if(todosFuera||!/^temporada/.test(f))copia(`isla/guiones/${f}`,`guiones/${f}`);
  arbol("isla/blender","estudio/isla/blender",p=>/\.py$/.test(p));arbol("isla/tools","estudio/isla/tools",p=>/\.(mjs|ps1)$/.test(p));arbol("isla/sonido","estudio/isla/sonido",p=>/\.(mjs|json)$/.test(p));
  for(const f of ["servidor.mjs","index.html"])copia(`isla/tablero/${f}`,`estudio/isla/tablero/${f}`);
  for(const f of fs.readdirSync("isla"))if(/\.mjs$|^LEEME\.md$|^voices\.json$/.test(f))copia(`isla/${f}`,`estudio/isla/${f}`);
  arbol("src/isla","estudio/src/isla",p=>/\.tsx?$/.test(p));for(const f of["package.json","tsconfig.json"])copia(f,`estudio/${f}`);
  if(fs.existsSync("sfx/credits.json"))copia("sfx/credits.json","estudio/creditos-de-sonido.json");
  arbol("isla/personajes","personajes",p=>/\.(py|png|jpg)$/.test(p)&&!/comparacion/.test(p));
  arbol("marca","marca",p=>/final.*\.png$|\.(mjs|html)$/.test(p));
  const mod=fs.globSync?.(`${process.env.USERPROFILE.replace(/\\/g,"/")}/.claude/dev-mods/*/estudio-isla`)?.[0];
  if(mod)for(const f of[".claude-plugin/plugin.json","hooks/hooks.json","hooks/office.ts","hooks/visual.ts","hooks/register.tsx"])if(fs.existsSync(`${mod}/${f}`))copia(`${mod}/${f}`,`estudio/panel/${f}`);
  for(const s of fs.readdirSync("isla/projects")){if(!publico(s))continue;for(const f of fs.readdirSync(`isla/projects/${s}`))if(/^(story|timeline|shots|voices|publicar|musica_plan|sfx_nuevos)\.json$|^scene\.py$|\.md$|^armar\.mjs$|^storyboard\.jpg$/.test(f))copia(`isla/projects/${s}/${f}`,`proyectos/${s}/${f}`)}
  paginas();
  let peso=0,gr=[];const mira=d=>{for(const e of fs.readdirSync(d,{withFileTypes:true})){if(e.name===".git")continue;const p=path.join(d,e.name);if(e.isDirectory())mira(p);else{const z=fs.statSync(p).size;peso+=z;if(z>2e7)gr.push(p)}}};mira(D);
  console.log(`${n} archivos, ${(peso/1e6).toFixed(1)} MB`,gr.length?"GRANDES: "+gr.join(", "):"");
}
function paginas(){
  let st={};try{for(const l of run("node",["isla/tools/youtube.mjs","stats"]).split("\n")){const c=l.split(" | ");if(c.length>7)st[c[6].trim()]={v:+c[3],l:+c[4],c:+c[5]};else if(/^CANAL/.test(l))st.canal=JSON.parse(l.slice(6))}}catch(e){console.log("sin estadísticas:",e.message.slice(0,90))}
  const id=v=>v.url?.split("/").pop();
  const fuera=videos.filter(v=>Date.parse(v.at)<=ahora),dentro=videos.filter(v=>Date.parse(v.at)>ahora);
  for(const v of fuera){const m=`${D}/imagenes/${v.slug}.jpg`;if(!fs.existsSync(m)){fs.mkdirSync(path.dirname(m),{recursive:true});run("node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe",["-y","-loglevel","error","-ss","1","-i",`out/${v.slug}.mp4`,"-frames:v","1","-vf","scale=360:640",m])}}
  const rel=v=>`https://github.com/${FULL}/releases/tag/video-${v.slug}`;
  const yt=fuera.filter(v=>v.url).reverse();
  const celda=v=>`<td align="center" width="33%"><a href="${v.url}"><img src="imagenes/${v.slug}.jpg" width="200" alt="${v.titulo}"></a><br><b>${v.titulo}</b><br><sub>${fecha(Date.parse(v.at))}${st[id(v)]?` · ${st[id(v)].v.toLocaleString("es")} vistas`:""}</sub><br><a href="${v.url}">Ver</a> · <a href="${rel(v)}">Descargar HD</a> · <a href="proyectos/${v.slug}">Proyecto</a></td>`;
  let filas="";for(let i=0;i<yt.length;i+=3)filas+=`<tr>${yt.slice(i,i+3).map(celda).join("")}</tr>\n`;
  fs.writeFileSync(`${D}/README.md`,`<p align="center"><img src="imagenes/portada.jpg" alt="JCMR Tales" width="100%"></p>

<h1 align="center">JCMR Tales</h1>
<p align="center">Historias animadas en 3D con reglas imposibles.<br>Todo el estudio en un solo lugar: videos, guiones, personajes, código e investigación.</p>
<p align="center"><a href="https://www.youtube.com/@jcmrtalestv"><b>YouTube</b></a> &nbsp;·&nbsp; <a href="baul/README.md"><b>Baúl de videos</b></a> &nbsp;·&nbsp; <a href="investigacion/README.md"><b>Investigación</b></a> &nbsp;·&nbsp; <a href="BITACORA.md"><b>Bitácora</b></a></p>

---

## Videos publicados

<table>
${filas}</table>

${dentro.length?`**${dentro.length} videos más** esperan su estreno: ya están guardados en el baúl, en privado, y aparecen aquí el día que salen en YouTube.\n`:""}
## El protagonista

<table><tr>
<td width="34%"><img src="personajes/jc/JC.png" alt="JC" width="100%"></td>
<td>

**JC** es el avatar del canal, modelado en Blender. Su cara mueve párpados, cejas, mejillas y boca, y los labios siguen las letras de la voz.

- [Modelo y accesorios](estudio/isla/blender/isla_jc.py)
- [Motor de caras y expresiones](estudio/isla/blender/isla_cara.py)
- [Pelo de los personajes](estudio/isla/blender/isla_pelo.py)
- [Personajes secundarios](estudio/isla/blender/isla_elenco.py)

</td></tr></table>

## Qué hay en cada carpeta

| Carpeta | Contenido |
|---|---|
| [\`baul/\`](baul/README.md) | Todos los videos terminados, en HD y en versión para celular |
| [\`investigacion/\`](investigacion/README.md) | Nichos, idioma, retención, algoritmo y datos medidos |
| [\`proyectos/\`](proyectos) | Un video por carpeta: guion, tiempos, escena 3D, storyboard y ficha de publicación |
| [\`guiones/\`](guiones) | Guiones escritos |
| [\`personajes/\`](personajes) | Imágenes y hojas de personajes |
| [\`estudio/\`](estudio/isla/LEEME.md) | El código que hace los videos |
| [\`marca/\`](marca) | Banner, perfil e identidad del canal |

## Cómo se hace un video

\`\`\`mermaid
flowchart LR
  A[Investigación] --> B[Guion] --> C[Voces] --> D[Escena 3D] --> E[Storyboard] --> F[Render HD] --> G[Edición] --> H[YouTube]
  H -. números reales .-> A
\`\`\`

Blender para la animación, ElevenLabs para voces y música, y Remotion para la edición y los subtítulos.

## Estado del repositorio

Lo que está guardado y lo que no, con el motivo, está en [NO-GUARDADO.md](NO-GUARDADO.md). Última actualización: ${fecha(ahora)}.

<sub>© JCMR Tales. El contenido se comparte para consulta; para reutilizar videos, personajes o código, pide permiso.</sub>
`);
  const mb=f=>fs.existsSync(f)?`${(fs.statSync(f).size/1e6).toFixed(0)} MB`:"—";
  fs.mkdirSync(`${D}/baul`,{recursive:true});
  fs.writeFileSync(`${D}/baul/README.md`,`# Baúl de videos

Los videos pesan demasiado para una carpeta normal, así que cada uno está en la sección [Releases](https://github.com/${FULL}/releases), listo para descargar.

| Video | Estreno | HD | Celular | Descargar | YouTube |
|---|---|---|---|---|---|
${fuera.slice().reverse().map(v=>`| ${v.titulo} | ${fecha(Date.parse(v.at))} | ${mb(`out/${v.slug}.mp4`)} | ${mb(`out/${v.slug}_celular.mp4`)} | [Abrir](${rel(v)}) | ${v.url?`[Ver](${v.url})`:"—"} |`).join("\n")}
${dentro.length?`\n## Guardados en privado hasta su estreno\n\n${dentro.map(v=>`- ${v.titulo} — ${fecha(Date.parse(v.at))}`).join("\n")}\n`:""}`);
  const lee=d=>fs.existsSync(`${D}/${d}`)?fs.readdirSync(`${D}/${d}`).filter(f=>f.endsWith(".md")):[];
  const tit=f=>(fs.readFileSync(`${D}/${f}`,"utf8").match(/^#\s+(.+)$/m)||[,path.basename(f)])[1];
  const liga=d=>lee(d).map(f=>`- [${tit(`${d}/${f}`)}](${encodeURI(`${d}/${f}`.replace("investigacion/",""))})`).join("\n");
  fs.writeFileSync(`${D}/investigacion/README.md`,`# Investigación

La regla que manda hoy es la [fórmula vigente](guias/formula-vigente.md). Las demás guías explican de dónde salió.

## Guías
${liga("investigacion/guias")}

## Informes
${liga("investigacion/informes")}

## Notas y datos
${fs.readdirSync(`${D}/investigacion/datos`).map(x=>`- [${x}](${encodeURI("datos/"+x)})`).join("\n")}

> Los números son mediciones hechas en la fecha que indica cada documento. Son correlaciones: orientan, no garantizan vistas.
`);
  copia("isla/bitacora.md","BITACORA.md");
  fs.writeFileSync(`${D}/NO-GUARDADO.md`,`# Qué no está en el repositorio, y por qué

| Qué falta | Motivo |
|---|---|
${dentro.length?`| Guion, escena y storyboard de ${dentro.length} videos sin estrenar | Se añaden solos el día del estreno. Sus videos ya están en el baúl, en borrador privado |\n`:""}| Fotogramas sueltos (casi 7 GB) y archivos \`.blend\` de cada video | Demasiado pesados; se vuelven a generar con el código de \`estudio/\` |
| Voces, música y efectos como archivos sueltos | Los generados con ElevenLabs y los de terceros no se redistribuyen por separado. Se oyen en los videos; los créditos están en \`estudio/creditos-de-sonido.json\` |
| Versiones intermedias de los videos | Son pruebas anteriores al video final |
| Herramientas del paquete inicial (\`scripts/\`, \`lab/\`, \`src/remotion/\`) | No son creación del canal |
| Claves de acceso y datos personales | Nunca se publican |
`);
  fs.writeFileSync(`${D}/.gitignore`,"node_modules/\n*.blend\n*.blend1\n__pycache__/\n*.mp4\n.env\n");
}
const git=(...a)=>run("git",["-C",D,...a]);
function subir(msg){armar();git("add","-A");if(!git("status","--porcelain"))return console.log("sin cambios");
  git("commit","-m",`${msg}\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`);git("push","-u","origin","main");console.log("subido:",git("log","-1","--format=%h %s"))}
function subirVideos(solo){
  const ya=JSON.parse(run("gh",["api",`repos/${FULL}/releases?per_page=100`]));
  for(const v of videos){if(solo.length&&!solo.includes(v.slug))continue;const tag=`video-${v.slug}`,fueraYa=Date.parse(v.at)<=ahora,fs_=[`out/${v.slug}.mp4`,`out/${v.slug}_celular.mp4`].filter(f=>fs.existsSync(f));
    let r=ya.find(x=>x.tag_name===tag);
    if(!r){run("gh",["release","create",tag,...fs_,"-R",FULL,"--title",v.titulo,"--notes",`${v.url?`Ver en YouTube: ${v.url}\n\n`:""}Estreno: ${fecha(Date.parse(v.at))}`,"--target","main",...(fueraYa?[]:["--draft"])]);console.log("guardado",v.slug,fueraYa?"":"(borrador privado)")}
    else{const faltan=fs_.filter(f=>!r.assets.some(a=>a.name===path.basename(f)&&a.size===fs.statSync(f).size));if(faltan.length){run("gh",["release","upload",tag,...faltan,"-R",FULL,"--clobber"]);console.log("completado",v.slug)}
      if(r.draft&&fueraYa){run("gh",["release","edit",tag,"-R",FULL,"--draft=false"]);console.log("estrenado",v.slug)}}}
}
const[q,...r]=process.argv.slice(2);if(q==="armar")armar();else if(q==="subir")subir(r[0]||"Actualización del estudio");else if(q==="videos")subirVideos(r);else console.log("armar | subir | videos");
