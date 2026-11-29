# Continuidad de ejecución — Iteración 04

Fecha de recuperación y cierre: 2026-11-28.

## Estado inicial encontrado

- Proyecto de ejecución anterior: `C:\Users\Mariana\Documents\SIMULADORELEMENTAL`.
- Repositorio Git recuperado: `C:\Users\Mariana\Documents\SIMULADORELEMENTAL\MHGU_ElemetalBow`.
- Estado inicial del repositorio clonado: rama `main`, commit `c4fa55214b2f7c55a4f60871c3302f85be5f0f06`, árbol limpio y sincronizado con `origin/main`.
- Referencia de auditoría verificada: `origin/review/v03-audit-fixes`, commit `505269cd858e0c7aeaca024724ba03df4ad31bd5`.
- No existía rama local de Iteración 04. Se creó `iteration-04-recuperacion` sobre la referencia de auditoría, sin modificar `main`.
- La carpeta original del simulador no contiene `.git`; los archivos de Iteración 03/04 recuperados estaban allí, fuera del repositorio clonado.
- No se detectaron procesos Python activos relacionados con la simulación.

## Trabajo recuperado

### Iteración 03

Presente y aparentemente completa en `analysis/v03-audit/iteration-03/`:

- Scripts de modelo, evaluación de paquetes y progresión.
- Documento de decisión y README.
- `results/comparaciones_paquetes_v3.csv` con 8.610 filas según la documentación.
- `results/resumen_paquetes_v3.json`.
- `results/builds_progresion_v3.json`.
- `results/comparacion_builds_progresion_v3.csv`.
- `results/progresion_armas_sin_habilidades_v3.csv`.
- `results/auditoria_rareza_armas_elegidas_v3.csv`.
- `results/equal_slot_builds_v2.json`, copia de entrada de Iteración 02.
- `results/input_manifest_v3.json`.

Hashes verificados de las entradas principales:

- `DB/mhgu_elemental_bow.sqlite`: `533fc6dc97007f9a66f8099108c9c23630fedd979269b46fe4f5ffdfa6afd868`.
- `DB/mhgu_armaduras_joyas.sqlite`: `522384fe5beeb3ee0142c3d691981373141935d9bf20a63a0122c2e7d6265dac`.
- `comparaciones_paquetes_v3.csv`: `5b18698800174798798813abb0534396cf47485b4b7db74007162b236d82a2d2`.
- `equal_slot_builds_v2.json`: `acb7b15b4ada578d1f8b630954d08145e89b352cd7f0a17b0a4935d34e53a127`.
- `builds_progresion_v3.json`: `6774b23ff70b179e08cd35be61223004988f950d5d0abf5fd985b31b3a1fb756`.

La base de arcos incluida en el repositorio (`MHGU_ElemetalBow/data/mhgu_elemental_bow.sqlite`, hash `d88ae05466e0b8f1af391e5453a915505c6910b5b31df037494cd65d7f59df5a`) es distinta de la usada por Iteración 03. No se usará para continuar los cálculos.

### Iteración 04

Directorio presente con `docs/` y `results/` vacíos. Scripts recuperados:

- `scripts/damage_model_v4.py`: modelo con overrides por familia, etapa, elemento, perfil y arma.
- `scripts/simulation_helpers_v4.py`: construcción de requests, rutas anatómicas y escenarios A/B/C.
- `scripts/run_iteration_04.py`: búsqueda de E/F/G, barrido de 762 zonas favorables y 900 neutrales, rutas objetivo, progresión, ablaciones y sensibilidades de nivel de disparo.

En el momento de la recuperación no se encontraron resultados, checkpoints, logs ni informes de Iteración 04. La existencia de los scripts no demostraba que se hubieran ejecutado. Posteriormente, esta continuación generó el diagnóstico y sus ablaciones antes de lanzar E/F/G.

## Última etapa completada por la ejecución anterior

La última evidencia sólida es Iteración 03 completada. Iteración 04 llegó a la escritura de sus tres scripts, pero no dejó salidas generadas. El punto exacto de interrupción está después de la implementación del runner y antes de una ejecución verificada.

## Estado de los trabajos al cierre

