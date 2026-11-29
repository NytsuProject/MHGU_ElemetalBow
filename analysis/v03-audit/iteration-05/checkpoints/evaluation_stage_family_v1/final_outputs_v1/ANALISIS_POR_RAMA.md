# Análisis por rama — Iteración 05

Fecha: 2026-11-28.  
Estado: análisis del modelo local; ninguna arma ni excepción está aprobada para implementación.

## 1. Alcance y límites

Se evalúan las 29 parejas de progresión guardadas, con las mismas builds y objetivos para `v03_baseline` e `I05_selected`. La matriz tiene 60 celdas: 29 con progresión aproximada, 26 sin arco elemental y 5 sin referencia Raw. Las 29 parejas son no equivalentes en habilidades; igual gasto de ranuras no demuestra causalidad exclusiva del arma. Las etapas son proxies de rareza y las recetas siguen siendo candidatas.

La validación I05 usa solo el monstruo 67 en estas parejas. No existe una fila favorable genuinamente inédita. Los resultados son daño modelado por 60 liberaciones, no DPS ni mediciones de Recomp.

## 2. Resultado por etapa y familia

| Etapa | Familia | n favorable | Victorias | Derrotas | Media % | Mediana % | p10 % | Mín % | Máx % |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Alto_rango_proxy | Pierce | 2.00 | 2.00 | 0.00 | 15.20 | 15.20 | 14.61 | 14.46 | 15.95 |
| Alto_rango_proxy | Rapid | 4.00 | 4.00 | 0.00 | 19.11 | 18.04 | 15.79 | 15.79 | 24.56 |
| Alto_rango_proxy | Spread | 4.00 | 4.00 | 0.00 | 12.77 | 13.05 | 8.36 | 8.02 | 16.96 |
| Bajo_rango_proxy | Pierce | 8.00 | 8.00 | 0.00 | 18.93 | 17.61 | 10.15 | 1.25 | 42.64 |
| Bajo_rango_proxy | Rapid | 10.00 | 10.00 | 0.00 | 20.16 | 17.95 | 5.79 | 5.76 | 39.12 |
| Bajo_rango_proxy | Spread | 8.00 | 8.00 | 0.00 | 14.45 | 15.70 | 10.66 | 7.04 | 18.21 |
| Desviante_rareza_11 | Pierce | 5.00 | 5.00 | 0.00 | 12.02 | 9.67 | 5.05 | 2.87 | 20.40 |
| Desviante_rareza_11 | Rapid | 2.00 | 2.00 | 0.00 | 9.68 | 9.68 | 8.48 | 8.17 | 11.19 |
| G_regular_proxy | Rapid | 4.00 | 4.00 | 0.00 | 18.14 | 17.97 | 14.01 | 13.34 | 23.27 |
| G_regular_proxy | Spread | 8.00 | 5.00 | 3.00 | 7.52 | 3.95 | -4.16 | -4.16 | 32.63 |

## 3. Separación de calibración y validación

| Split | Escenario | n favorable | Victorias | Derrotas | Media % | Mín % | Máx % |
|---|---|---:|---:|---:|---:|---:|---:|
| calibration | stage_fixed | 23.00 | 21.00 | 2.00 | 15.46 | -4.16 | 42.64 |
| calibration | stage_route | 20.00 | 19.00 | 1.00 | 13.74 | -4.16 | 32.34 |
| validation | stage_fixed | 6.00 | 6.00 | 0.00 | 16.90 | 2.46 | 34.13 |
| validation | stage_route | 6.00 | 6.00 | 0.00 | 17.81 | 6.35 | 32.63 |

La validación no se usó para seleccionar parámetros, pero no es una validación independiente de mecánicas ni de datos.

## 4. Déficit físico y exceso elemental

La contribución física es `(físico elemental − físico Raw) / total Raw × 100`; la elemental se calcula igual sobre el componente elemental. Ambas se expresan en puntos porcentuales. `Exceso` significa que alguna fila favorable supera el techo de su banda; `déficit` significa que alguna fila queda por debajo del piso.

