# Manual del estudio JCMR Tales

> **Corregido el 21-dic (noche):** manda [formula-vigente.md](formula-vigente.md). Cambia duración, ritmo, tarjetas, música y protagonista.

Reglas que sigo en **cada** video. Se apoya en la investigación del 18 de diciembre de 2026 (fuentes al final) y en lo aprendido con Don Bruma y El botón trece y medio. Antes de producir, recorro las listas de control de cada parte.

---

## 1. Guion: historias que enganchan

### Estructura de 65 a 90 s (ideal ~75 s, 160–190 palabras habladas)

Duración elegida con la investigación de [investigacion-viralidad.md](investigacion-viralidad.md): pasa del minuto (TikTok solo paga videos de más de 1 min) y se queda donde la gente termina de ver. Si la historia no cabe, se divide en **Parte 1 y Parte 2**. Los tiempos de la tabla se escalan a esa duración: giro antes del segundo 45, re-gancho cada 10–15 s, gancho de 12 palabras o menos, y una pregunta al público en el texto del video.

| Tiempo | Bloque | Qué pasa |
| --- | --- | --- |
| 0–3 s | **Gancho** | La primera imagen y la primera frase abren una pregunta. Se ve el momento más loco del final (flash-forward), un reloj o algo imposible. Nunca empieza con "Hola" ni con contexto. |
| 3–15 s | **Mundo y regla** | Quién es, qué quiere y cuál es la regla del mundo ("si lo oprimes, tienes 60 s"). Una sola idea por frase. |
| 15–45 s | **Detonante y escalada** | El problema crece en 3 escalones, cada uno peor o más gracioso que el anterior (regla de tres). |
| ~30 s | **Segundo enganche** | Se abre una pregunta nueva más pequeña ("¿por qué el bolso se mueve?"), para quien ya iba a irse. |
| 60–75 s | **Giro** | Algo cambia el sentido de la historia: un secreto, un aliado inesperado, o el problema era otro. |
| 75–110 s | **Clímax con reloj** | Se acaba el tiempo y el protagonista elige. Lo que lo resuelve es lo que **necesita** (no lo que quería). |
| últimos 15–25 % | **Recompensa** | Se cierra la pregunta del gancho y se paga la pista sembrada. |
| últimos 3–5 s | **Remate en bucle** | Un chiste o un eco de la primera frase con otro sentido. Que la última imagen empate con la primera para que el video se vea dos veces. |

### Herramientas obligatorias
- **Deseo vs. necesidad.** El protagonista quiere algo concreto y visible, y al final consigue lo que necesitaba (amistad, verdad, valor).
- **Pista sembrada.** Un detalle en los primeros 20 s que parece normal y al final lo cambia todo. Tiene que verse en pantalla al menos 2 veces.
- **Reloj visible.** Números en pantalla que bajan.
- **Voces de personajes.** Además del narrador, 2 o 3 personajes con voz propia. Diálogos de frases cortas: nadie habla más de 2 frases seguidas.
- **Ritmo.** Algo nuevo cada 8–10 s: un dato, un chiste, un giro o un cambio de lugar.
- **Humor.** Al menos 3 momentos graciosos, aunque la historia sea de misterio. Lo emotivo es un toque y nunca termina triste.
- **Concreto mejor que genérico.** "Un dragón del tamaño de una goma de borrar", no "un dragón pequeño".
- **Español neutro.** Sin comida, lugares ni modismos de un país.

### Plantilla rápida (variante del método de Pixar)
> Había una vez ___. Todos los días ___. Hasta que un día ___. Por eso ___. Por eso ___. Hasta que al fin ___. Y desde entonces ___.

Si una frase de la historia no se puede encadenar con "por eso" o "pero entonces", sobra.

