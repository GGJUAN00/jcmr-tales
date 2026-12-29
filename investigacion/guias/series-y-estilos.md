# Miniseries y estilos de render (28-12-2026)

Medido con búsquedas públicas de YouTube (últimas 4 semanas, Shorts) y la API. La búsqueda favorece lo que ya funcionó: sirve para comparar, no para prometer vistas.

## ¿Funcionan las miniseries con capítulos?
| Prueba | Resultado |
|---|---|
| Capítulos frente a videos sueltos **del mismo canal** (9 canales pequeños comparables) | Los capítulos sacan 1,2 veces lo de los sueltos (mediana); ganan en 5 canales y pierden en 3 |
| Parte 2 o siguientes frente a la Parte 1 (19 canales) | La Parte 2 saca el **73 %** de la Parte 1 |
| Vistas típicas en canales pequeños, por tema de serie | «Tipos de…» 1.950 · abuela 1.433 · familia 1.354 · Roblox 1.324 · mamá 1.187 · escuela 1.159 · hermanos 1.145 |

**Conclusión:** numerar capítulos no multiplica las vistas y cada parte pierde público. Lo que sí funciona es un **elenco fijo con episodios que se entienden solos**. Así son nuestros videos de recuerdos: «Apagabas la tele» llegó a 109.280 vistas, «El control desconectado» a 30.981 y «LAVA» a 11.709.

YouTube lanzó el 23-09-2026 las «Series de Shorts», con temporadas, episodios, portadas propias y reproducción seguida ([blog de YouTube](https://blog.youtube/news-and-events/made-on-youtube-creators-shorts-series-tv-features/)). La prensa la sitúa en el Programa de Socios ([TechCrunch](https://techcrunch.com/2026/09/23/youtubes-new-short-series-feature-brings-episodic-viewing-to-shorts/)), y para entrar se necesitan 1.000 suscriptores ([ayuda de YouTube](https://support.google.com/youtube/answer/72851)). Hasta entonces, una lista de reproducción hace lo mismo.

## Estilos visuales
| Estilo | Vistas típicas (canales pequeños) | Nota |
|---|---|---|
| LEGO | 25.993 | Los éxitos usan personajes de marcas y series ajenas: no se puede copiar |
| Minecraft | 1.275 | |
| Anime | 964 | |
| Plastilina | 869 | |
| Roblox 3D (el nuestro) | 771 | Pero en NUESTRO canal ya llega a 109 K: manda la historia |
| 2D | 639 | |
| «Pixar» 3D | 54 | Lleno de videos hechos con IA |
| Peluche/fieltro | 16 | |

**Conclusión:** el estilo no explica las vistas; la historia y el tema sí. No conviene cambiar el aspecto del canal de golpe.

## Pruebas de render en nuestra escena (`isla/blender/estilos.py`)
Tiempos por fotograma, al 60 % de resolución y sin desenfoque de movimiento:

| Estilo | Tiempo (plano abierto / primer plano) | Resultado |
|---|---|---|
| Actual | 6,4 / 2,9 s | — |
| Cómic (contorno y 3 tonos) | 9,5 / 2,4 s | El más distinto; candidato a prueba A/B |
| Juguete (barniz y luz que entra en el material) | 5,0 / 3,3 s | Casi igual al actual |
| Cine (curva de contraste y contraluz) | 1,8 / 2,1 s | Casi igual al actual |
| Plastilina | 3,6 / 3,6 s | La textura en la cara se ve como granos: descartado así |
| Fieltro | 29,4 / 12,9 s | Pálido y 4 veces más lento: descartado |

AgX (el ajuste de color «de cine» de Blender) lava los colores del canal: no usarlo.
Cycles, el motor más famoso para imagen realista, en una gráfica integrada multiplicaría el tiempo muchas veces; tampoco es el aspecto del canal. El salto real de velocidad sigue siendo una gráfica dedicada o una alquilada (ver render-rapido.md).