| Rama | Arma | Niveles | Raw curva | Elemento curva | Físico pp | Elemento pp | Déficit físico | Exceso elemental | Estado |
|---:|---|---:|---|---:|---:|---:|:---:|:---:|---|
| 45 | Vanagloria de ceniza | 7.00 | 150->300 | 10->26 | -43.07 | 49.60 | sí | no | gana_pero_fuera_de_banda |
| 44 | Maná elíseo | 7.00 | 130->260 | 10->32 | -49.14 | 84.82 | sí | sí | gana_pero_fuera_de_banda |
| 34 | Arco de pelaje | 7.00 | 80->260 | 15->32 | -51.41 | 69.40 | sí | no | gana_dentro_de_banda |
| 6 | Supersónico | 8.00 | 100->270 | 10->33 | -43.16 | 50.26 | sí | no | gana_pero_fuera_de_banda |
| 50 | Arco Hamal | 6.00 | 160->360 | 10->30 | -25.25 | 57.81 | sí | sí | gana_pero_fuera_de_banda |
| 31 | Gran arco Kut-Ku | 8.00 | 90->270 | 12->25 | -48.77 | 63.83 | sí | no | gana_pero_fuera_de_banda |
| 11 | Arco guerra pinzador | 8.00 | 110->260 | 15->26 | -54.10 | 65.71 | sí | no | gana_pero_fuera_de_banda |
| 28 | Tirador Khezu | 7.00 | 80->260 | 10->26 | -42.07 | 57.32 | sí | no | gana_dentro_de_banda |
| 46 | Visión del vacío | 6.00 | 140->260 | 12->22 | -42.72 | 59.11 | sí | no | gana_dentro_de_banda |
| 16 | Llama rubí Saule | 7.00 | 130->300 | 10->22 | -42.47 | 45.11 | sí | no | gana_pero_fuera_de_banda |
| 36 | Drothdymion | 8.00 | 100->300 | 10->24 | -43.73 | 84.87 | sí | sí | gana_pero_fuera_de_banda |
| 5 | Arko Du blanco | 8.00 | 100->240 | 10->33 | -53.23 | 74.21 | sí | no | gana_dentro_de_banda |
| 4 | Arko Du amarillo | 8.00 | 90->260 | 10->34 | -48.47 | 64.60 | sí | no | gana_pero_fuera_de_banda |
| 61 | Arco Fatalis | 6.00 | 140->310 | 12->20 | -33.01 | 53.51 | sí | no | gana_dentro_de_banda |
| 8 | Anomalía absoluta | 7.00 | 190->330 | 10->18 | -31.56 | 53.80 | sí | sí | gana_pero_fuera_de_banda |
| 26 | Incendio cobalto | 5.00 | 180->300 | 10->25 | -36.85 | 53.17 | sí | no | gana_dentro_de_banda |
| 97 | Arco Valanga ámbar | 5.00 | 170->270 | 12->20 | -36.35 | 53.34 | sí | no | gana_dentro_de_banda |
| 47 | Inocencia | 6.00 | 210->280 | 8->15 | -31.83 | 40.54 | sí | no | gana_pero_fuera_de_banda |
| 52 | Arco rayo zar bestia | 5.00 | 200->300 | 17->22 | -33.29 | 49.53 | sí | no | gana_pero_fuera_de_banda |
| 101 | Orcus Sagittus | 3.00 | 300->320 | 19->21 | -32.43 | 46.99 | sí | no | gana_dentro_de_banda |
| 92 | Victoria laureada | 3.00 | 270->300 | 31->35 | -40.23 | 61.99 | sí | no | gana_dentro_de_banda |
| 55 | Hecate Claroluna | 5.00 | 190->260 | 16->32 | -55.16 | 58.23 | sí | no | pierde_en_al_menos_un_escenario |
| 104 | Elizabeth atenta | 3.00 | 220->250 | 26->30 | -50.80 | 78.03 | sí | sí | gana_pero_fuera_de_banda |
| 57 | Destrucción de Ukanlos | 5.00 | 240->340 | 9->13 | -45.64 | 41.64 | sí | no | pierde_en_al_menos_un_escenario |
| 89 | Arco dragón del caos | 3.00 | 220->250 | 24->26 | -53.15 | 57.66 | sí | no | gana_pero_fuera_de_banda |
| 84 | Arco Zilvolt | 5.00 | 260->300 | 21->25 | -36.22 | 46.06 | sí | no | gana_pero_fuera_de_banda |
| 77 | Arco vals ígneo | 15.00 | 160->270 | 7->31 | -54.90 | 58.28 | sí | no | gana_pero_fuera_de_banda |
| 86 | Arquero Glacial | 5.00 | 260->320 | 18->20 | -45.87 | 65.70 | sí | sí | gana_pero_fuera_de_banda |
| 78 | Rayo retumbante | 15.00 | 150->330 | 7->19 | -42.70 | 52.72 | sí | no | gana_pero_fuera_de_banda |

Estados de rama: `gana_dentro_de_banda`: 9; `gana_pero_fuera_de_banda`: 18; `pierde_en_al_menos_un_escenario`: 2.

## 5. Evaluación individual de las 29 armas