### Lista de control del guion
- [ ] ¿La primera frase sola haría que alguien deje de deslizar?
- [ ] ¿Hay una pregunta abierta en cada momento del video?
- [ ] ¿El giro llega antes del segundo 75?
- [ ] ¿La pista sembrada se paga al final?
- [ ] ¿Hay 3 o más momentos de humor?
- [ ] ¿El primer fotograma es una cara o una acción (nunca un plano general quieto)? ¿Hay título-gancho en pantalla desde el fotograma 0 y tarjetas arriba cada 5–15 s (story.banners)?
- [ ] ¿Dura entre 160 y 190 palabras (65–90 s)? ¿El gancho tiene 12 palabras o menos? ¿Hay re-gancho cada 10–15 s y giro antes del segundo 45?
- [ ] ¿El final se puede contar en una línea y deja ganas de compartirlo?

---

## 2. Sonido según la escena

### La música sigue la emoción de cada parte
- En `story.json` se marca cada sección de la historia con su emoción (`music.sections` con `from`, `to` y `emocion`).
- **Primero se reutiliza la biblioteca** (ahorra ~5.000 créditos por video): con `music.sections` escritas en el story.json, `node isla/sonido/reusar_musica.mjs isla/projects/<slug>` elige para cada sección un tramo ya compuesto con la misma emoción (o la más parecida) y el montaje los encadena con fundidos cortos y el ducking. Ver la biblioteca: `node isla/sonido/biblioteca.mjs ver`.
- **Solo se compone música nueva** si la herramienta avisa que falta una emoción, o si el usuario lo pide (botón «Cambiar música»). Después de componer, se agrega a la biblioteca: `node isla/sonido/biblioteca.mjs agregar isla/projects/<slug>`.
- Para componer: `node isla/sonido/plan_musica.mjs isla/projects/<slug>` escribe el plan para ElevenLabs Music con la paleta de [emociones.json](../sonido/emociones.json): intriga, miedo, tensión, persecución, triste, emotivo, asombro, comedia, aventura, clímax, alegría, calma, remate y silencio.
- **Cada cambio de emoción cae en un corte de la historia**, nunca en medio de una frase.

| Emoción | Música | Efectos que la acompañan |
| --- | --- | --- |
| Miedo | Lenta, nota grave sostenida, cuerdas agudas disonantes, pulso de latido, casi sin melodía | Latido, golpe grave, susurro, silencio antes del susto |
| Triste | 60–70 bpm, piano solo o chelo, tono menor, mucho espacio | Lluvia suave, suspiro; quitar efectos de más |
| Tensión | Tic-tac, cuerdas cortas repetidas, sube poco a poco | Reloj, respiración, *riser* (sonido que sube) antes del corte |
| Persecución | 140 bpm, percusión que empuja, metales | Pasos, *whoosh*, golpes |
| Asombro | Celesta, arpa, cuerdas amplias, tono mayor | Brillo mágico, campanas |
| Comedia | Pizzicato saltarín, fagot, caja china | Boing, pop, resbalón |
| Emotivo | Piano y cuerdas que crecen, agridulce | Campanitas suaves |

### Reglas de mezcla
- **La voz manda.** La música baja sola unos 8 dB mientras alguien habla y sube unos 4 dB donde nadie habla (`"duck": true` en `story.music`, activo en todos los proyectos nuevos).
- **Volumen final:** alrededor de -14 LUFS, con picos que no pasen de -1 dBTP. Bajo la narración, la música queda entre 10 y 14 dB por debajo (los éxitos miden 7–12).
- **El silencio también es sonido.** Medio segundo de silencio antes del susto o de la revelación pega más que la música fuerte.
- **Efectos en capas por escena:**
  - **Ambiente continuo:** viento, sala, ciudad.
  - **Foley:** pasos, ropa, objetos que se tocan.
  - **Golpes de acción:** en el fotograma exacto.
  - **Transiciones:** *whoosh* en los cortes rápidos.
