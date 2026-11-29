# Recomendación final — Iteración 05

Fecha: 2026-11-28.  
Estado: evaluación computacional y documentación completadas; validación en MHGU Recomp pendiente. Ningún parámetro, rama o excepción está aprobado para implementación.

## 1. Decisión

**No implementar todavía el balance I05.** La especialización por etapa × familia mejora el baseline en las filas modeladas, pero no demuestra todavía la filosofía completa en todas las etapas, familias y perfiles.

Las razones bloqueantes son:

- Las 29 parejas de progresión no son equivalentes en habilidades; ninguna permite aislar causalmente el arco.
- No existe una receta MHGU generalmente verificada ni un desbloqueo temporal confirmado.
- Las etapas son proxies de rareza, no líneas temporales reales.
- La validación favorable usa únicamente el monstruo 67, históricamente expuesto; no es un holdout inédito.
- Hay dos ramas con pérdidas favorables y una celda etapa × familia que falla aceptación.
- Los motion values, recubrimientos y demás mecánicas siguen sin validación en Recomp.
- Las 20 excepciones son candidatos de investigación, no overrides aprobados.

No se repitió la búsqueda E/F/G, no se aprobó ninguno de esos paquetes y no se aplicó otro multiplicador global.

## 2. Respuestas a las 16 preguntas finales

### 1. ¿Cuáles son las curvas reales de progreso de las ramas elementales?

No puede afirmarse que exista una curva temporal real de desbloqueo verificada. Lo disponible es una reconstrucción local de estadísticas por nivel:

- 107 ramas.
- 735 niveles con identidad estable.
- 172 niveles con referencias Hyper en Kiranico que requieren comprobación de versión y región.
- Raw, elemento, afinidad, defensa, ranuras y cargas por nivel en `CURVAS_PROGRESION_ARCOS.csv`.

La curva de una rama muestra la progresión de estadísticas dentro del catálogo canónico. No prueba cuándo se fabrica cada arma ni su disponibilidad real en una etapa de la partida.

### 2. ¿Qué arcos elementales son fabricables realmente en cada etapa?

La fabricabilidad real permanece **desconocida**. La matriz solo acredita existencia canónica dentro de una ventana de rareza:

| Estado en el proxy | Celdas |
|---|---:|
| Disponible con progresión aproximada | 29 |
| Sin arco elemental en el proxy | 26 |
| Sin referencia Raw en el proxy | 5 |
| Comparación equivalente validada | 0 |

`RECETAS_Y_DESBLOQUEOS.csv` conserva 7.286 filas con estado de evidencia, pero **0 recetas MHGU verificadas**. Los desbloqueos generales siguen en `unknown_no_general_MHGU_unlock_table`. Por tanto, no se puede presentar la matriz como una lista de armas fabricables en cada etapa real.

### 3. ¿Qué ramas tienen déficit físico y exceso elemental?

Las **29 ramas evaluadas** presentan déficit físico medio frente a su referencia Raw. Seis presentan además exceso elemental en al menos una fila favorable:

| Perfil | Rama | Arma | Físico pp | Elemento pp |
|---|---:|---|---:|---:|
| Rapid/Agua | 44 | Maná elíseo | -49,14 | 84,82 |
| Rapid/Dragon | 50 | Arco Hamal | -25,25 | 57,81 |
| Pierce/Agua | 36 | Drothdymion | -43,73 | 84,87 |
| Rapid/Agua | 8 | Anomalía absoluta | -31,56 | 53,80 |
| Spread/Agua | 104 | Elizabeth atenta | -50,80 | 78,03 |
| Pierce/Hielo | 86 | Arquero Glacial | -45,87 | 65,70 |

`Déficit físico` significa que la contribución física media es negativa; `exceso elemental` significa que alguna fila favorable supera el techo de su banda. Una rama puede tener déficit físico y aun así estar dentro de banda. No son errores de redondeo ni cambios aprobados.

### 4. ¿Qué cambios individuales por arma se proponen?

