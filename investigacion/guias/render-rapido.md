# Render más rápido sin perder calidad

Medido el 21-12-2026 con el video «Hoy mi papá es mi hijo» (1080×1920, 16 muestras, sombras altas) en un Ryzen 7 5700G con gráfica integrada. Regla: solo se aplica lo que deja la imagen igual.

## Dónde se va el tiempo
- La tarjeta gráfica trabaja al 92 %: es el límite. El procesador usa 2 de 8 núcleos.
- Un fotograma cuesta de 2,4 a 4,7 s. En interiores, las sombras suaves de las lámparas son un 32 %.

## Aplicado (imagen igual)
| Cambio | Ahorro | Comprobación |
|---|---|---|
| `--ligero`: fuera del render lo que pasa todo el tramo aparcado fuera de escena | 6 % por fotograma | 12 fotogramas: diferencia media 0,0000; máximo 5 de 255 en un punto aislado. Dos renders normales difieren entre sí hasta 9 |
| Montaje con `publico.mjs`: solo los archivos del video y no los 7 GB de todos | 1 min 30 s por montaje | mismo programa y mismos ajustes |

## Probado y descartado
| Idea | Resultado |
|---|---|
| Ocultar los escenarios vecinos | cambia las sombras del sol (hasta 59 de 255) |
| Vulkan en lugar de OpenGL | igual o algo más lento |
| Dos Blender a la vez | cada uno tarda el doble |
| Quitar luces lejanas | no ahorra |
| 1 rayo de sombra en vez de 2 | ahorra 10–16 %, pero cambia la imagen (hasta 26 de 255) |
| Menos muestras, sin rebotes, sin desenfoque | se nota |
| Montar con 8 núcleos en vez de 4 | mismo tiempo |

## Lo que de verdad lo haría mucho más rápido
El límite es la gráfica integrada. Una tarjeta dedicada, o una gráfica alquilada por horas, es lo único que da un salto grande con los mismos ajustes. No está medido aquí.