- **Que no se repita** el mismo efecto 3 veces seguidas igual: se varía el tono o se usa otro.
- **Un tema por personaje importante:** la misma frase musical corta (2–4 notas) cada vez que aparece.

### Lista de control del sonido
- [ ] ¿Cada sección de música tiene la emoción de su escena?
- [ ] ¿La voz se entiende en todo el video?
- [ ] ¿Hay ambiente de fondo en cada lugar, para que ningún plano suene "vacío"?
- [ ] ¿Los golpes caen en el fotograma exacto?
- [ ] ¿Hay al menos un momento de silencio intencional?

---

## 3. Animación: que se vea como video, no como fotos

### Los principios que más importan aquí (de los 12 clásicos)
- **Anticipación:** antes de saltar, correr o golpear, un movimiento corto al revés (agacharse, echar el brazo atrás).
- **Acción secundaria:** mientras camina, los brazos se balancean y la cabeza mira; mientras habla, las manos acompañan. Nunca debe tapar la acción principal.
- **Acción superpuesta y continuidad:** las partes no paran al mismo tiempo. Pelo, capas, colas y objetos colgantes siguen moviéndose un poco después.
- **Estirar y aplastar:** objetos que caen, aparecen o se tocan rebotan (`rebote()` del kit).
- **Arcos y aceleración:** nada se mueve en línea recta a velocidad constante. Empieza lento, acelera y frena.
- **Puesta en escena:** en cada plano debe ser obvio qué mirar. Un sujeto principal y el fondo menos llamativo.

### Herramientas del kit ([isla_vida.py](../blender/isla_vida.py))
- `vida(av)`: el personaje respira, se reacomoda, mira alrededor y mueve los brazos sueltos. Se aplica a **todos** los personajes.
- `gestos(av, tramos)`: manos y cabeza mientras habla. Se aplica a **cada** línea de diálogo.
- `postura(av, f, "triste" | "miedo" | "alegre" | "enojado" | "sorpresa" | "pensativo" | "decidido" | "cansado")`: lenguaje corporal y cara de la emoción.
- `camara_viva(cam)`: cámara en mano suave y empuje lento en los planos quietos.
- `mecer` / `flotar` / `titilar` / `polvo` / `rebote`: dan vida a los objetos y al fondo.

### Reglas de plano
- Ningún plano dura más de 4 s sin que algo cambie: la cámara se mueve, alguien entra o sale, o un objeto reacciona.
- Los primeros 3 planos son rápidos (1–2 s cada uno). Luego se cambia de plano cada 3–5 s.
- **Los personajes caminan o corren** entre lugares: no aparecen ya ubicados en el plano siguiente sin explicación.
- **Variedad de planos por escena:**
  - Plano general para ubicar.
  - Plano medio para la acción.
  - Primer plano para la emoción.
  - Plano detalle para la pista.
- **Reacciones:** después de algo importante, 1 s en la cara de quien lo vio.
- **Transiciones con movimiento:** barrido rápido de cámara, corte que empata dos formas parecidas o un objeto que tapa la cámara.

### Lista de control de animación
- [ ] ¿Todos los personajes tienen `vida()` y `gestos()` en sus diálogos?
- [ ] ¿Cada momento emocional tiene su `postura()`?
- [ ] ¿Hay al menos 3 objetos vivos de fondo por escenario?
- [ ] ¿Alguna toma se ve quieta en una revisión a velocidad x2?

---

## 4. Personajes mejor hechos

### Diseño
- **Forma base:** en estilo Roblox el cuerpo es un bloque, así que la personalidad sale del **pelo, accesorios, colores y postura**.
  - Redondo (pelo con rulos, gorra suave): amable, tierno.
  - Puntiagudo (pelo en picos, sombrero): travieso o villano.
  - Cuadrado y ancho (chaleco, botas): fuerte, serio, confiable.