**Ningún valor individual se propone para implementación.** Hay 20 candidatos de investigación. Todos conservan `no_weapon_override_approved` y no modifican `modelConfig`.

| Etapa/perfil | Arma | Fijo % | Ruta % | Dirección de investigación |
|---|---|---:|---:|---|
| Bajo/Rapid/Fuego | Vanagloria de ceniza | 5,7592 | 7,0213 | Raw y elemento específicos |
| Bajo/Rapid/Agua | Maná elíseo | 39,1184 | 32,3420 | Reducir elemento o recubrimientos |
| Bajo/Rapid/Trueno | Supersónico | 8,9005 | 5,7929 | Raw y elemento específicos |
| Bajo/Rapid/Dragon | Arco Hamal | 34,1344 | 32,6322 | Reducir elemento o recubrimientos |
| Bajo/Spread/Fuego | Gran arco Kut-Ku | 12,3446 | 18,0000 | Raw y elemento específicos |
| Bajo/Spread/Agua | Arco guerra pinzador | 15,5235 | 7,0376 | Raw y elemento específicos |
| Bajo/Pierce/Fuego | Llama rubí Saule | 1,2531 | 34,0580 (ruta no favorable) | Raw y elemento específicos |
| Bajo/Pierce/Agua | Drothdymion | 42,6426 | 62,6646 (ruta no favorable) | Reducir elemento o recubrimientos |
| Bajo/Pierce/Trueno | Arko Du amarillo | 15,9900 | 13,9619 | Raw y elemento específicos |
| Alto/Rapid/Agua | Anomalía absoluta | 24,5611 | 20,2772 | Reducir elemento o recubrimientos |
| Alto/Spread/Dragon | Inocencia | 8,0193 | 9,1408 | Raw y elemento específicos |
| Alto/Pierce/Trueno | Arco rayo zar bestia | 15,9494 | 14,4566 | Raw y elemento específicos |
| G/Spread/Fuego | Hecate Claroluna | -0,0341 | 5,4531 | Raw y elemento específicos |
| G/Spread/Agua | Elizabeth atenta | 32,6332 | 21,6337 | Reducir elemento o recubrimientos |
| G/Spread/Hielo | Destrucción de Ukanlos | -4,1553 | -4,1553 | Raw y elemento específicos |
| G/Spread/Dragon | Arco dragón del caos | 2,4561 | 6,3516 | Raw y elemento específicos |
| Desviante/Rapid/Trueno | Arco Zilvolt | 11,1925 | 8,1732 | Raw y elemento específicos |
| Desviante/Pierce/Fuego | Arco vals ígneo | 2,8693 | 44,6589 (ruta no favorable) | Raw y elemento específicos |
| Desviante/Pierce/Hielo | Arquero Glacial | 18,8234 | 20,4040 | Reducir elemento o recubrimientos |
| Desviante/Pierce/Trueno | Rayo retumbante | 9,6706 | 8,3206 | Raw y elemento específicos |

Las tres rutas marcadas como `ruta_no_favorable` conservan su valor solo como diagnóstico; no entran en el cálculo de aceptación ni en los conteos favorables.

Una sola pareja no equivalente no justifica un override causal por arma. Estas direcciones solo autorizan a reunir más matchups y validar Recomp.

### 5. ¿Cuáles son los valores Raw por familia y etapa?

No existe un valor Raw absoluto por celda: depende del nivel de cada arma. La calibración selecciona un `rawFactor` que se aplica al Raw del arco elemental; la referencia Raw permanece protegida.

La configuración global experimental parte de `rawFactor = 0.7`, pero cada celda disponible la sustituye por 1,0 o 1,1. Los valores completos se muestran junto a los offsets elementales en la pregunta 6.

### 6. ¿Qué ajustes elementales por familia y etapa se seleccionaron?

