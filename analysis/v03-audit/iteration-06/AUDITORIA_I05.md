# Auditoría de coherencia de Iteración 05 — base para I06

Fecha: 2026-11-28.
Estado: recálculo conforme; esta auditoría no aprueba I05 ni valida mecánicas de Recomp.

## 1. Integridad y alcance

- Commit auditado: `a0fdecdbea559d870cfb05a7d75cd7935fce66a7`.
- Hashes de entrada verificados: **11/11**.
- Hashes de salida del checkpoint v7 verificados: **8/8**.
- Cinco CSV numéricos publicados son idénticos a los del checkpoint: **5/5**.
- Fuentes leídas en modo local; no se reconstruyeron curvas, no se ejecutó calibración y no se modificó ningún archivo de I05.

## 2. Conteos recalculados

| Comprobación | Recalculado | Declarado | Estado |
|---|---:|---:|---|
| Parejas de progresión | 29 | 29 | OK |
| Parejas not_equivalent | 29 | 29 | OK |
| Celdas de la matriz | 60 | 60 | OK |
| Celdas evaluables en proxy | 10 | 10 | OK |
| Celdas sin arco elemental | 2 | 2 | OK |
| Resultados principales | 128 | 128 | OK |
| Excepciones candidatas | 20 | 20 | OK |
| Sensibilidades | 927 | 927 | OK |
| Sensibilidades no disponibles | 27 | 27 | OK |
| Perfiles | 15 | 15 | OK |
| Etapas × familias evaluadas | 10 | 10 | OK |
| Recetas MHGU verificadas | 0 | 0 | OK |

Los **10 celdas evaluables** son 5 experimentales, 4 parciales y 1 fallida; las otras 2 carecen de arco elemental en el proxy. No deben confundirse con las **29 celdas** que conservan una pareja de progresión Raw/elemental.

## 3. Resultados I05 seleccionados

| Escenario | n favorables | Victorias | Derrotas | Media % | Mediana % | p10 % | Mín % | Máx % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| calibración / objetivo fijo | 23 | 21 | 2 | 15.4634 | 15.7927 | 1.5763 | -4.1553 | 42.6426 |
| calibración / ruta | 20 | 19 | 1 | 13.7416 | 14.2093 | 5.7589 | -4.1553 | 32.3420 |
| validación / objetivo fijo | 6 | 6 | 0 | 16.9011 | 16.7656 | 5.2377 | 2.4561 | 34.1344 |
| validación / ruta | 6 | 6 | 0 | 17.8130 | 18.1150 | 7.7462 | 6.3516 | 32.6322 |
| neutral suplementario | 0 | 1 | 5 | -14.2973 | -13.9853 | -23.4258 | -29.4982 | 1.4139 |

- Favorables aceptados: **55** filas; rutas no favorables excluidas: **3**.
- Neutral/resistente suplementario: **6** filas, **1** victoria(s) y **5** derrota(s). No hay una etiqueta resistente separada: las 6 filas son `neutral_resistente`.
- Excepciones candidatas: **20**; **18** ganan fuera de banda y **2** pierden en al menos un escenario. Ninguna está aprobada.

## 4. Perfiles

| Perfil | Filas | Favorables | Victorias | Derrotas | Media % |
|---|---:|---:|---:|---:|---:|
| Pierce/Agua | 2 | 1 | 1 | 0 | 42.6426 |
| Pierce/Dragon | 3 | 2 | 2 | 0 | 19.8122 |
| Pierce/Fuego | 4 | 2 | 2 | 0 | 2.0612 |
| Pierce/Hielo | 4 | 4 | 4 | 0 | 19.3001 |
| Pierce/Trueno | 6 | 6 | 6 | 0 | 13.0582 |
| Rapid/Agua | 4 | 4 | 4 | 0 | 29.0747 |
| Rapid/Dragon | 6 | 4 | 4 | 0 | 27.5972 |
| Rapid/Fuego | 2 | 2 | 2 | 0 | 6.3902 |
| Rapid/Hielo | 4 | 4 | 4 | 0 | 16.8732 |
| Rapid/Trueno | 6 | 6 | 6 | 0 | 10.4978 |
| Spread/Agua | 4 | 4 | 4 | 0 | 19.2070 |
| Spread/Dragon | 9 | 6 | 6 | 0 | 9.7118 |
| Spread/Fuego | 4 | 4 | 3 | 1 | 8.9409 |
| Spread/Hielo | 4 | 4 | 2 | 2 | 6.4008 |
| Spread/Trueno | 2 | 2 | 2 | 0 | 15.2111 |

**13/15 perfiles** no tienen pérdidas en sus filas favorables disponibles. Los dos con pérdidas son **Spread/Fuego y Spread/Hielo**. Esta cifra coincide con la recomendación publicada; las medias no eliminan las derrotas individuales.

## 5. Etapa × familia

| Etapa | Familia | Filas | Favorables | Victorias | Derrotas | Media % | p10 % | Cumple núcleo |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Alto_rango_proxy | Pierce | 2 | 2 | 2 | 0 | 15.2030 | 14.6059 | sí |
| Alto_rango_proxy | Rapid | 4 | 4 | 4 | 0 | 19.1059 | 15.7927 | no |
| Alto_rango_proxy | Spread | 5 | 4 | 4 | 0 | 12.7685 | 8.3558 | no |
| Bajo_rango_proxy | Pierce | 11 | 8 | 8 | 0 | 18.9306 | 10.1493 | sí |
| Bajo_rango_proxy | Rapid | 11 | 10 | 10 | 0 | 20.1608 | 5.7895 | no |
| Bajo_rango_proxy | Spread | 9 | 8 | 8 | 0 | 14.4539 | 10.6627 | sí |
| Desviante_rareza_11 | Pierce | 6 | 5 | 5 | 0 | 12.0176 | 5.0498 | no |
| Desviante_rareza_11 | Rapid | 2 | 2 | 2 | 0 | 9.6829 | 8.4751 | no |
| G_regular_proxy | Rapid | 5 | 4 | 4 | 0 | 18.1376 | 14.0130 | sí |
| G_regular_proxy | Spread | 9 | 8 | 5 | 3 | 7.5229 | -4.1553 | no |

Al reevaluar las 10 celdas disponibles, **4** cumplen el núcleo de aceptación: Alto_rango_proxy/Pierce, Bajo_rango_proxy/Pierce, Bajo_rango_proxy/Spread, G_regular_proxy/Rapid. Solo Alto/Pierce usa exclusivamente calibración; las otras tres incluyen validación. Siguen siendo resultados experimentales, no parámetros aprobados.

## 6. Dictamen

Las cifras solicitadas son reproducibles y no presentan contradicciones materiales con los documentos de I05. La base numérica queda sellada para I06, pero conserva sus bloqueos: 29/29 builds no equivalentes, 0 recetas MHGU verificadas, 0 mecanismos Recomp confirmados y ninguna validación favorable genuinamente inédita ejecutada.