1. **Completados y documentados:** Iteración 03 y sus resultados de referencia.
2. **Verificados mediante prueba de humo:** sintaxis de los tres scripts, importación, carga de catálogos, conteos de entrada y una comparación puntual del paquete integral contra el CSV de Iteración 03.
3. **Completado y verificado:** diagnóstico cuantitativo de Iteración 04. Se generaron 6.858 filas de ablación, 198 filas de resumen y `DIAGNOSTICO_ITERACION_04.md`.
4. **Completadas y verificadas:** búsqueda E/F/G, evaluación A/B/C, progresión, ablaciones y sensibilidades C1–C4/C3±1/C4 sin retipar con checkpoints.
5. **Verificado:** 22 pruebas de Iteración 04 y 15 pruebas de Iteración 02 ejecutadas en esta continuación; todas pasaron.
6. **Completados:** informes de familia, elemento, progresión, interacciones, comparación, recomendación y validación.
7. **Fallidas y corregidas:** la primera ejecución de pruebas falló por una ruta de importación; la primera salida replicó sensibilidades bajo etiquetas incorrectas. Se corrigieron ambas incidencias y se preservaron las salidas anteriores.
8. **Pendientes para una futura iteración:** validación en Recomp, curvas de mejora, recetas y una nueva calibración etapa × familia. No forman parte del cierre de Iteración 04.

### Verificación de humo ejecutada

- Python: 3.13.17.
- Catálogos: 735 niveles de arco, 107 ramas, 3.523 piezas de armadura, 242 joyas y 94 monstruos.
- Entradas: 8.610 filas CSV, 15 perfiles, 762 favorables, 900 neutrales y 29 pares de progresión.
- Caso comparado: Rapid/Fuego contra Gran Maccao, hitzone 1.
- Resultado esperado en Iteración 03: +11,708%; resultado del modelo v4: +11,7079%.
- La diferencia es compatible con el redondeo y no invalida el runner.

### Pruebas ejecutadas en esta continuación

```text
python -m py_compile analysis/v03-audit/iteration-04/scripts/damage_model_v4.py analysis/v03-audit/iteration-04/scripts/run_iteration_04.py analysis/v03-audit/iteration-04/scripts/simulation_helpers_v4.py
python -m unittest discover -s analysis/v03-audit/iteration-04/tests -p "test_*.py" -v
python -m unittest discover -s analysis/v03-audit/iteration-02/tests -p "test_audit_iteration_02.py" -v
```

Resultado observado: compilación correcta, 22/22 pruebas de Iteración 04 y 15/15 pruebas de Iteración 02.

### Correcciones aplicadas durante E/F/G

- Resolución de objetivos desde `build_optimizer.ELEMENTAL_PROFILES`, no desde `targetComparison`.
- Propagación explícita de carga a `make_comparison` y a ambas simulaciones.
- Equivalencia de progresión recalculada con `role_match`; gasto de ranuras normalizado a booleano.
- Escenarios A/B/C completos para las modalidades A/B y progresión fija/ruta.
- Fallback de ruta restringido a una zona visible del monstruo evaluado.
- Sensibilidades C1–C4, C3 ±1 y C4 sin retipar aplicadas a la configuración real de cada paquete; `sensitivityVariant` forma parte de la identidad de cada fila.
- Ablación de recubrimientos elementales sin eliminar los recubrimientos físicos de Raw.
- Resúmenes separados de calibración, validación y catálogo completo.
- Escritura atómica, validación de hashes, rechazo de sobrescritura final y checkpoints por ejecución.

### Auditoría documental final

La auditoría contrastó los informes con los CSV y el JSON finales. Se recalcularon 28/29 victorias y +28,6275% para el total histórico de progresión; 26/29 y +25,0940% corresponden al runner corregido de Iteración 04. También se corrigieron la composición 540 + 162 de las ablaciones no sensibles, las tres rutas `ruta_no_favorable`, el rango Raw de cuatro de los cinco Rapid de Bajo —Hamal Bow tiene Raw 360— y el ámbito de F: `rawFactor` 0,80 en catálogo y 1,00 solo en `byStage` de progresión. La recomendación de Pierce 0,90 se conserva, pero ya no se presenta como valor exclusivo: el grid contiene seis candidatos con 36/36 victorias.

## Ejecuciones y checkpoints