| Etapa | Familia | rawFactor | elementOffset | Estado de calibración |
|---|---|---:|---:|---|
| Bajo_rango_proxy | Rapid | 1,1 | +0,1 | Parcial, no aprobado |
| Bajo_rango_proxy | Spread | 1,1 | +0,3 | Calibrado experimental, no aprobado |
| Bajo_rango_proxy | Pierce | 1,1 | -0,3 | Calibrado experimental, no aprobado |
| Alto_rango_proxy | Rapid | 1,0 | +0,2 | Parcial, no aprobado |
| Alto_rango_proxy | Spread | 1,0 | 0,0 | Calibrado experimental, no aprobado |
| Alto_rango_proxy | Pierce | 1,0 | 0,0 | Calibrado experimental, no aprobado |
| G_regular_proxy | Rapid | 1,1 | +0,2 | Calibrado experimental, no aprobado |
| G_regular_proxy | Spread | 1,1 | +0,3 | Falla aceptación |
| G_regular_proxy | Pierce | — | — | Sin arco elemental en el proxy |
| Desviante_rareza_11 | Rapid | 1,1 | +0,3 | Parcial, no aprobado |
| Desviante_rareza_11 | Spread | — | — | Sin arco elemental en el proxy |
| Desviante_rareza_11 | Pierce | 1,0 | +0,3 | Parcial, no aprobado |

Conteo: 5 celdas calibradas experimentalmente, 4 parciales, 1 fallida y 2 no disponibles. Varias selecciones están en la frontera de la rejilla; esa frontera no se amplió en esta ejecución.

### 7. ¿Qué perfiles necesitan excepciones?

Doce perfiles tienen al menos un candidato de excepción:

| Perfil | Candidatos |
|---|---:|
| Pierce/Agua | 1 |
| Pierce/Fuego | 2 |
| Pierce/Hielo | 1 |
| Pierce/Trueno | 3 |
| Rapid/Agua | 2 |
| Rapid/Dragon | 1 |
| Rapid/Fuego | 1 |
| Rapid/Trueno | 2 |
| Spread/Agua | 2 |
| Spread/Dragon | 2 |
| Spread/Fuego | 2 |
| Spread/Hielo | 1 |

Ninguno tiene una excepción aprobada. Los otros tres perfiles —Pierce/Dragon, Rapid/Hielo y Spread/Trueno— no generan candidatos en las filas evaluadas.

### 8. ¿Qué niveles de disparo y motion values deben modificarse?

**Ninguno.** Los niveles y motion values estáticos son supuestos del modelo, no datos verificados de Recomp.

Las sensibilidades solo muestran que el resultado es sensible a esas variables:

- C3 un nivel menos: media 4,4842%, Δ -10,7663 pp, 34 victorias y 21 derrotas.
- C3 un nivel más: media 16,5442%, Δ +2,1719 pp, 47 victorias y 2 derrotas.
- Motion values C3 -10%: Δ -5,0539 pp.
- Motion values C3 +10%: Δ +4,2235 pp.
- C4 sin retipar: Δ -1,6657 pp, pero con mínimos de -21,9826% y máximos de 54,4369%.
- C4 directo solo dispone de 5 filas favorables; no permite una conclusión general.
- C1 directo, solo objetivo fijo: 28 victorias y 1 derrota, media 55,9220%, Δ +40,1611 pp, mínimo -13,6487% y máximo 187,3911%.
- C2 directo, solo objetivo fijo: 27 victorias y 2 derrotas, media 22,6774%, Δ +6,9166 pp, mínimo -6,1125% y máximo 53,9087%.

No se cambian niveles o motion values sin evidencia anatómica y de Recomp.

### 9. ¿Qué recubrimientos deben modificarse?

**Ninguno.** Los valores actuales son hipótesis del modelo:

- Capacidad 10: Δ -4,1838 pp.
- Capacidad 30: Δ +4,1838 pp.
- Multiplicadores elementales 1,00 o ausencia de recubrimiento: Δ -8,3675 pp.
- Power Shot elemental sin bonus: Δ -2,8212 pp.
- Shot Up elemental sin bonus: Δ -0,4105 pp.

