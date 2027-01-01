# Fórmula vigente (desde el 21-dic-2026, noche)

> **1-ene-2027 (manda sobre todo lo de abajo):** ganan el truco secreto de niño, la creencia que se vuelve real, el secreto de mamá descubierto de grande y «¿Cómo ___ CADA generación?» (500–2.100 vistas/h). Pierden las frases y reglas de papás y los números de meme (30–190 vistas/h). Los compartidos son lo que dispara un video. Detalle y reglas en [analisis-1ene.md](analisis-1ene.md).

> **1-ene-2027, títulos y horas:** títulos de máximo 8 palabras y sin hashtags (van en la descripción), con plantilla fija por serie; probar 45–50 s en los formatos de tres partes; horas fijas; 3 videos al día solo si los tres cumplen la fórmula. Ver [titulos-horas-enganche-1ene.md](titulos-horas-enganche-1ene.md).

> **31-dic-2026 (datos propios, manda sobre todo lo de abajo):** los recuerdos de infancia de 32–40 s tienen mediana de 30 mil vistas; los videos largos de «En este pueblo», 1,5 mil. Gana el truco o creencia de niño que todos hicieron, en segunda persona, pensado para compartir. Las reglas 2–6 de abajo quedan sustituidas por las de [analisis-31dic.md](analisis-31dic.md).

> **29-dic-2026:** «Apagabas la tele» llegó a 148 mil y «67 grados» se quedó en 1,9 mil. Las frases de mamá están quemadas (10–15 copias por frase esta semana). Formato nuevo: **«Cada generación…»** con la misma familia en 1985, 2005 y 2026 (nadie lo hace en español). Ver [investigacion-29dic.md](investigacion-29dic.md).

> **Dato propio (27-dic-2026):** el 67 % de quienes nos ven tiene entre 25 y 44 años y la caída fuerte está en los segundos 5–8. Escribir para adultos con nostalgia y poner un segundo gancho antes del segundo 5. Detalle en `recuerdos-infancia.md`.
Manda sobre las demás guías cuando se contradigan. Evidencia: `reports/Nichos virales de Shorts animados.md` y `research_notes/Nichos virales de Shorts animados/datos_youtube.md`. Son correlaciones: se comprueba con los números del canal.

> **26-dic-2026:** nicho nuevo propuesto: **recuerdos de infancia con giro**, 23–37 s, narrador en segunda persona: ver [recuerdos-infancia.md](recuerdos-infancia.md). Sustituye a «En este pueblo…» y al sketch familiar.

1. **JC es el protagonista** de la mayoría de los videos: `import isla_jc as JC; jc = JC.make_jc(loc, yaw)`; `props=False` en interiores estrechos o sentado. No usar `isla_rbx2.make_jc` (modelo viejo) en proyectos nuevos. Referencias: `isla/personajes/jc/`.
2. **Tema:** regla imposible sobre familia, escuela, quien te gusta, comida o miedo a que te descubran. Un deseo humano claro antes del segundo 10.
3. **Título:** advertencia de 3–5 palabras en mayúsculas o frase que ya cuenta el enredo (probar tres de cada una). «En este pueblo» rinde bien pero está lleno de copias: preferir lugar propio («En mi casa…», «En mi escuela…»). Buscar el título en YouTube antes de producir. Probar #roblox solo si el usuario lo aprueba (#historiasroblox no).
4. **Duración:** 32–40 s (actualizado el 31-dic-2026; los de 75–110 s no pasaron de 4 mil vistas).
5. **Ritmo:** 3,3–3,8 palabras/s, sin silencios de más de 0,5 s salvo uno antes del giro; plano nuevo cada 1,3–1,8 s; cámara que siempre empuja; reacción después de cada chiste.
6. **Guion:** frase 1 = enredo personal («Hoy mi papá es mi hijo»); frase 2 = regla; frase 3 = pregunta abierta con un objeto; 4–6 ejemplos cómicos concretos; «todos menos yo»; pista sembrada; vuelta cada 15–20 s; giro al 70–80 %; última frase = eco de la primera.
7. **Imagen:** contraste y color saturado, luz media 100–120 de 255, exteriores grandes, el objeto de la regla siempre a la vista. Subtítulo de una palabra al 67–70 % de la altura. Sin tarjetas grandes: como mucho el título del primer segundo.
8. **Público general, 13+**; nunca dirigido a niños. Trama y desenlace distintos en cada video.
9. **Medir:** `node isla/tools/ritmo.mjs <proyecto>` antes de publicar; vistas a las 48 h, 7 y 30 días. Metas propias a 48 h: 65 % eligieron verlo, 60 % de porcentaje medio visto, más de 2.000 vistas; a 7 días, 4.000 o más. Si un video hace 3 veces la mediana, otra historia del mismo tema con conflicto y final nuevos; evitar «Parte 2». No borrar y volver a subir. Me gusta de 3–5 % no es una meta: lo normal del nicho es 1,4–2,4 %.