| Checkpoint | Estado | Alcance | Filas principales | Salidas |
|---|---|---:|---:|---|
| `20261128T212235843522Z` | Completada; posteriormente corregida | Primera ejecución completa E/F/G | 10.552 | Preservada; etiquetas iniciales en `superseded_scenario_labels/` |
| `20261128T212657189799Z` | Completada; posteriormente corregida | Corrección de etiquetas/escenarios | 10.552 | Preservada antes de corregir sensibilidades |
| `20261128T213417332948Z` | Completada y auditada | Corrección de sensibilidades | 11.352 | Salidas finales |

Hashes de las ejecuciones preservadas:

- Original: `RESULTADOS_PAQUETES_EFG.csv` `c4990a6f703a5175573df0720bf387d5f291a4abe24f23d586538cf71223c4ab`; `ABLACIONES_I04.csv` `dc6676e1499b23f0b9e4e63a95f0fe65fc54e4b534246417d3e837add523b0d3`.
- Segunda: `RESULTADOS_PAQUETES_EFG.csv` `8566068cc31a372c549d2db0388b510d48ccdae5d994df3caf6e2865f00dd1a6`; `ABLACIONES_I04.csv` `260976440e74bfc106f65e00076e6ed9675214ed9cd321d1cdb807b1e2dddc46`.
- Final: `RESULTADOS_PAQUETES_EFG.csv` `9a31ed7e5e7285a269c921300be3b427dbc60039a633c205d6b990f06e352239`; `ABLACIONES_I04.csv` `755bbf5ba598981a8669aa6ca205528f0cc9d48e0c353135ace29f368a19df38`; `BUSQUEDA_PARAMETROS_I04.csv` `78f5a94ea4998c6da8949000fdf7fce25e96fbe5e94864243c1be677b23ed94c`.

Las salidas previas se conservaron en `checkpoints/20261128T213417332948Z/superseded_shot_sensitivity_labels/`. No se borraron resultados parciales ni se sobrescribieron checkpoints anteriores.

## Incidencias de escenarios y sensibilidades

- Iteración 03 reutilizaba la zona objetivo como fallback de ruta. Iteración 04 usa una zona visible del monstruo evaluado. El objetivo fijo no cambia; las rutas históricas y corregidas se documentan por separado.
- La primera salida de sensibilidades replicaba `I03_INTEGRAL` bajo cinco nombres de paquete. Se corrigió el runner para aplicar cada variante a la configuración real de su paquete.
- Solo se regeneraron las 1.000 filas de sensibilidad y sus resúmenes dependientes. Las 10.352 filas no sensibles del CSV final y las 702 filas no sensibles de ablación son idénticas a las preservadas.
- C4 directo no está disponible para los cinco perfiles Rapid en al menos uno de los dos arcos. Se registraron 25 ausencias —cinco perfiles × cinco paquetes—, no derrotas.
- Los nombres con acentos requirieron `PYTHONIOENCODING=utf-8` en la consola de Windows; no afectó a los datos.

## Artefactos finales verificados

| Artefacto | Filas | SHA-256 |
|---|---:|---|
| `results/RESULTADOS_PAQUETES_EFG.csv` | 11.352 | `9a31ed7e5e7285a269c921300be3b427dbc60039a633c205d6b990f06e352239` |
| `results/ABLACIONES_I04.csv` | 1.702 | `755bbf5ba598981a8669aa6ca205528f0cc9d48e0c353135ace29f368a19df38` |
| `results/BUSQUEDA_PARAMETROS_I04.csv` | 343 | `78f5a94ea4998c6da8949000fdf7fce25e96fbe5e94864243c1be677b23ed94c` |
| `results/PARAMETROS_PAQUETES_EFG.json` | — | `250ba92d2ffec5d5812a25143f8e9ba625eb7806a0a7e55d8596f83115a4b362` |
| `results/ABLACIONES_DIAGNOSTICO_I04.csv` | 6.858 | `72aed399691ebc5e445eadf854b360b3407380b2149915c791e655f951ef38dd` |
| `results/RESUMEN_ABLACIONES_I04.csv` | 198 | `38cd5714921dcbe81756e92bc349738158c9af0a374faf30963aef262fed97e7` |
| `results/MANIFIESTO_DIAGNOSTICO_I04.json` | — | `fb97de74a67d241c44f9a38e950010c381348d5e0003105faff86eaab74e2c83` |

Composición final: 10.352 filas no sensibles, 1.000 filas de sensibilidad —200 por paquete—, 70 grupos paquete → variante → escenario, 25 observaciones de carga no disponibles y 343 filas de búsqueda. No hay identidades duplicadas.

