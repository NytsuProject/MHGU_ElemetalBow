# Continuidad de ejecución — Iteración 05

Fecha de inicio: 2026-11-28.  
Estado: evaluación computacional, documentación y validación independiente completadas; validación en MHGU Recomp pendiente. Ningún balance está aprobado para implementación.

## Base recuperada

- Repositorio: `C:\Users\Mariana\Documents\SIMULADORELEMENTAL\MHGU_ElemetalBow`.
- Rama de trabajo: `iteration-05-stage-family`.
- Commit base: `a3fd5de2379a8b66eae410353c81943d56b8fab2` (`iteration-04-recuperacion`).
- `main` permanece en `c4fa55214b2f7c55a4f60871c3302f85be5f0f06`.
- El PR #6 sigue sin fusionar y Iteración 04 no se modifica.

## Entradas verificadas

| Entrada | SHA-256 |
|---|---|
| `DB/mhgu_elemental_bow.sqlite` | `533fc6dc97007f9a66f8099108c9c23630fedd979269b46fe4f5ffdfa6afd868` |
| `DB/mhgu_armaduras_joyas.sqlite` | `522384fe5beeb3ee0142c3d691981373141935d9bf20a63a0122c2e7d6265dac` |
| I04 `RESULTADOS_PAQUETES_EFG.csv` | `9a31ed7e5e7285a269c921300be3b427dbc60039a633c205d6b990f06e352239` |
| I04 `ABLACIONES_I04.csv` | `755bbf5ba598981a8669aa6ca205528f0cc9d48e0c353135ace29f368a19df38` |
| I04 `BUSQUEDA_PARAMETROS_I04.csv` | `78f5a94ea4998c6da8949000fdf7fce25e96fbe5e94864243c1be677b23ed94c` |
| I04 `PARAMETROS_PAQUETES_EFG.json` | `250ba92d2ffec5d5812a25143f8e9ba625eb7806a0a7e55d8596f83115a4b362` |
| I04 `MANIFIESTO_DIAGNOSTICO_I04.json` | `fb97de74a67d241c44f9a38e950010c381348d5e0003105faff86eaab74e2c83` |

La base de arcos del repositorio no se sustituye por la base de auditoría. No se copiarán bases de datos al repositorio.

## Lectura obligatoria completada

Se leyeron los ocho informes de Iteración 04: recomendación, diagnóstico, familia, elemento, progresión, interacciones, validación pendiente y continuidad. También se verificaron los hashes de los cinco artefactos principales antes de reutilizarlos. No se reejecutará E/F/G si conservan integridad.

## Fases

1. **Recuperación y rama:** completada.
2. **Auditoría de fuentes, progresión y exposición de monstruos:** completada.
3. **Reconstrucción de ramas y matriz de 60 celdas:** completada.
4. **Extensión y pruebas del modelo v5:** completada.
5. **Calibración etapa × familia:** completada como experimento no aprobado.
6. **Evaluación de ramas y sensibilidades:** completada.
7. **Validación independiente:** validación computacional completada; Recomp pendiente.
8. **Documentación y recomendación final:** completada.

## Resultado I05

- Checkpoint final: `checkpoints/evaluation_stage_family_v7`.
- 11 hashes de entrada y 8 hashes de salida verificados.
- 22 pruebas automatizadas superadas.
- 29 parejas de progresión; todas `not_equivalent`.
- Matriz: 60 celdas, 29 con progresión aproximada, 26 sin arco elemental y 5 sin Raw.
- Calibración: 5 celdas experimentales, 4 parciales, 1 fallida y 2 no disponibles; al reevaluar todas las filas favorables, 4 de las 10 disponibles cumplen aceptación.
- Resultados principales: 128 filas, 29 ramas, 20 excepciones candidatas y 927 sensibilidades.
- Ramas: 9 dentro de banda, 18 fuera y 2 con pérdidas favorables.
- Perfiles: 13/15 ganan todas sus filas favorables evaluadas; Spread/Fuego y Spread/Hielo conservan pérdidas.
- Validación: 6/6 victorias, pero solo contra el monstruo 67, históricamente expuesto.
- No existe un holdout favorable genuinamente inédito.
- Recomendación: **no implementar todavía**.

## Entregables completados

1. `DIAGNOSTICO_Y_DATOS.md`
2. `CURVAS_PROGRESION_ARCOS.csv`
3. `RECETAS_Y_DESBLOQUEOS.csv`
4. `MATRIZ_60_PERFILES.csv`
5. `MODELO_V5.md`
6. `PARAMETROS_ETAPA_FAMILIA.json`
7. `RESULTADOS_ITERACION_05.csv`
8. `ANALISIS_POR_RAMA.md`
9. `ANALISIS_SENSIBILIDAD_V5.md`
10. `VALIDACION_INDEPENDIENTE.md`
11. `PROTOCOLO_RECOMP.md`
12. `RECOMENDACION_FINAL.md`
13. `CONTINUIDAD_EJECUCION.md`

## Checkpoints preservados

- `checkpoints/fuente_kiranico_ashen/`
- `checkpoints/reconstruction_v1/`
- `checkpoints/reconstruction_v2/`
- `checkpoints/calibration_stage_family_v1/`
- `checkpoints/calibration_stage_family_v2/`
- `checkpoints/evaluation_stage_family_v1/`
- `checkpoints/evaluation_stage_family_v2_failed_raw_scope/`
- `checkpoints/evaluation_stage_family_v3/`
- `checkpoints/evaluation_stage_family_v4/`
- `checkpoints/evaluation_stage_family_v5/`
- `checkpoints/evaluation_stage_family_v6/`
- `checkpoints/evaluation_stage_family_v7/`

No se borró el intento con alcance Raw demasiado amplio. Los CSV numéricos v3, v4, v5, v6 y v7 son idénticos; los cambios finales son de trazabilidad, caché, cobertura de hashes y documentación. El checkpoint v7 es el final publicado; v5 y v6 quedan preservados como referencias anteriores.

## Trabajo pendiente

1. Ejecutar `PROTOCOLO_RECOMP.md` sin modificar el juego.
2. Verificar fabricabilidad, recetas y desbloqueos para la versión y región concretas.
3. Construir builds Raw/elemental equivalentes; las 29 parejas actuales no lo son.
4. Ampliar matchups favorables y neutrales por etapa y familia.
5. Predeclarar un holdout favorable no expuesto antes de recalibrar.
6. Recalibrar y reauditar solo después de esos requisitos.

## Restricciones activas

- No modificar `main` ni Iteraciones 02–04.
- No fusionar el PR #6.
- No hacer commit, push, merge ni crear otro PR sin autorización.
- No implementar el mod definitivo ni modificar MHGU Recomp.
- No inventar recetas, desbloqueos, curvas, hitzones, motion values ni mecánicas.
- Conservar checkpoints y resultados anteriores.
- No publicar bases de datos locales.