10. **Retención:** cumplir las nueve reglas de [retencion.md](retencion.md), empezando por la prueba muda de los 3 primeros segundos.

## Saturación por nicho (medido el 21-dic-2026 con la API de YouTube)
Cómo repetirlo: `youtube.mjs mercado <consultas con order=date, hasta=5> salida.json` y luego `node isla/tools/saturacion.mjs salida.json 10`.
Ojo: la búsqueda de YouTube favorece los videos que ya tienen vistas; sirve para comparar nichos, no para prometer cifras.

| Nicho | Canales < 10 mil subs que pasan de 10 mil vistas | Lectura |
|---|---|---|
| «En este pueblo…» con regla nueva | 64 % (161 videos, 133 canales) | seguir aquí, con una regla que no exista |
| «Y si tu mamá…» | 22 % en la muestra por fecha | explotó en noviembre (mediana 208 mil) y se llenó de copias: 3.500 y luego 1.600 en diciembre |
| «Lo que dice mamá se cumple» | muchas copias entre 1 y 3 mil | quemado, no hacer |
| Reglas del turno de noche | 0 % | evitar |
| Acertijos «¿quién miente?» | 5 % | evitar |
| Soy un NPC | 0 % | evitar |

- Dentro del pueblo, lo mejor en canales pequeños: palabras/nombres, mentiras, dinero, cambios en el cuerpo y «todos menos yo» (medianas de 22 a 31 mil; muestras de 6 a 20 videos).
- Los personajes de moda (memes) dan más vistas, pero son de otros: no usarlos.
- La duración no decide: 45-75 s y 110-182 s rinden parecido en el pueblo.
- **Marcador fijo en pantalla** (del canal que lidera «Y si tu madre…», mediana 2,6 millones): contador + reloj arriba durante todo el video. Usarlo cuando la regla tenga plazo o cantidad.

## Idioma (medido el 21-dic-2026): español primero, inglés como segunda pista
Todos los videos (también los que fallaron) de canales con menos de 10 mil subs y menos de 75 días, formato «En este pueblo» / «In this town»:
| | Español (27 canales) | Inglés (32) |
|---|---|---|
| mediana del canal típico | 4.747 | 2.631 |
| primeros 10 videos | 4.546 | 2.422 |
| videos con menos de 2 mil | 32 % | 39 % |
| canales con algún video de más de 100 mil | 22 % | 34 % |
- La búsqueda por fecha decía lo contrario (inglés 25 mil, español 13 mil) porque YouTube enseña sobre todo los que funcionaron. Vale la tabla de canales completos. Es un solo formato: los demás quedaron sin medir por la cuota diaria.
- Pago por mil vistas de Shorts (estimaciones de terceros, no oficiales): EE. UU. 0,21-0,33 USD; México ~0,04; España ~0,06; Colombia sin dato.
- YouTube permite varias pistas de audio en un mismo Short (requiere «funciones avanzadas» en el canal) y muestra a cada persona la de su idioma. El doblaje automático puede rechazar voces muy rápidas, como las nuestras: mejor pista propia.
- **Decisión:** audio original y textos en pantalla en español; título y descripción también en inglés (`publicar.json` → `en: {title, description}`); pista de audio en inglés por video, que se sube a mano en Studio (Idiomas → Añadir idioma → Doblaje).
- **Revisar** tras 8-10 videos: si más del 20 % de las vistas viene de países de habla inglesa, probar un canal aparte en inglés.
