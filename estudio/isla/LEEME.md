# Estudio Isla Guacamaya — cómo se hace un video

Flujo inspirado en el skill *blocky-3d-story-video*, pero con **Blender** (escenas 3D), **ElevenLabs** (voces) y **Remotion** (edición, efectos y subtítulos). Todo corre en tu computador.

```
guion (story.json) → voces (voice.mjs) → línea de tiempo (timeline.mjs) → escena y render (Blender) → edición final (Remotion) → MP4
```

## Carpetas
| Carpeta | Qué hay |
|---|---|
| `isla/projects/<video>/story.json` | líneas de diálogo con su segundo de entrada, efectos de sonido y duración |
| `isla/projects/<video>/scene.py` | la puesta en escena: escenarios, personajes, acciones y cámara de cada plano |
| `isla/blender/isla_lib.py` | librería: personajes de bloques (Tico, Mora, Chigüi, guacamayas), escenarios, cámara, efectos |
| `isla/guiones/` | guiones escritos |
| `sfx/` | efectos de sonido (28: el paquete del skill + 10 de dominio público) |
| `public/isla/<video>/` | frames renderizados y audios listos para editar |
| `out/` | videos terminados |

## Configurar ElevenLabs (una sola vez)
1. Crea tu clave en ElevenLabs → *Developers* → *API Keys*.
2. Guárdala tú mismo como variable de entorno. En una terminal de PowerShell escribe esto, reemplazando el texto por tu clave:
   ```powershell
   [Environment]::SetEnvironmentVariable("ELEVENLABS_API_KEY", "PEGA-AQUI-TU-CLAVE", "User")
   ```
   Cierra y vuelve a abrir la app para que la tome. **No pegues la clave en el chat ni en ningún archivo del proyecto.**
3. Lista tus voces y copia el `voice_id` de cada personaje en `isla/voices.json`:
   ```powershell
   node isla/voice.mjs --list-voices
   ```
   Recomendado: una voz de narrador cálida y expresiva, y para Tico y Mora voces jóvenes (o las de la *Voice Library*, en español latino).

## Hacer un video (ejemplo: el piloto)
```powershell
node isla/voice.mjs isla/projects/piloto --dry          # cuántos caracteres (créditos) va a gastar
node isla/voice.mjs isla/projects/piloto                # genera las voces con ElevenLabs
node isla/timeline.mjs isla/projects/piloto             # coloca voces, efectos y subtítulos
powershell -File isla/tools/render_hd.ps1 -Project isla/projects/piloto -Frames 1230   # HD por tramos, se puede retomar
npx remotion render src/index.ts Isla out/piloto.mp4 --props=isla/projects/piloto/timeline.json --crf=18 --browser-executable="C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
```
- Para una **vista previa rápida** (540×960): añade `--preview` a `timeline.mjs` y a `render.py`.
- Para **revisar planos sin renderizar todo**: `render.py ... --preview --stills 45,150,260` y luego `isla/tools/contact.ps1` arma la hoja.
- Sin ElevenLabs puedes probar con la voz de Windows: `voice.mjs ... --standin` (suena robótica; solo sirve para los tiempos).
- Para abrir la escena en Blender y retocarla a mano: `render.py ... --save --stills 1` deja `isla/projects/<video>/<video>.blend`.

## Antes de publicar (tú decides)
- Ver el video completo con sonido.
- Revisar que la música y los efectos tengan licencia (`sfx/credits.json`).
- En YouTube Studio: público (niños o no) y uso de IA. **Las voces de ElevenLabs son voces sintéticas**: no hace falta avisar si son personajes animados que no imitan a una persona real. Si clonas una voz real, sí hay que avisar.