| Etapa/perfil | Arma | Rama | Fijo % | Ruta % | Neutral % | Roles equivalentes | Necesidad direccional |
|---|---|---:|---:|---:|---:|---:|---|
| Bajo_rango_proxy/Rapid/Fuego | Vanagloria de ceniza | 45 | 5.76 | 7.02 | — | 1.00 | investigar_raw_y_elemento_especificos_por_rama |
| Bajo_rango_proxy/Rapid/Agua | Maná elíseo | 44 | 39.12 | 32.34 | — | 1.00 | investigar_reduccion_elemental_o_recubrimientos_por_rama |
| Bajo_rango_proxy/Rapid/Hielo | Arco de pelaje | 34 | 17.95 | 17.95 | — | 1.00 | sin_ajuste_individual_justificado |
| Bajo_rango_proxy/Rapid/Trueno | Supersónico | 6 | 8.90 | 5.79 | — | 1.00 | investigar_raw_y_elemento_especificos_por_rama |
| Bajo_rango_proxy/Rapid/Dragon | Arco Hamal | 50 | 34.13 | 32.63 | 1.41 | 1.00 | investigar_reduccion_elemental_o_recubrimientos_por_rama |
| Bajo_rango_proxy/Spread/Fuego | Gran arco Kut-Ku | 31 | 12.34 | 18.00 | — | 1.00 | investigar_raw_y_elemento_especificos_por_rama |
| Bajo_rango_proxy/Spread/Agua | Arco guerra pinzador | 11 | 15.52 | 7.04 | — | 1.00 | investigar_raw_y_elemento_especificos_por_rama |
| Bajo_rango_proxy/Spread/Trueno | Tirador Khezu | 28 | 18.21 | 12.22 | — | 1.00 | sin_ajuste_individual_justificado |
| Bajo_rango_proxy/Spread/Dragon | Visión del vacío | 46 | 16.43 | 15.87 | -17.35 | 1.00 | sin_ajuste_individual_justificado |
| Bajo_rango_proxy/Pierce/Fuego | Llama rubí Saule | 16 | 1.25 | 34.06 | — | 1.00 | investigar_raw_y_elemento_especificos_por_rama |
| Bajo_rango_proxy/Pierce/Agua | Drothdymion | 36 | 42.64 | 62.66 | — | 1.00 | investigar_reduccion_elemental_o_recubrimientos_por_rama |
| Bajo_rango_proxy/Pierce/Hielo | Arko Du blanco | 5 | 18.11 | 19.86 | — | 1.00 | sin_ajuste_individual_justificado |
| Bajo_rango_proxy/Pierce/Trueno | Arko Du amarillo | 4 | 15.99 | 13.96 | — | 1.00 | investigar_raw_y_elemento_especificos_por_rama |
| Bajo_rango_proxy/Pierce/Dragon | Arco Fatalis | 61 | 17.10 | 22.52 | -12.38 | 1.00 | sin_ajuste_individual_justificado |
| Alto_rango_proxy/Rapid/Agua | Anomalía absoluta | 8 | 24.56 | 20.28 | — | 1.00 | investigar_reduccion_elemental_o_recubrimientos_por_rama |
| Alto_rango_proxy/Rapid/Hielo | Incendio cobalto | 26 | 15.79 | 15.79 | — | 1.00 | sin_ajuste_individual_justificado |
| Alto_rango_proxy/Spread/Hielo | Arco Valanga ámbar | 97 | 16.96 | 16.96 | — | 1.00 | sin_ajuste_individual_justificado |
| Alto_rango_proxy/Spread/Dragon | Inocencia | 47 | 8.02 | 9.14 | -15.34 | 1.00 | investigar_raw_y_elemento_especificos_por_rama |
| Alto_rango_proxy/Pierce/Trueno | Arco rayo zar bestia | 52 | 15.95 | 14.46 | — | 1.00 | investigar_raw_y_elemento_especificos_por_rama |
| G_regular_proxy/Rapid/Trueno | Orcus Sagittus | 101 | 15.59 | 13.34 | — | 2.00 | sin_ajuste_individual_justificado |
| G_regular_proxy/Rapid/Dragon | Victoria laureada | 92 | 23.27 | 20.36 | -12.63 | 0.00 | sin_ajuste_individual_justificado |
| G_regular_proxy/Spread/Fuego | Hecate Claroluna | 55 | -0.03 | 5.45 | — | 2.00 | investigar_raw_y_elemento_especificos_por_rama |
| G_regular_proxy/Spread/Agua | Elizabeth atenta | 104 | 32.63 | 21.63 | — | 3.00 | investigar_reduccion_elemental_o_recubrimientos_por_rama |
| G_regular_proxy/Spread/Hielo | Destrucción de Ukanlos | 57 | -4.16 | -4.16 | — | 2.00 | investigar_raw_y_elemento_especificos_por_rama |
| G_regular_proxy/Spread/Dragon | Arco dragón del caos | 89 | 2.46 | 6.35 | -29.50 | 3.00 | investigar_raw_y_elemento_especificos_por_rama |
| Desviante_rareza_11/Rapid/Trueno | Arco Zilvolt | 84 | 11.19 | 8.17 | — | 1.00 | investigar_raw_y_elemento_especificos_por_rama |
| Desviante_rareza_11/Pierce/Fuego | Arco vals ígneo | 77 | 2.87 | 44.66 | — | 1.00 | investigar_raw_y_elemento_especificos_por_rama |
| Desviante_rareza_11/Pierce/Hielo | Arquero Glacial | 86 | 18.82 | 20.40 | — | 1.00 | investigar_reduccion_elemental_o_recubrimientos_por_rama |
| Desviante_rareza_11/Pierce/Trueno | Rayo retumbante | 78 | 9.67 | 8.32 | — | 1.00 | investigar_raw_y_elemento_especificos_por_rama |