`coatingStrength_1.00` y `noElementCoatings` producen el mismo daño modelado porque un multiplicador 1,00 neutraliza el recubrimiento. No se convierten estas sensibilidades en recetas de cambio.

### 10. ¿Cómo se mantiene la ventaja elemental durante toda la partida?

La evidencia actual **no permite garantizarlo**. Solo hay diez celdas etapa × familia con datos; dos no tienen arco elemental en el proxy. Además, G/Spread conserva 5 victorias y 3 pérdidas favorables, media +7,5229%, p10 -4,1553%.

La ruta para poder mantener la ventaja sería:

1. Verificar progresión, fabricabilidad y desbloqueos por versión.
2. Construir parejas Raw/elemental realmente equivalentes.
3. Validar fórmula, cargas, motion values y recubrimientos en Recomp.
4. Ampliar matchups favorables y neutrales por etapa.
5. Recalibrar solo después de sellar un holdout favorable no expuesto.
6. Introducir excepciones por arma únicamente con evidencia repetida y causal.

Hasta completar esos pasos, la ventaja elemental solo está demostrada como estimación condicional en los enfrentamientos evaluados.

### 11. ¿Qué perfiles ganan todos sus enfrentamientos favorables evaluados?

Trece de quince perfiles no tienen pérdidas favorables en las filas evaluadas:

| Perfil | Victorias | Derrotas | Media % | Mín % | Máx % |
|---|---:|---:|---:|---:|---:|
| Pierce/Agua | 1 | 0 | 42,6426 | 42,6426 | 42,6426 |
| Pierce/Dragon | 2 | 0 | 19,8122 | 17,1014 | 22,5231 |
| Pierce/Fuego | 2 | 0 | 2,0612 | 1,2531 | 2,8693 |
| Pierce/Hielo | 4 | 0 | 19,3001 | 18,1150 | 20,4040 |
| Pierce/Trueno | 6 | 0 | 13,0582 | 8,3206 | 15,9900 |
| Rapid/Agua | 4 | 0 | 29,0747 | 20,2772 | 39,1184 |
| Rapid/Dragon | 4 | 0 | 27,5972 | 20,3565 | 34,1344 |
| Rapid/Fuego | 2 | 0 | 6,3902 | 5,7592 | 7,0213 |
| Rapid/Hielo | 4 | 0 | 16,8732 | 15,7927 | 17,9536 |
| Rapid/Trueno | 6 | 0 | 10,4978 | 5,7929 | 15,5914 |
| Spread/Agua | 4 | 0 | 19,2070 | 7,0376 | 32,6332 |
| Spread/Dragon | 6 | 0 | 9,7118 | 2,4561 | 16,4297 |
| Spread/Trueno | 2 | 0 | 15,2111 | 12,2163 | 18,2060 |

Ganar todas las filas no equivale a estar dentro de banda ni a tener evidencia suficiente para implementar.

### 12. ¿Qué perfiles todavía pierden?

Dos perfiles conservan pérdidas favorables:

| Perfil | Victorias | Derrotas | Media % | p10 % | Mín % |
|---|---:|---:|---:|---:|---:|
| Spread/Fuego | 3 | 1 | 8,9409 | 1,6121 | -0,0341 |
| Spread/Hielo | 2 | 2 | 6,4008 | -4,1553 | -4,1553 |

Las derrotas se concentran en:

- Hecate Claroluna, Spread/Fuego: -0,0341% en objetivo fijo; +5,4531% en ruta.
- Destrucción de Ukanlos, Spread/Hielo: -4,1553% en ambos escenarios.

La celda G/Spread tiene 5 victorias y 3 pérdidas. Su media positiva no elimina las pérdidas.

### 13. ¿Qué configuraciones exceden las bandas deseadas?

Hay 3 filas de calibración por encima de banda en objetivo fijo, 4 en ruta y 1 fila de validación en cada escenario:

