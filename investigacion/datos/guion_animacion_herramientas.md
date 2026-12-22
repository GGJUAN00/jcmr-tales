# Guion, animación, edición, sonido y herramientas para Shorts animados de bloques (oficio viral, 2025-2026)

> Notas del 21-dic-2026. Leídas antes las guías del estudio (manual, diagnóstico, investigación 2); aquí solo va lo nuevo, lo que las corrige o lo que las mide.
>
> **Etiquetas.** [MEDIDO-comunidad] = mediciones fotograma a fotograma publicadas en GitHub por creadores del nicho: método descrito, pero autoinformado, sin revisión externa y casi todo en inglés. [ESTUDIO] = muestra grande de una empresa. [OFICIAL] = YouTube, Google o documentación del propio producto. [OPINIÓN] = consejo de creador o blog comercial. [NUESTRO] = medido hoy sobre los MP4 y JSON del estudio.
>
> **Las cuatro fuentes medidas.** (A) [in-this-town-3d](https://github.com/vladgermanyuk/in-this-town-3d): 318 Shorts virales de 40 canales, 2-dic-2026. (B) [snx-style-skills](https://github.com/Stupi9/snx-style-skills): los 20 más vistos (18–36 M), 4-dic-2026. (C) [roblox-in-this-town](https://github.com/laSenu/roblox-in-this-town): 12 éxitos contra 5 flojos, nov-2026; es la fuente original que citaba Fliki. (D) [blender-3d-shorts](https://github.com/nurdamiron/claude-skill-blender-3d-shorts): desglose de 3 formatos, dic-2026. Coinciden en lo básico; donde se contradicen, se indica.

## 0. ¿Dónde estamos frente a los éxitos? (medición propia)

### Takeaway
La diferencia más grande y más barata de arreglar es el **ritmo**: hablamos a ~2,1 palabras/s (éxitos: 3,5–4,7 en inglés) y cambiamos de plano cada 1,7–3,2 s (éxitos: 1,3–1,4 s). La imagen también sale más lavada. En cantidad de efectos de sonido no estamos cortos.

### Cited Findings
Medido hoy sobre `out/*.mp4`, `timeline.json` y `story.json` [NUESTRO]. Columna de éxitos: [A, BRANDBOOK](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/BRANDBOOK.md) y [B, style_measurements.json](https://github.com/Stupi9/snx-style-skills/blob/main/snx-style/reference/style_measurements.json).

| Métrica | verguenza (56,8 s) | verdad | sombra | abuelos | risa | regalo | Éxitos |
|---|---|---|---|---|---|---|---|
| Palabras/s (todo el video) | **2,11** | 2,17 | 2,16 | 2,06 | 1,97 | 1,88 | 4,3 en inglés (A: 259 ppm); 3,5–4,7 (C) |
| Sílabas/s (aprox.) | 3,5 | 3,8 | 3,9 | 3,8 | 3,5 | 3,5 | sin dato |
| Cortes cada 10 s | **3,7** | 3,0 | 4,2 | 4,8 | 5,1 | 3,9 | 7 (A); 6,7 = 40/min (B) |
| Mediana de plano | **2,77 s** | 3,20 | 2,30 | 2,00 | 1,70 | 2,40 | 1,28 (A); 1,40 (B) |
| Planos de más de 2 s | **73 %** | 84 % | 61 % | 46 % | 28 % | 71 % | 14 % (A) |
| Cortes en los primeros 3 s | **0** | 1 | 1 | 2 | 2 | 1 | 2 (A); primer corte a 1,5–2,0 s (B) |
| Luminosidad media | 0,61 | 0,62 | 0,53 | 0,65 | 0,55 | 0,73 | 0,43 (A); 0,36 global y 0,42 de día (B) |
| Saturación | 0,30 | 0,34 | 0,43 | 0,35 | 0,32 | 0,24 | 0,47 (A); 0,59 (B) |
| Efectos declarados/min | 41 | 27 | 37 | 42 | 43 | 49 | 19 ataques/min (A) |

- En «verguenza» los silencios entre frases suman ~10 s de 56,8 (≈19 % con entrada y cola). Hay dos huecos de 1,6 y 1,2 s y uno de 0,9 s, pese a la regla interna de ≤0,8 s [NUESTRO: `isla/projects/verguenza/timeline.json`].
- El narrador ya usa `speed: 1.15`; aun así, dentro de las frases da ~2,6 palabras/s [NUESTRO: `voices.json`].

### Inferences
- **La regla «~4 palabras/s» del diagnóstico está escrita, pero no se cumple**: «verguenza» dura 57 s con 120 palabras. A 3,2 palabras/s esa historia duraría ~38 s, o en 57 s cabrían ~180 palabras (más chistes y un escalón más).
- El rango de 110–140 palabras para 45–58 s del diagnóstico *obliga* a ir lento (2,4 palabras/s). Debe corregirse a **150–185 palabras**.
- No conviene copiar 4,3 palabras/s en español: nuestras palabras tienen más sílabas (~1,7–1,8 en nuestros guiones, frente a ~1,3 estimadas en inglés sencillo). El equivalente en sílabas (~5,5/s) es **~3,0–3,3 palabras/s**. Es un cálculo mío, no un dato publicado.
- La imagen clara y poco saturada se parece al «toy look» que C asocia a videos flojos. Es más un problema de contraste y saturación que de luz.

### Gaps
- Mi detector de cortes es casero (diferencia de fotogramas a 72×128): puede fallar en ±10–15 %. Saturación y luminosidad dependen de la fórmula; sirven para ver dirección, no el decimal. Los «efectos declarados» incluyen ambientes y no equivalen a los «ataques» que midió A.
- No hay medición equivalente de Shorts de bloques en español.

## 1. Guion: ¿qué estructura, ganchos, giros y finales usan los que ganan?

### Takeaway
Ritmo, primera palabra y cortes son el **boleto de entrada**: los tienen por igual los mejores y los peores. Lo que separa a los mejores es la historia: una regla que **se ve en pantalla**, algo personal en juego, ~6 chistes con detalle concreto, un giro hacia el 72 % que paga una pista temprana y un final que vuelve a la primera frase.

### Cited Findings
**Qué separa a los mejores**
- Ritmo de voz, primera palabra y frecuencia de cortes son iguales entre los 125 mejores (10× la mediana de su canal o más) y los 77 más bajos (2–4×). Los separan la trama, la regla visible y los chistes o sorpresas (6 contra 4) — [A](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/BRANDBOOK.md)
- El mismo canal con el mismo estilo logró 140 K likes con una historia y 5,5 K con la siguiente: «la historia decide» — [C, viral_patterns](https://github.com/laSenu/roblox-in-this-town/blob/main/references/viral_patterns.md)

**Estructura medida en 290 historias** — [A](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/BRANDBOOK.md)
1. Regla en una frase, primera persona (97 % de los mejores), dicha como si fuera normal. La segunda frase ya es la apuesta personal.
2. 3–5 ejemplos rápidos de la regla en otras personas, cada uno con un detalle absurdo y un número.
3. Se vuelve personal entre el 10 y el 25 % de la duración.
4. Cuatro escaladas, cada una peor.
5. **Giro al 72 %**. Tipos frecuentes: la debilidad del héroe es la solución; un hueco en la redacción de la regla; el monstruo o la regla estaba mal entendido; un amigo traiciona. Siempre paga un detalle sembrado en los primeros 20–30 s.
6. Final que hace eco de la primera frase, con un remate corto.
- Un segundo estudio citado en ese repositorio (58 Shorts, 13 canales) también da giro a ~70 % y final que vuelve a la primera frase en 44 de 58 — [HITS-2026-11-28](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/HITS-2026-11-28.md)
- Apuestas: muerte 43 %, toda la ciudad 28 %, familia 20 %, apuestas suaves 3 % — [A](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/BRANDBOOK.md)
- Emociones entre los mejores, casi repartidas: miedo 20 %, humor 18 %, amor familiar 17 %, sacrificio 14 %, asombro 14 % — [A](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/BRANDBOOK.md)
- Tipos de regla (todos / mejores): sobre el cuerpo 32/27 %, juego mortal 20/18 %, mundo-espectáculo 17/21 %, regla social 12/15 %, objeto con poder 12/11 % — [A](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/BRANDBOOK.md)
- En el **70 %** de los éxitos la regla se ve como interfaz: contador, batería, etiqueta con nombre, número sobre la cabeza — [A](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/BRANDBOOK.md)

**Versión corta (~44 s) del formato «poder»** (Xenost) [OPINIÓN: artículo que vende un método]
- Siete golpes: título como primera frase (~2 s), gag de prueba, 3–5 situaciones en escalera, burla seca del narrador, una gran escena, giro donde alguien común lo voltea todo y remate de una línea. ~217 palabras y un plano cada ~1,2 s — [Kreelux](https://kreelux.com/resources/roblox-story-shorts-claude-blender)

**Ganchos**
- 121.820 ganchos clasificados por IA: el mejor arquetipo (prueba social) tiene mediana de 232 vistas y el peor (autoridad) 177. «Revelación personal» 210, «bucle abierto» 201, «pregunta de curiosidad» 197. La diferencia total es ~31 % y no hay controles por canal — [quso.ai, 29-jun-2026](https://quso.ai/research/best-hooks-for-short-form) [ESTUDIO]
- 1.178 ganchos de Shorts con más de 1 M: mediana 11 palabras, mitad central 9–13, solo 23 % son preguntas. Al comparar los mismos canales, casi todas las diferencias se diluyen. No hay grupo de fracasos — [OverseerOS, 13-ago-2026](https://www.overseeros.com/blog/youtube-shorts-hooks-study) [ESTUDIO]
- Primera palabra a los 0,05 s y 13 palabras en los primeros 3 s — [A](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/BRANDBOOK.md)
- Personaje grande y legible antes de 1,5 s: 11 de 12 éxitos, 0 de 5 flojos. Aperturas débiles: lugar vacío, cuadro oscuro, gente diminuta, un objeto — [C](https://github.com/laSenu/roblox-in-this-town/blob/main/references/viral_patterns.md)
- Los primeros 2 s tienen ~1,7× más movimiento que el resto (9,9 contra 5,8). Abren con acercamiento 30 %, espectáculo 27 %, latigazo 15 % o acción 15 % — [A](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/BRANDBOOK.md)

**Comedia y curiosidad**
- Chistes = detalle concreto con número («la campana no suena desde 1987») — [A](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/BRANDBOOK.md)
- Regla de tres: dos reacciones normales y la tercera absurda; cara seria junto al caos; mostrar exactamente lo que dice la frase y luego superarlo — [C, directing](https://github.com/laSenu/roblox-in-this-town/blob/main/references/directing.md)
- Pausa de 0,3–0,6 s antes del remate y sostener ≥1 s después; la comedia corporal, en plano abierto — [C, craft](https://github.com/laSenu/roblox-in-this-town/blob/main/references/craft.md) [OPINIÓN de oficio]
- Unir golpes con «pero» y «entonces», no con «y luego»; anticipar el final pronto; cortar tras la recompensa (atribuido a Jenny Hoyos por resúmenes) — [Marketing Examined](https://marketing-examined.beehiiv.com/p/jenny-hoyos-shortform-video-playbook) [OPINIÓN]
- Una revisión de 2026 asocia incongruencia narrativa, exageración, sorpresa y cotidianidad con más interacción; solo vi el resumen — [Cogent Arts & Humanities](https://www.tandfonline.com/doi/pdf/10.1080/23311983.2026.2636038)

**Comentarios, llamadas a la acción y series**
- El mejor cebo sale de la regla: «escribe tu nombre como lo dice mi pueblo» logró 35 K comentarios sobre 624 K likes — [C](https://github.com/laSenu/roblox-in-this-town/blob/main/references/viral_patterns.md)
- La llamada a la acción aparece en el 39 % de los éxitos y casi nunca en los más grandes; cuando está, va dentro de la broma — [A](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/BRANDBOOK.md)
- Un blog del nicho desaconseja el cierre genérico «¿tú qué harías?» y propone esconder un pequeño error para que lo comenten — [Clico](https://tryclico.com/blog/how-to-make-roblox-story-videos) [OPINIÓN]
- Héroe recurrente con una prenda firma, igual en todos los videos, frente a avatares nuevos cada vez en los flojos — [C](https://github.com/laSenu/roblox-in-this-town/blob/main/references/viral_patterns.md)
- YouTube permite series con los mismos personajes si cada video tiene trama, foco o concepto distinto. No monetiza personajes en la misma situación con el mismo desenlace ni tramas de plantilla — [Ayuda de YouTube](https://support.google.com/youtube/answer/1311392?hl=en) [OFICIAL]
- El formato «En este pueblo» está inundado de videos de un clic desde principios de noviembre — [C](https://github.com/laSenu/roblox-in-this-town/blob/main/references/viral_patterns.md)

**Duración: evidencia en conflicto**
- Éxitos del formato: mediana 138 s, mitad central 114–157 (A); 56–180 s, mediana ~100 (C). A solo halló éxitos cortos (~40 s) en dos canales, en **tercera persona y con giro en los últimos 2 s** — [A](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/BRANDBOOK.md), [C](https://github.com/laSenu/roblox-in-this-town/blob/main/references/viral_patterns.md)
- Esto choca con nuestra regla de 45–58 s, basada en «En Este Pueblo» (46–57 s, español) y en quso.ai (`diagnostico-2000-vistas.md`).

### Inferences
**Plantilla recomendada: 50–57 s, 150–185 palabras, 14–18 frases.** Es una adaptación mía de las estructuras de arriba.

| Tiempo | % | Golpe | Palabras | Qué se ve |
|---|---|---|---|---|
| 0–3 s | 0–5 | Regla + consecuencia; JC ya la sufre | 10–12 | JC grande y moviéndose; la regla como objeto o contador |
| 3–6 s | 5–11 | Apuesta personal («y yo…») | 8–10 | Reacción de JC; el contador en estado crítico |
| 6–14 s | 11–25 | 3 ejemplos ajenos, con número y detalle; el 3.º absurdo | 25–30 | 5–6 planos. **Aquí se siembra la pista, disfrazada de chiste** |
| 14–19 s | 25–33 | Quiero X, *pero* la regla lo impide | 15–18 | Sofi, abuela, hermano: vínculo reconocible |
| 19–36 s | 33–63 | 3 intentos, cada uno falla peor | 50–60 | Un lugar o plan por intento; re-gancho hacia 27 s |
| 36–41 s | 63–72 | Todo perdido + 0,5 s de silencio | 10–12 | Único plano sostenido (2–2,5 s) |
| **40–42 s** | **~72** | **Giro**: la pista sembrada cambia el sentido | 10–14 | Acercamiento brusco + cara |
| 42–51 s | 74–90 | Recompensa grande y visual | 20–25 | La imagen que alguien contaría a un amigo |
| 51–57 s | 90–100 | Remate + eco de la primera frase (bucle) | 10–14 | Encuadre casi igual al fotograma 0; cola ≤0,3 s |

- **Ganchos recomendados** (el arquetipo pesa poco; pesan claridad e imagen): (1) regla + excepción; (2) regla + deuda o contador; (3) resultado primero («Hoy salí volando por culpa de mi abuela»); (4) prohibición con castigo visible; (5) confesión personal. Todos afirmativos y de 8–12 palabras.
- **Autocrítica de «verguenza»**: buen gancho, contador y eco final. Le faltan el segundo y el tercer ejemplo ajeno (solo Martín), uno o dos chistes, y un giro sembrado: la barra de Sofi en 99 no se insinúa antes.
- **Pregunta final**: mejor pedir un dato *dentro* de la regla («¿Cuánto marca tu barra ahora?») y ponerla en el comentario fijado o en un cartel, para que la voz cierre el bucle.
- **Prueba de duración**: mantener 45–58 s como norma y probar *una* historia de 90–110 s **a ritmo rápido** cuando un corto supere 3× el promedio. Los largos anteriores iban a ~2,1 palabras/s, así que no prueban que lo largo falle: prueban que lo largo y lento falla.
- Quitar solo una causa por prueba: primero el ritmo, luego el guion.

### Gaps
- Ningún estudio cruza tipo de gancho con retención real; todos usan vistas públicas.
- Sin fuente fiable sobre el efecto medido de los finales en bucle ni de Parte 1/2 en este nicho.

## 2. Animación: ¿qué hace que los bloques se vean vivos y graciosos?

### Takeaway
En los éxitos **la vida la pone la cámara**, no el cuerpo: la cámara casi nunca se detiene, hay una sola acción o cambio de cara por plano, poses claras sostenidas y caras 2D grandes. Estirar, rebotar y las manchas de movimiento (*smears*) casi no aparecen en lo más visto: son una forma de diferenciarnos en comedia, no un requisito.

### Cited Findings
**Cámara**
- 0 % de planos fijos entre los 20 más vistos. 80 % empuja hacia adelante; mediana +16,6 % por plano (~12,7 %/s), velocidad constante **sin suavizado**, corte con la cámara aún en marcha — [B, camera-movement](https://github.com/Stupi9/snx-style-skills/blob/main/snx-style-camera-movement/SKILL.md)
- A mide menos: acercar 27 %, alejar 36 %, quieta 33 %, a 3–5 %/s y hasta 13 % en golpes — [A](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/BRANDBOOK.md)
- C, en cambio, pide suavizar inicio y fin y dar motivo a cada movimiento — [C, camera_and_shots](https://github.com/laSenu/roblox-in-this-town/blob/main/references/camera_and_shots.md)
- 37 % de los planos con giro holandés ≥2°; latigazos ~9 %; acercamientos brutales (+40 a +290 %) solo en golpes de historia; temblor solo en impactos — [B](https://github.com/Stupi9/snx-style-skills/blob/main/snx-style-camera-movement/SKILL.md)
- Fotograma 0 típico: a mitad de un latigazo, inclinado 14–32°, asentado en 3–5 fotogramas — [B, JSON](https://github.com/Stupi9/snx-style-skills/blob/main/snx-style/reference/style_measurements.json)
- Tamaños: medio 37 %, general 23 %, cara 17 %, inserto 9 % (A). El entrevistado solo, a la altura de los ojos y con lente largo, hace que el pueblo «se sienta muerto»; con cámara tipo jugador y gente del lugar, mejoró (C) — [A](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/BRANDBOOK.md), [C](https://github.com/laSenu/roblox-in-this-town/blob/main/references/camera_and_shots.md)
- Volver a los mismos lugares desde otro ángulo: 49–83 % de los cortes se quedan en el sitio (éxitos) contra 18–33 % (flojos) — [C](https://github.com/laSenu/roblox-in-this-town/blob/main/references/viral_patterns.md)

**Cuerpo**
- Los personajes se mueven de forma sostenida en 38 % del metraje, a ráfagas en 44 % y quietos en 18 % — [B, JSON](https://github.com/Stupi9/snx-style-skills/blob/main/snx-style/reference/style_measurements.json)
- En los 30 más vistos **no** se observó anticipación, exceso (*overshoot*), asentamiento ni aplastado al caer; tampoco parpadeos — [A, ANIMATION](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/ANIMATION.md)
- Pero en una caricatura 2D de Roblox de GameToons (7,6 M, 90 s) sí: anticipación antes de cada acción, pose sostenida 0,5–1 s, cuerpo inclinado 15–30° y, en 8 de ~12 acciones, un primer plano de alguien mirando (0,6–1,5 s) — [D, SHOT-GRAMMAR](https://github.com/nurdamiron/claude-skill-blender-3d-shorts/blob/main/skills/blender-3d-shorts/SHOT-GRAMMAR.md)
- Receta de oficio: anticipación 4–8 fotogramas, acción 4–8, exceso 10–20 %, asentar 6–12, luego pose que sigue derivando. La reacción empieza 6–8 fotogramas después; primero la cabeza, el cuerpo 3–6 después. Brazos lejos del torso, o la silueta se pierde (a 30 fps) — [C, animation_and_effects](https://github.com/laSenu/roblox-in-this-town/blob/main/references/animation_and_effects.md) [OPINIÓN de oficio]
- El consejo del foro oficial de Roblox va igual: avisar la acción antes de hacerla — [DevForum](https://devforum.roblox.com/t/jespones-guide-to-animations/225752)
- Carrera de pánico: ciclo de ~0,3 s, codos a 90°, puños bombeando, inclinación 10–15°, grito, cámara a la altura de la rodilla retrocediendo — [A, ANIMATION](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/ANIMATION.md)
- Caminata: ~3 pasos/s con pierna rígida; los pies no deben patinar — [A, ANIMATION](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/ANIMATION.md)

**Caras y boca**
- Caras 2D dibujadas con cejas y ojos grandes. Mediana de 6 cambios/min; 10–20 en canales pequeños fuertes. Expresiones más usadas: sonrisa, preocupación, llanto, sorpresa, sonrisa pícara — [A](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/BRANDBOOK.md)
- En el estilo Studio la cara cambia **de golpe, en 1 fotograma**, con un corte o en la palabra — [A, ANIMATION](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/ANIMATION.md)
- **Sin sincronía labial con el narrador** (A y B lo confirman); C recomienda cambiar bocas solo en diálogo real — [A](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/BRANDBOOK.md), [B](https://github.com/Stupi9/snx-style-skills/blob/main/snx-style-camera-movement/SKILL.md), [C](https://github.com/laSenu/roblox-in-this-town/blob/main/references/animation_and_effects.md)
- Dosis: ~2 caras de impacto fuertes por video; con 59 % de caras de susto el resultado se sintió traumático (prueba de un autor) — [C](https://github.com/laSenu/roblox-in-this-town/blob/main/references/viral_patterns.md)

**Fotogramas por segundo**
- Los 17 videos de B con ficha individual se subieron a 60 fps — [B, JSON](https://github.com/Stupi9/snx-style-skills/blob/main/snx-style/reference/style_measurements.json). En A, los 30 más vistos son 22 de estilo Studio (casi todos a 30 fps) y 8 fotorrealistas a 60 — [A, ANIMATION](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/ANIMATION.md)
- No hallé estudio que compare 24/30/60 o «en doses» con retención. Animar en doses abarata, pero en movimientos rápidos hay que volver a unos — [Wikipedia, frame rate](https://en.wikipedia.org/wiki/Frame_rate)

**Estilo visual**
- ~70 % de los éxitos son Roblox Studio plano con calcomanías: el aspecto no separa éxitos de fracasos. Los más grandes (30, 26, 22 M) sí están en el ~19 % de mejor imagen — [A](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/BRANDBOOK.md)
- Lo que se siente «juguete muerto»: plástico liso, luz plana de mediodía y lugares vacíos; subir solo la saturación lo arregló a medias — [C, styles](https://github.com/laSenu/roblox-in-this-town/blob/main/references/styles.md)

### Inferences
Cambios concretos en el kit, de mayor a menor relación efecto/costo (prioridad mía):
1. **`camara_viva` a velocidad constante en todos los planos.** Hoy empuja 6 % y solo en planos quietos. Subir a 8–17 % por plano, lineal, sin frenar antes del corte. Si se ve mecánico, volver a suavizado leve: las fuentes discrepan.
2. **Función `golpe_camara(f, obj)`**: acercamiento de ~35 % en 4–6 fotogramas + cara en 1 fotograma + temblor de 6–10. Máximo 3–4 por video.
3. **Caras**: cambio en 1 fotograma en la palabra emocional; meta 10–14/min (≈10–13 por video). Hay 15 expresiones; añadir presumido, ojos de lado, dientes apretados, llanto a chorros, ojos de corazón y pupilas diminutas, todos dibujos propios.
4. **`pose(av, nombre, f)` con anticipación, exceso y asentamiento** (5 + 5 + 3 + 8 fotogramas a 30 fps). `postura()` hoy va directa en 8 y se siente blanda.
5. **Reacción obligatoria**: tras cada gag, 0,6–1,2 s de cara de otro personaje, la última siempre JC.
6. **Estirón de bloque**: escalar torso y cabeza (±20–30 %, conservando volumen) 2–3 fotogramas en saltos, sustos y caídas. Da identidad de caricatura frente a la rigidez del resto.
7. **Smear casero**: 1–2 fotogramas del miembro estirado en la dirección del movimiento, o 2–3 copias. En objetos rígidos por piezas es más simple que un complemento.
8. **Mantener 30 fps.** 60 duplicaría el render sin prueba de beneficio; gastar ese tiempo en más planos. No animar en doses: con cámara siempre en marcha produce saltos.
9. **Imagen**: contraste y saturación hacia 0,45–0,55; sol lateral, sombras visibles y 2–3 momentos de luz por historia (día, tarde, noche clara).

### Gaps
- No encontré entrevistas ni desgloses verificables de animadores conocidos de Moon Animator con números; lo de DevForum es consejo general.
- Sin prueba de que las caras «meme» sobre cuerpos 3D superen a las sencillas: solo pruebas de autores.

## 3. Edición y sonido

### Takeaway
Un corte cada ~1,4 s sobre la palabra que nombra lo que se ve, una palabra por subtítulo al 67–70 % de la altura y música unos 7 dB bajo la voz. Los sonidos meme conocidos no tienen licencia clara: conviene generar versiones propias.

### Cited Findings
**Cortes**
- Mitad de los planos entre 0,97 y 1,88 s; p90 2,4 s; 40 cortes/min, en la palabra — [B, JSON](https://github.com/Stupi9/snx-style-skills/blob/main/snx-style/reference/style_measurements.json)
- 7 cortes por cada 10 s, parejo de principio a fin; 14 % de planos de más de 2 s para emoción o espectáculo. Todo a 1,0 s se siente picado — [A](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/BRANDBOOK.md)
- Reacercamiento en el mismo eje: válido si el tamaño cambia ≥1,6× sobre una palabra fuerte; si no, girar ≥30° para que no parezca error — [C, camera_and_shots](https://github.com/laSenu/roblox-in-this-town/blob/main/references/camera_and_shots.md)
- Cortes duros; destello blanco como mucho 1–2 por video y ausente en 21 de los 30 más vistos — [A, ANIMATION](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/ANIMATION.md)

**Subtítulos y gráficos**
- Una palabra a la vez, blanco con borde negro, centro a ~67–68 % de la altura — [A](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/BRANDBOOK.md), [B](https://github.com/Stupi9/snx-style-skills/blob/main/snx-style/SKILL.md)
- Color: A marca la palabra clave en rojo; C, en amarillo; B dice que los 20 más vistos no usan color. Sin consenso — mismas fuentes
- C admite 1–3 palabras en el tercio inferior — [C](https://github.com/laSenu/roblox-in-this-town/blob/main/references/viral_patterns.md)
- Caja segura estimada para caras y objetos: x 120–900, y 240–1260 px en 1080×1920 — [C, craft](https://github.com/laSenu/roblox-in-this-town/blob/main/references/craft.md)
- Pegatinas cómicas en la palabra («???», «ZZZ», líneas de velocidad), de a una y 0,5–2 s, en vez de paneles de texto grandes — [C](https://github.com/laSenu/roblox-in-this-town/blob/main/references/animation_and_effects.md). B, en cambio, no ve interfaces superpuestas en su muestra.

**Sonido**
- ~19 efectos/min y 23 % de cortes con sonido — [A](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/BRANDBOOK.md)
- Música: −7 dB bajo la voz (los más bajos la llevan a −5,9: estorba), −14 LUFS y rango estrecho de ~2,2 LU (A); 8–12 dB bajo la voz (C) — [A](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/BRANDBOOK.md), [C](https://github.com/laSenu/roblox-in-this-town/blob/main/references/viral_patterns.md)
- Tono de narrador: mediana 188 Hz (A) y 170–213 Hz (C) — mismas fuentes. La voz del nicho suele ser una voz normal acelerada y subida de tono — [HITS](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/HITS-2026-11-28.md)
- Cola tras la última palabra: 0,3 s — [A](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/BRANDBOOK.md)

**Sonidos meme y derechos**
- Remotion ofrece «vine boom», pero avisa que **no está publicado bajo licencia libre explícita** y no se responsabiliza — [Remotion](https://www.remotion.dev/docs/sfx/vine-boom) [OFICIAL]
- Su origen probable es un paquete comercial de Bluezone — [Know Your Meme](https://knowyourmeme.com/memes/vine-boom-sound-effect)
- Un Short de **más de 1 minuto** con cualquier reclamo activo de derechos queda **bloqueado en todo el mundo**; los de ≤1 min no tienen esa regla — [Ayuda de YouTube](https://support.google.com/youtube/answer/15424877?hl=en) [OFICIAL]
- Incluso sonidos CC0 han recibido reclamos, que suelen resolverse disputando — [Freesound](https://www.freesound.org/forum/legal-help-and-attribution-questions/45184/)

**Primer fotograma**
- Ver ganchos: personaje grande en movimiento. Desde el 24-jul-2026 las miniaturas propias en Shorts son solo para socios (`investigacion-viralidad-2.md`).

### Inferences
- **La música está quizá demasiado baja**: el manual pide 18–25 dB bajo la voz; los éxitos medidos, 7–12. Probar −10 a −12 dB. La forma de medir puede ser distinta: subir de a poco y revisar en celular.
- **Efectos: mejor menos y más claros.** Con 27–49 declarados/min, priorizar un sonido por acción visible, *whoosh* en 1 de cada 4 cortes y un solo «sonido firma» por regla.
- **Sonidos meme**: crear con ElevenLabs equivalentes propios (golpe grave, «eh», disco rayado) y repetir 1–2 como marca. No descargar audios de memes.
- **Silencios**: 0,08–0,25 s entre frases y un único silencio dramático de 0,5 s. Lo pueden hacer `tighten.mjs` y `timeline.mjs`.
- **Velocidad**: ElevenLabs a ~1,2 y, si hace falta, acelerar 1,08–1,12× después. Con pausas cortas se llega a ~3,0–3,3 palabras/s. Regenerar marcas de tiempo tras el cambio.
- **Portada**: fotograma 0 = JC en plano medio, inclinado, a mitad de acción, con el objeto-regla. La posición de subtítulo (67–70 %) no debe taparlo.

### Gaps
- Sin mediciones públicas de volumen de efectos respecto a la voz ni del efecto de un sonido meme en la retención.
- La cifra de silencio y ritmo proviene de videos en inglés.

## 4. Herramientas: ¿qué añade algo real a Blender 5.3 + ElevenLabs + Remotion?

### Takeaway
No hace falta cambiar de sistema ni instalar una habilidad de «viralidad»: ninguna demuestra que suba vistas. Lo útil es **copiar reglas y dos o tres verificadores** de repositorios MIT, sumar animaciones CC0 y automatizar el control de ritmo y la lectura de retención. No instalé ni ejecuté nada de terceros.

### Cited Findings
Estrellas y fechas leídas de la API de GitHub el 21-dic-2026. Todo es gratis salvo indicación.

**Recomendado**
| Herramienta | Licencia · estado | Qué aporta que no tenemos | Seguridad y pegas |
|---|---|---|---|
| [snx-style-skills](https://github.com/Stupi9/snx-style-skills) | MIT · 22★ · 4-dic-2026 | `mod_camqa.py` (cámara dentro de pared, sujeto tapado), `mod_intersect.py` (atravesamientos) y JSON con medidas | Los 4 scripts cuyos `import` revisé solo usan Blender/NumPy y librería estándar, sin red. Dependen de `bd.py`. Autor nuevo, un solo empujón. Declara Blender 4.2+; probar en 5.3 |
| [blender-3d-shorts](https://github.com/nurdamiron/claude-skill-blender-3d-shorts) | MIT · 1★ · 15-dic-2026 | `physics_check.py` (pies flotando, saltos) y `qa_compare.py` (cortes, plano más largo, LUFS). Probado en Blender 5.x | `qa_compare` ejecuta ffmpeg por subproceso; necesita ffmpeg completo y Python |
| [in-this-town-3d](https://github.com/vladgermanyuk/in-this-town-3d) | MIT · 0★ · 2-dic-2026 | **Solo leer**: BRANDBOOK y ANIMATION, la mejor medición del nicho | **No ejecutar `install.sh`**: descarga ~1 GB, usa sudo/Homebrew y no soporta Windows nativo |
| [roblox-in-this-town](https://github.com/laSenu/roblox-in-this-town) | MIT (GitHub no la detecta) · 405★ · 20-nov-2026 | **Solo leer**: dirección, cámara y fallos resueltos. Hecho para Roblox Studio | Son textos; sin ejecutables |
| [Quaternius Universal Animation Library 1](https://quaternius.com/packs/universalanimationlibrary.html) y [2](https://quaternius.com/packs/universalanimationlibrary2.html) | CC0 · v2 de ene-2026 | 120+ y 130+ animaciones (caminar, correr, sentarse, caer, parkour). Versión gratis parcial en FBX/GLB; fuente de pago | Archivos de datos. Hay que pasar rotaciones a nuestros pivotes (sin esqueleto) |
| [Kenney audio](https://kenney.nl/assets/interface-sounds) | CC0 | Clics, golpes y pops de interfaz para el objeto-regla | Datos; riesgo mínimo |
| YouTube Analytics API | [OFICIAL](https://developers.google.com/youtube/analytics/metrics) · sin costo indicado | `audienceWatchRatio` y `relativeRetentionPerformance` (0,5 = mediana de videos de duración similar) por punto del video | Requiere que el usuario autorice `yt-analytics.readonly`. La página no menciona «visto vs. deslizado»: seguir leyéndolo en Studio |

**Opcional**
| Herramienta | Licencia · estado | Veredicto |
|---|---|---|
| [SMEAR](https://github.com/MoStyle/SMEAR) | GPL-3.0 · 75★ · v1.1.8 (20-nov-2025), repo activo 14-dic-2026 | Smears y líneas de movimiento, de un artículo de SIGGRAPH 2024. Desarrollado en Blender 4.2 y usado por paneles: probar un plano en 5.3 antes de adoptarlo. [Extensión oficial](https://extensions.blender.org/add-ons/smear/), sin permisos especiales declarados |
| [Rhubarb Lip Sync](https://github.com/DanielSWolf/rhubarb-lip-sync) | MIT · 2.934★ · v1.14.0 (3-abr-2025) | Formas de boca desde audio, con ejecutable para Windows. En español usa el modo `phonetic`, menos preciso. Solo para diálogos en primer plano: los éxitos no sincronizan narrador |
| [youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill) | MIT · 10.922★ · un solo empujón, 16-sep-2026 | Útil `retention.py` (lee la curva exportada de Studio). Su autor admite que `hookscore.py`, calibrado con 74 ganchos, casi no distingue éxitos de fallos del mismo creador. 176 asuntos abiertos |
| [claude-youtube](https://github.com/AgriciDaniel/claude-youtube) | MIT · 1.120★ · 15-dic-2026 | Generalista; se activa con palabras como «video» o «script» y chocaría con nuestras guías. Incluye autenticación de YouTube y un conector de datos externo. No instalar; leer el `shorts-playbook` |
| [PySceneDetect](https://github.com/Breakthrough/PySceneDetect) | BSD-3 · 5.868★ · 20-dic-2026 | Detección de cortes robusta. Pide Python, que no está instalado en el sistema; nuestro medidor en Node basta |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) / [whisper.cpp](https://github.com/ggml-org/whisper.cpp) | MIT · 27.685★ / 56.328★ · dic-2026 | Solo si se quiere transcribir referencias. Para lo nuestro, ElevenLabs ya puede dar tiempos |
| [Bundles GDC de Sonniss](https://gamefromscratch.com/sonniss-27-5gb-sound-effect-giveaway-at-gdc-2024/) | Libre de regalías; prohíbe entrenar IA | Foley real, pero pesa decenas de GB: bajar solo si falta algo |
| [Mixamo](https://community.adobe.com/questions-696/mixamo-faq-licensing-royalties-ownership-eula-and-tos-589400) | Uso comercial permitido según el foro de Adobe | Más variedad, pero exige cuenta y sus términos de IA están poco claros. Quaternius primero |

**Descartar**
- [Mapeadores de movimiento y físicas de huesos](https://extensions.blender.org/) (Wiggle 2, retarget): son para esqueletos; nuestros avatares van por piezas.
- [blender-mcp](https://github.com/ahujasid/blender-mcp) (GPL-3.0, 40.547★): sirve para manejar Blender en vivo. Ya trabajamos por scripts sin ventana, y añade un canal que ejecuta código.
- [claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts) (MIT, 7.437★): otro estilo (2D en mundo 3D con three.js); incluye fotogramas ajenos como referencia.
- Otros kits «In this town» ([Roblox-shorts-kit](https://github.com/kuorwel/Roblox-shorts-kit), [blox-studio](https://github.com/BetaVersionHQ/beta-version-blox-studio), [in-this-town-skill](https://github.com/yousufhassan02/in-this-town-skill)): repiten lo que ya hacemos y llevan al aspecto genérico.

### Inferences
**Orden propuesto**
1. **Control de ritmo propio** (ya funciona como prueba): mide palabras/s, cortes, mediana de plano, color y silencios de cualquier MP4, con Node y el ffmpeg de Remotion. Conviene llevarlo a `isla/tools/` como puerta antes de publicar. Umbrales: ≥3,0 palabras/s, mediana ≤1,6 s, ≤20 % de planos de más de 2 s, ≥1 corte en los primeros 2 s, saturación ≥0,42, silencios ≤0,3 s salvo uno.
2. Reescribir en el kit las ideas de `mod_camqa`, `mod_intersect` y `physics_check` (MIT: conservar el aviso de licencia si se copia código).
3. Convertir 10–15 clips de Quaternius en curvas de hombros, caderas, cuello y torso guardadas en JSON: carrera de pánico, tropiezo, caída, sentarse, celebrar, discutir.
4. Autorizar YouTube Analytics y comparar cada caída con el guion.
5. Probar SMEAR en un solo plano.

**Seguridad general.** Un `SKILL.md` ajeno son instrucciones para el agente: leer antes, fijar una versión concreta, no correr instaladores y no darles claves. Las estrellas no garantizan calidad: hay un repositorio con más de 10 mil y un único día de actividad.

### Gaps
- No ejecuté ningún complemento en Blender 5.3; la compatibilidad es la declarada.
- Revisé los `import` de 7 scripts de los dos primeros repositorios, no su código completo.
- No confirmé los límites de la licencia gratuita de Remotion ni los términos vigentes de Mixamo.

## 5. Prioridades: ¿qué cambiar en el próximo video?

### Takeaway
Primero ritmo y movimiento, que es donde más lejos estamos; después, densidad de chistes y pista sembrada. Es una hipótesis razonable, no una garantía: con ritmo correcto también hay videos que fracasan.

### Cited Findings
- El ritmo es condición de entrada y la historia separa a los mejores — [A](https://github.com/vladgermanyuk/in-this-town-3d/blob/main/references/BRANDBOOK.md), [C](https://github.com/laSenu/roblox-in-this-town/blob/main/references/viral_patterns.md)

### Inferences
| # | Cambio | Hoy | Meta |
|---|---|---|---|
| 1 | Palabras por video de 50–57 s | 120 | 150–185 |
| 2 | Palabras/s, total | ~2,1 | 3,0–3,3 |
| 3 | Mediana de plano | 1,7–3,2 s | 1,3–1,6 s (≈35–40 planos) |
| 4 | Cortes en los primeros 3 s | 0–2 | 2 |
| 5 | Planos con cámara quieta | sin medir | 0 |
| 6 | Cambios de cara | sin medir | 10–13 por video |
| 7 | Chistes con detalle y número | ~3 | 5–6 |
| 8 | Pista del giro | a veces ausente | sembrada antes del 25 %, pagada al ~72 % |
| 9 | Objeto-regla en pantalla | sí en «verguenza» | en la mayoría de los planos |
| 10 | Saturación | 0,24–0,43 | 0,45–0,55 |

- **Costo de render**: más cortes no significan más fotogramas. El trabajo extra es de colocación; se reduce reutilizando 2–3 lugares con 4–5 cámaras cada uno, que además es lo que hacen los éxitos.
- **Prueba limpia**: rehacer el montaje de una historia ya hecha con pausas recortadas y reencuadres, y comparar «visto vs. deslizado» y retención con «verguenza». No borrar ni resubir el original.

### Gaps
- Sin la curva de retención real no se puede confirmar en qué segundo se va la gente.