## 6. Excepciones candidatas

Hay 2 ramas con alguna derrota favorable y 18 que ganan pero quedan fuera de banda. Se conservan como candidatos de investigación, no como overrides aprobados.

| Perfil | Arco | Motivo | Acción permitida ahora |
|---|---|---|---|
| Rapid/Fuego | Vanagloria de ceniza | gana pero fuera de banda | sin override; reunir más matchup y validar Recomp |
| Rapid/Agua | Maná elíseo | gana pero fuera de banda | sin override; reunir más matchup y validar Recomp |
| Rapid/Trueno | Supersónico | gana pero fuera de banda | sin override; reunir más matchup y validar Recomp |
| Rapid/Dragon | Arco Hamal | gana pero fuera de banda | sin override; reunir más matchup y validar Recomp |
| Spread/Fuego | Gran arco Kut-Ku | gana pero fuera de banda | sin override; reunir más matchup y validar Recomp |
| Spread/Agua | Arco guerra pinzador | gana pero fuera de banda | sin override; reunir más matchup y validar Recomp |
| Pierce/Fuego | Llama rubí Saule | gana pero fuera de banda | sin override; reunir más matchup y validar Recomp |
| Pierce/Agua | Drothdymion | gana pero fuera de banda | sin override; reunir más matchup y validar Recomp |
| Pierce/Trueno | Arko Du amarillo | gana pero fuera de banda | sin override; reunir más matchup y validar Recomp |
| Rapid/Agua | Anomalía absoluta | gana pero fuera de banda | sin override; reunir más matchup y validar Recomp |
| Spread/Dragon | Inocencia | gana pero fuera de banda | sin override; reunir más matchup y validar Recomp |
| Pierce/Trueno | Arco rayo zar bestia | gana pero fuera de banda | sin override; reunir más matchup y validar Recomp |
| Spread/Fuego | Hecate Claroluna | pierde en al menos un escenario | sin override; reunir más matchup y validar Recomp |
| Spread/Agua | Elizabeth atenta | gana pero fuera de banda | sin override; reunir más matchup y validar Recomp |
| Spread/Hielo | Destrucción de Ukanlos | pierde en al menos un escenario | sin override; reunir más matchup y validar Recomp |
| Spread/Dragon | Arco dragón del caos | gana pero fuera de banda | sin override; reunir más matchup y validar Recomp |
| Rapid/Trueno | Arco Zilvolt | gana pero fuera de banda | sin override; reunir más matchup y validar Recomp |
| Pierce/Fuego | Arco vals ígneo | gana pero fuera de banda | sin override; reunir más matchup y validar Recomp |
| Pierce/Hielo | Arquero Glacial | gana pero fuera de banda | sin override; reunir más matchup y validar Recomp |
| Pierce/Trueno | Rayo retumbante | gana pero fuera de banda | sin override; reunir más matchup y validar Recomp |

Ninguna fila de `EXCEPCIONES_CANDIDATAS_I05.csv` modifica `modelConfig`. No se emiten valores Raw, elemento, motion values ni recubrimientos por arma porque una sola pareja no equivalente no justifica una excepción causal.

## 7. Lectura de progresión

Las curvas de cada rama proceden de los 735 niveles canónicos reconstruidos. La columna de curva muestra el primer y último nivel de la rama, no una fecha de desbloqueo ni una receta verificada. El jugador recibe una recompensa de estadísticas dentro de la rama, pero la ventaja competitiva frente a Raw solo puede afirmarse en los matchup favorables evaluados y con las limitaciones anteriores.

## 8. Conclusión

La especialización por etapa × familia mejora el baseline, pero no demuestra todavía la filosofía completa en todas las etapas, familias y perfiles. Las derrotas y excesos individuales siguen visibles; no se ocultan tras una media global. No se aprueba implementación hasta validar mecánicas y builds en Recomp.