| Split | Escenario | Perfil | Arco | Banda | Resultado | Techo |
|---|---|---|---|---|---:|---:|
| Calibración | Fijo | Rapid/Agua | Maná elíseo | Muy alta | 39,1184% | 25% |
| Calibración | Fijo | Pierce/Agua | Drothdymion | Muy alta | 42,6426% | 25% |
| Calibración | Fijo | Spread/Agua | Elizabeth atenta | Muy alta | 32,6332% | 25% |
| Calibración | Ruta | Rapid/Agua | Maná elíseo | Clara | 32,3420% | 20% |
| Calibración | Ruta | Rapid/Agua | Anomalía absoluta | Clara | 20,2772% | 20% |
| Calibración | Ruta | Spread/Agua | Elizabeth atenta | Clara | 21,6337% | 20% |
| Calibración | Ruta | Pierce/Hielo | Arquero Glacial | Clara | 20,4040% | 20% |
| Validación | Fijo | Rapid/Dragon | Arco Hamal | Muy alta | 34,1344% | 25% |
| Validación | Ruta | Rapid/Dragon | Arco Hamal | Muy alta | 32,6322% | 25% |

Las 7 filas de exceso de calibración pertenecen a 5 de las 18 ramas que ganan pero quedan fuera de banda. Incluyendo Arco Hamal, hay 9 filas sobre el techo en 6 ramas distintas; no son 18 excesos adicionales. Hay además ramas fuera de banda por déficit. No se corrigen con un promedio global.

### 14. ¿Qué comparaciones son reales y cuáles son aproximaciones?

No hay comparaciones de daño medidas en Recomp. Todas las cifras de I05 son estimaciones del modelo local.

| Componente | Estado |
|---|---|
| Estadísticas canónicas de arcos | Datos locales reconstruidos |
| Rareza y etapa | Proxy, no desbloqueo real |
| Recetas y materiales | Candidatos; 0 recetas MHGU verificadas |
| Builds | 29/29 no equivalentes |
| Motion values | Tabla estática del modelo |
| Rutas anatómicas | Exposición configurable |
| Recubrimientos y consumo | Supuestos del modelo |
| Hitzones | Datos canónicos locales |
| Daño por 60 liberaciones | Cálculo del modelo, no DPS observado |
| Validación | Monstruo 67, históricamente expuesto |

Las 6/6 victorias de validación no sustituyen una medición real ni una validación inédita.

### 15. ¿Qué pruebas faltan en Recomp?

Faltan todas las pruebas mecánicas y de progresión del protocolo:

- Raw mostrado, Raw verdadero, distancia y redondeo.
- Afinidad, Critical Boost y Critical Element.
- Bandas elementales y truncamiento.
- Tipos y niveles C1–C4.
- Retipificación de C4.
- Motion values e impactos por familia.
- Power Shot y Shot Up.
- Element Coating 1/2, Power Coating 1/2, capacidad, consumo y agotamiento.
- Habilidades físicas y elementales.
- Hitzones, rutas, rebotes y proporción de impactos favorables.
- Fabricabilidad, mejora y desbloqueos por versión.
- Comparación Raw/elemental con builds equivalentes, 60 liberaciones y repeticiones independientes.

El procedimiento completo, las reglas de invalidación y los criterios de aprobación están en `PROTOCOLO_RECOMP.md`. Ninguna prueba se ha ejecutado.

### 16. ¿Alguna propuesta merece implementación o sigue requiriendo validación?

**Ninguna merece implementación todavía.** La calibración marcó cinco celdas como experimentales, pero al reevaluar todas las filas favorables disponibles solo cuatro cumplen el núcleo de aceptación: Bajo/Spread, Bajo/Pierce, Alto/Pierce y G/Rapid. Solo Alto/Pierce usa exclusivamente calibración; las otras tres incluyen validación. Todas siguen dependiendo de builds no equivalentes. Una celda de calibración falla aceptación, cuatro son parciales y dos no tienen cobertura.

