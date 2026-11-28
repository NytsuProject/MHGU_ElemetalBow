# Balance por elemento — Iteración 04

Fecha: 2026-11-28.  
Estado: análisis de candidatos experimentales; no hay excepciones aprobadas para el juego.

## 1. Pregunta y evidencia

Se pregunta qué elementos necesitan correcciones distintas y si las excepciones de perfil de G están justificadas. La fuente es `results/RESULTADOS_PAQUETES_EFG.csv`, sobre las 762 hitzones favorables y las mismas builds de modalidad B.

## 2. Media por perfil

| Perfil | I03 integral | E | F | G | G: victorias/n | G: p10 |
|---|---:|---:|---:|---:|---:|---:|
| Rapid/Fuego | −1,3578% | −6,2752% | −7,8787% | +8,1412% | 37/58 | −11,0711% |
| Rapid/Agua | −9,6118% | −12,6351% | −15,6986% | +0,1177% | 20/42 | −19,4342% |
| Rapid/Hielo | −15,1854% | −18,1103% | −20,8646% | −5,1573% | 21/57 | −27,1152% |
| Rapid/Trueno | −9,2180% | −13,8707% | −15,8438% | +1,4566% | 32/70 | −17,6365% |
| Rapid/Dragón | +2,6003% | −1,8814% | −1,8814% | +13,7192% | 16/27 | −8,7834% |
| Spread/Fuego | +61,5058% | +32,7714% | +55,3343% | +38,7896% | 58/58 | +17,4824% |
| Spread/Agua | +63,1863% | +30,8734% | +50,8667% | +38,9882% | 42/42 | +14,5647% |
| Spread/Hielo | +35,4408% | +15,4454% | +29,2553% | +22,0416% | 50/57 | −0,9588% |
| Spread/Trueno | +27,9699% | +9,2933% | +22,3885% | +15,2655% | 57/70 | −1,5122% |
| Spread/Dragón | +30,2291% | +8,6801% | +24,5019% | +18,8679% | 23/27 | −0,7232% |
| Pierce/Fuego | +69,7226% | +25,0217% | +57,8807% | +32,3124% | 58/58 | +12,3857% |
| Pierce/Agua | +56,3921% | +24,7121% | +48,2191% | +32,6944% | 42/42 | +14,0231% |
| Pierce/Hielo | +57,2483% | +22,9064% | +48,3106% | +30,2375% | 57/57 | +5,4785% |
| Pierce/Trueno | +73,7106% | +25,9543% | +55,5051% | +34,3173% | 68/70 | +10,9645% |
| Pierce/Dragón | +63,7323% | +22,3843% | +50,4645% | +30,9667% | 27/27 | +7,7519% |

Los nombres de elemento se normalizan como `Dragon` en los CSV y `Dragón` en los informes.

## 3. Excepciones seleccionadas en G

G no usa la capa `byElement`. Usa `byProfile` para los 15 perfiles:

| Ámbito | Delta de `elementOffset` |
|---|---:|
| Los cinco Rapid | +0,20 |
| Spread/Fuego, Agua, Hielo y Trueno | −0,20 |
| Spread/Dragón | −0,10 |
| Los cinco Pierce | −0,20 |

Sobre E, G añade además +0,20 de offset y +0,10 de Raw en todas las etapas de progresión. Los offsets efectivos son:

| Ámbito | Rapid | Spread | Pierce |
|---|---:|---:|---:|
| Catálogo (`G_builds`) | +0,50 | −0,40; Dragón −0,30 | −0,40 |
| Progresión | +0,70 | −0,20; Dragón −0,10 | −0,20 |

Que todos los perfiles tengan excepción muestra que la capa de perfil se convirtió en una segunda calibración sistemática, no en un conjunto escaso de casos justificados. La búsqueda usa solo monstruos de calibración, pero el holdout no valida la corrección de Rapid.

## 4. Resultados en validación por monstruo

| Perfil | Victorias/n | Media | Mínimo | Máximo |
|---|---:|---:|---:|---:|
| Rapid/Fuego | 13/20 | +7,3419% | −15,6471% | +37,9568% |
| Rapid/Agua | 5/13 | −3,5128% | −28,0559% | +23,1632% |
| Rapid/Hielo | 10/22 | −1,9935% | −30,7343% | +71,2530% |
| Rapid/Trueno | 8/24 | −3,5270% | −26,5680% | +42,5327% |
| Rapid/Dragón | 4/7 | +9,5620% | −8,7834% | +36,2202% |
| Spread/Fuego | 20/20 | +37,9255% | +12,0316% | +74,3719% |
| Spread/Agua | 13/13 | +34,6020% | +3,7310% | +67,7305% |
| Spread/Hielo | 19/22 | +25,3944% | −5,4688% | +104,3794% |
| Spread/Trueno | 17/24 | +10,9286% | −9,2784% | +50,7092% |
| Spread/Dragón | 6/7 | +15,0326% | −0,7232% | +37,5090% |
| Pierce/Fuego | 20/20 | +31,5480% | +6,2016% | +64,9383% |
| Pierce/Agua | 13/13 | +29,0171% | +2,2989% | +55,2083% |
| Pierce/Hielo | 22/22 | +33,7413% | +1,1494% | +112,7083% |
| Pierce/Trueno | 23/24 | +28,2431% | −0,6322% | +84,6875% |
| Pierce/Dragón | 7/7 | +26,9052% | +7,7519% | +52,8662% |

Rapid/Agua, Rapid/Hielo y Rapid/Trueno tienen media negativa incluso en validación. Spread y Pierce mantienen medias superiores a los intervalos deseados. El holdout confirma el patrón familiar; no confirma una excepción elemental satisfactoria.

## 5. Lectura por elemento

### Rapid

- **Hielo** es el perfil más débil: −5,1573% global y −1,9935% en validación. Su mínimo es −30,7343%.
- **Agua y Trueno** quedan prácticamente en equilibrio global, pero con muchas pérdidas y medianas negativas.
- **Fuego** mejora a +8,1412%, pero su p10 sigue en −11,0711%.
- **Dragón** es el único claramente positivo, aunque +13,7192% puede ser excesivo en debilidades moderadas.

No hay base para una excepción elemental uniforme. Rapid necesita una revisión física/de secuencia antes de otra subida de elemento.

### Spread

Fuego y Agua son los mayores excesos en I03 y siguen cerca de +39% en G. Hielo, Trueno y Dragón son menores, pero también superan sus bandas en claras y muy altas. G reduce todos los perfiles respecto de I03, pero no los sitúa dentro del diseño.

### Pierce

Los cinco perfiles están entre +30,2375% y +34,3173% en G. Trueno y Fuego fueron los más altos en I03; en G la diferencia se reduce, pero todos necesitan recorte. Pierce/Trueno conserva dos pérdidas favorables, así que no basta con bajar elemento globalmente.

## 6. Conclusión

Las excepciones de G están estadísticamente documentadas en calibración, pero no son selectivas ni suficientes. Se recomienda:

1. Mantener separación por familia.
2. No añadir más excepciones de elemento en esta iteración.
3. Revisar primero Rapid/Hielo, Rapid/Agua y Rapid/Trueno con palancas físicas o de motion value.
4. Reducir Spread/Fuego, Spread/Agua y el conjunto de Pierce.
5. Revalidar cualquier excepción en un split nuevo para no reutilizar el holdout ya observado.