## Documentos completados

Todos los entregables solicitados están escritos en `analysis/v03-audit/iteration-04/`:

- `CONTINUIDAD_EJECUCION.md`.
- `DIAGNOSTICO_ITERACION_04.md`.
- `BALANCE_POR_FAMILIA.md`.
- `BALANCE_POR_ELEMENTO.md`.
- `BALANCE_PROGRESION.md`.
- `RESULTADOS_PAQUETES_EFG.csv` en `results/`.
- `PARAMETROS_PAQUETES_EFG.json` en `results/`.
- `INTERACCIONES_Y_SENSIBILIDAD.md`.
- `COMPARACION_ITERACIONES.md`.
- `RECOMENDACION_FINAL.md`.
- `VALIDACION_PENDIENTE.md`.

## Resultado y decisión de cierre

| Paquete | Victorias favorables | Ventaja media |
|---|---:|---:|
| v0.3 | 339/762 | −2,1450% |
| I03 integral | 573/762 | +33,6592% |
| E — equilibrio por familia | 490/762 | +10,8006% |
| F — equilibrio por progresión | 552/762 | +25,1451% |
| G — integración | 608/762 | +20,4546% |

Raw gana las 900/900 comparaciones neutrales o resistentes con todos los paquetes.

- **Ningún paquete está aprobado para implementar.**
- **G** es el mejor punto de partida global y el único candidato que merece validación limitada en Recomp, pero Rapid aún pierde 128 filas favorables y Spread/Pierce superan las bandas.
- **F** es la mejor referencia de progresión: 25/29 victorias en ruta y +17,1203%.
- **E** es la mejor referencia de contención del exceso, pero deja Rapid en −11,6090%.
- La siguiente iteración debe trabajar por etapa × familia y revisar ramas concretas antes de modificar multiplicadores globales.

## Trabajos que no es necesario repetir

- No regenerar Iteración 03 si sus hashes, estructura y conteos siguen coincidiendo.
- No reconstruir ni copiar bases de datos.
- No rehacer la selección de builds de Iteración 02; reutilizar los pares guardados y conservar sus etiquetas de equivalencia.
- No reejecutar E/F/G salvo que cambie el código, una entrada o un parámetro.
- No volver a usar las salidas de sensibilidades preservadas como si fueran específicas de cada paquete.

## Riesgos y límites que permanecen

- La carpeta original y el repositorio clonado son copias separadas; la publicación se realizó desde el clonado y no alteró la carpeta original.
- La base de arcos del repositorio no es la del manifiesto de Iteración 03.
- Los parámetros E/F/G son candidatos experimentales, no balance aprobado.
- Igualdad de ranuras no equivale a equivalencia de habilidades.
- Las rutas anatómicas son supuestos de exposición, no trayectorias medidas.
- La progresión por rareza es aproximada y no certifica fabricabilidad.
- Power Shot elemental, Shot Up elemental, capacidad y consumo de recubrimientos requieren validación en Recomp.
- El daño por 60 liberaciones no es DPS: no mide cadencia, stamina, fallos, aperturas ni vida del monstruo.

## Estado Git y punto exacto de continuación

- Rama de trabajo y publicación: `iteration-04-recuperacion`.
- Commit base: `505269cd858e0c7aeaca024724ba03df4ad31bd5`.
- Publicación en `origin`: 2026-11-28; commit de contenido `151de15a27ffe1d82f781b1899b53a460c8639f4`.
- `main` no se modificó y permanece en `c4fa55214b2f7c55a4f60871c3302f85be5f0f06`.
- Los análisis de Iteración 03 e Iteración 04 se incluyeron en commits y se empujaron en la rama de trabajo, sin merge ni modificación de `main`: 14 y 244 archivos respectivamente, excluyendo `__pycache__`, con todos los SHA-256 verificados contra la carpeta original.
- No se copiaron bases de datos ni cachés de Python.

La Iteración 04 queda **completa y documentada**. La próxima ejecución no debe rehacer este estudio: debe comenzar por la nueva iteración etapa × familia descrita en `RECOMENDACION_FINAL.md`, incorporar curvas de mejora y recetas verificadas, usar un split nuevo y validar primero las mecánicas en Recomp.

Este informe es una bitácora de recuperación; no sustituye al estudio de balance.