La única decisión aprobable ahora es continuar con validación: verificar progresión, medir mecánicas en Recomp, construir builds equivalentes y preparar un holdout favorable genuinamente no expuesto. Las 20 excepciones permanecen como investigación, no como cambios.

## 3. Resultados de referencia

| Split | Escenario | n favorable | Victorias | Derrotas | Media % | Mediana % | p10 % | Mín % | Máx % |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Calibración | Objetivo fijo | 23 | 21 | 2 | 15,4634 | 15,7927 | 1,5763 | -4,1553 | 42,6426 |
| Calibración | Ruta | 20 | 19 | 1 | 13,7416 | 14,2093 | 5,7589 | -4,1553 | 32,3420 |
| Validación | Objetivo fijo | 6 | 6 | 0 | 16,9011 | 16,7656 | 5,2377 | 2,4561 | 34,1344 |
| Validación | Ruta | 6 | 6 | 0 | 17,8130 | 18,1150 | 7,7462 | 6,3516 | 32,6322 |
| Neutral suplementario | Objetivo fijo | 6 | 1 | 5 | -14,2973 | -13,9853 | -23,4258 | -29,4982 | 1,4139 |

La fila neutral es una pantalla suplementaria, no una banda objetivo de debilidad. La ventaja Raw en neutral/resistente es compatible con la filosofía planteada, pero no valida por sí sola el balance elemental.

## 4. Estado de verificación

- Checkpoint final: `checkpoints/evaluation_stage_family_v7`.
- 11 hashes de entrada y 8 hashes de salida verificados.
- 22 pruebas automatizadas superadas.
- Cinco hallazgos iniciales y tres adicionales de la reauditoría final corregidos.
- CSV numéricos v3, v4, v5, v6 y v7 idénticos; cambian solo metadatos de trazabilidad y documentación.
- Checkpoints v5 y v6 preservados; v7 es el checkpoint final publicado.
- Checkpoints anteriores preservados, incluido el intento con alcance Raw demasiado amplio.

La reproducibilidad computacional está demostrada; la validez mecánica y causal del balance sigue pendiente.

## 5. Entregables

| Entregable | Estado |
|---|---|
| `DIAGNOSTICO_Y_DATOS.md` | Completo |
| `CURVAS_PROGRESION_ARCOS.csv` | Completo, 735 niveles |
| `RECETAS_Y_DESBLOQUEOS.csv` | Completo, 7.286 filas con evidencia |
| `MATRIZ_60_PERFILES.csv` | Completo, 60 celdas |
| `MODELO_V5.md` | Completo |
| `PARAMETROS_ETAPA_FAMILIA.json` | Completo, experimental no aprobado |
| `RESULTADOS_ITERACION_05.csv` | Completo, 128 filas principales |
| `ANALISIS_POR_RAMA.md` | Completo, 29 ramas |
| `ANALISIS_SENSIBILIDAD_V5.md` | Completo |
| `VALIDACION_INDEPENDIENTE.md` | Validación computacional completada |
| `PROTOCOLO_RECOMP.md` | Preparado, ejecución pendiente |
| `RECOMENDACION_FINAL.md` | Este documento |
| `CONTINUIDAD_EJECUCION.md` | Estado actualizado |

## 6. Próximos pasos

1. Ejecutar el protocolo Recomp sin modificar el juego y registrar resultados individuales.
2. Verificar recetas, desbloqueos y etapa real de progresión para la versión concreta.
3. Reconstruir builds Raw/elemental equivalentes; no aceptar igualdad de ranuras como sustituto.
4. Añadir matchups favorables y neutrales suficientes por etapa y familia.
5. Predeclarar un nuevo holdout favorable no expuesto antes de cualquier recalibración.
6. Recalibrar y reauditar; solo entonces considerar una propuesta de implementación.

No se autoriza commit, push, merge, creación de PR, implementación del mod ni modificación de MHGU Recomp desde este trabajo.