- **Prueba de silueta:** pintado todo de negro, cada personaje se tiene que reconocer. Si dos se confunden, se cambia el pelo o un accesorio grande.
- **Color firma:** un color principal por personaje y dos de apoyo, como máximo. Ningún personaje del mismo elenco comparte el color firma.
- **1 o 2 detalles memorables:** la espada de píxeles de JC, el bigote y la gorra de Don Efraín. Ni uno más.
- **Contraste de tamaños:** un personaje alto junto a uno bajito se lee mejor.

### Expresión
- **La cara:** 15 expresiones disponibles en el kit (neutral, happy, laugh, wow, worried, determined, angry, shout, sad, smile, grin, sheepish, sleep, hum, proud). Además, parpadeo automático y boca que habla.
- **El cuerpo cuenta más que la cara**, sobre todo en planos lejanos: `postura()` en cada cambio de emoción.
- **Ficha de personaje** antes de producir: nombre, qué quiere, qué miedo tiene, una manía, cómo camina (rápido, arrastrando los pies, a saltitos), voz, color firma y silueta.

### Lista de control de personajes
- [ ] ¿Pasa la prueba de silueta contra el resto del elenco?
- [ ] ¿Tiene color firma y 1–2 detalles memorables?
- [ ] ¿Su forma de caminar y su postura dicen cómo es?
- [ ] ¿Su voz de ElevenLabs encaja con su edad y personalidad?

---

## Fuentes consultadas
- Ganchos y retención en Shorts:
  - [Hook Engineering (dev.to, 2026)](https://dev.to/bulkdl/hook-engineering-the-science-of-the-first-3-seconds-in-short-form-video-2026-2jp9)
  - [Ganchos y bucles de curiosidad (Social Media Examiner)](https://www.socialmediaexaminer.com/youtube-shorts-hooks-and-curiosity-loops-that-explode-your-views/)
  - [vidIQ: viral hooks](https://vidiq.com/blog/post/viral-video-hooks-youtube-shorts/)
  - Son guías de creadores, no reglas oficiales de YouTube.
- Estructura de historia:
  - [Las 22 reglas de Pixar (No Film School)](https://nofilmschool.com/2012/06/22-rules-storytelling-pixar)
  - [Pixar story structure](https://nofilmschool.com/pixar-story-structure)
  - [Arcos en animación corta (BINUS, 2025)](https://binus.ac.id/bandung/dkv/2025/11/04/story-arcs-in-short-animation-how-to-hook-the-audience-in-one-minute/)
- Música y emoción:
  - [Berklee: timing y contorno emocional](https://online.berklee.edu/takenote/film-scoring-tips-from-5-classic-movies/)
  - [Funciones de la música en lo visual (Soundfly)](https://flypaper.soundfly.com/write/exploring-the-functions-music-in-visual-media/)
  - [Cómo escribir música emotiva (UJAM)](https://www.ujam.com/tutorials/how-to-write-emotional-film-music/)
- Mezcla y volumen:
  - [Sweetwater: audio para YouTube](https://www.sweetwater.com/insync/how-to-master-audio-for-youtube/)
  - [Niveles de diálogo en LUFS](https://josephnilo.com/blog/dialogue-loudness-lufs-true-peak-video/)
  - [Música demasiado alta](https://vidpros.com/fix-background-music-too-loud-video/)
- Animación:
  - [12 principios (Adobe)](https://www.adobe.com/creativecloud/animation/discover/principles-of-animation.html)
  - [12 principios en videojuegos (Game Developer)](https://www.gamedeveloper.com/production/the-12-principles-of-animation-in-video-games)
- Personajes:
  - [Unity: personajes reconocibles](https://unity.com/blog/design-recognizable-video-game-characters)
  - [StudioBinder: diseño de personajes](https://www.studiobinder.com/blog/what-is-character-design/)
  - [Creative Bloq: lenguaje de formas](https://www.creativebloq.com/art/digital-art/how-shape-can-make-or-break-your-character-art)
