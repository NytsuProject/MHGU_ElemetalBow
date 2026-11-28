# Validación independiente — Iteración 05

Fecha: 2026-11-28.  
Estado: validación computacional independiente superada; validación de mecánicas en MHGU Recomp pendiente. Ningún cambio está aprobado para implementación.

## 1. Alcance

La auditoría se ejecutó en modo de solo lectura sobre el checkpoint final `checkpoints/evaluation_stage_family_v7`. No reutilizó las afirmaciones de los informes como prueba: recalculó métricas desde los CSV, comprobó hashes, revisó el código y ejecutó pruebas dinámicas de aislamiento. Los checkpoints v5 y v6 permanecen preservados como versiones anteriores.

Artefactos sellados:

- 11 hashes de entrada, incluidas las dos bases locales, progresión I03, split, parámetros, curvas, matriz, calibración y los tres scripts usados.
- 8 hashes de salida, incluido `results/SENSIBILIDAD_NO_DISPONIBLE_I05.csv`.
- 22 pruebas automatizadas, todas superadas.
- Ninguna base SQLite se copia al repositorio.

Hashes de los scripts finales:

| Script | SHA-256 |
|---|---|
| `scripts/damage_model_v5.py` | `1ea1e9d145edb63830e9101d087588b679af278531808a7b788c1f11025b4d66` |
| `scripts/calibrate_stage_family_i05.py` | `37c4f0a39d6094f9360e0f9e93c357caf954daa9497832defc8c52b3c95c631d` |
| `scripts/evaluate_iteration_05.py` | `329d9cae1cef1e9693674177e4b8d58bdaf8dbdd38641340b3ab0469e8b6b517` |

Hashes de las ocho salidas finales, idénticas a las conservadas dentro del checkpoint v7:

| Salida | SHA-256 |
|---|---|
| `RESULTADOS_ITERACION_05.csv` | `1c914fc7fca7db7814698a58475f859feb402785da1c72e93fbc9c8d0096d690` |
| `results/SENSIBILIDAD_I05.csv` | `101094aa9ff83f8838eb39db7c1e7412105a295c2ec9a16c4863a2e075093f0e` |
| `results/SENSIBILIDAD_NO_DISPONIBLE_I05.csv` | `f24cf2cc58eaeaf1fcca9d624a62205e826d094dc0fb0ebd007cbdf0a975da94` |
| `results/ANALISIS_RAMAS_I05.csv` | `a9d1af2b79d999eb14f6344865cc1a0cf0c131bfe7f4d7ec96886fdac3be790b` |
| `results/EXCEPCIONES_CANDIDATAS_I05.csv` | `59af33fd15d3d4be9c22c17607a107eb4b6ac0d9ab353ae909473327d796d087` |
| `results/RESUMEN_EVALUACION_I05.json` | `4bc7d2c07319b3aa2b20be1d7e7c3e747875614457d1fd8e92939aefb03f32f5` |
| `ANALISIS_POR_RAMA.md` | `7b60144bc3281090b9930e0d6a6e1931a03510d1980ac51cb4ffed57831b2c57` |
| `ANALISIS_SENSIBILIDAD_V5.md` | `084745089a7c8a3bf80d19b4f5e34ef72156eaf98ded91ccc38b417221c6f23e` |

## 2. Hallazgos corregidos y reauditados

| Hallazgo | Corrección | Estado |
|---|---|---|
| Los motion values y niveles C3 elementales modificaban también el arco Raw | Los overrides v5 de carga y motion values quedan limitados a la clase elemental; Raw conserva la semántica v4 | Corregido |
| `powerShotRawMultiplier` volvía a alterar Raw protegido en Power Shot | La protección cubre el multiplicador de carga y el de Power Shot; el opt-in explícito sigue funcionando | Corregido |
| El CSV de sensibilidades no disponibles no estaba publicado ni hasheado | Se publica y forma parte de los ocho hashes de salida | Corregido |
| Las cachés podían reutilizar resultados entre builds o configuraciones distintas | Las claves incluyen hash canónico de build y configuración | Corregido |
| El manifiesto final no incluía el script de calibración importado | Se añade su hash actual a `inputHashes` | Corregido |

La reauditoría posterior confirmó 8/8 hashes de salida, 22/22 pruebas y ausencia de hallazgos altos o medios de trazabilidad de código abiertos. Los CSV numéricos v3, v4, v5, v6 y v7 son byte a byte idénticos; solo cambian metadatos de trazabilidad. La evaluación v1 y el checkpoint con alcance Raw demasiado amplio se conservan sin borrar.

### Auditoría documental posterior

| Hallazgo | Corrección | Estado |
|---|---|---|
| `Déficit físico` se definía como resultado por debajo de banda | Ahora significa contribución física media negativa; el exceso elemental se define por separado | Corregido |
| Tres valores `ruta_no_favorable` se mostraban sin advertencia | El informe de ramas y la recomendación los etiquetan y excluyen de aceptación | Corregido |
| Faltaban las sensibilidades directas C1/C2 y sus derrotas | Se añadieron medias, deltas, victorias, derrotas, mínimos y máximos | Corregido |
| Faltaban los excesos de validación de Arco Hamal | Se añadieron objetivo fijo 34,1344% y ruta 32,6322%, ambos sobre el 25% | Corregido |
| “18 ramas” podía confundirse con 18 excesos adicionales | Se distingue entre 7 filas de calibración en 5 ramas y 9 filas totales en 6 ramas | Corregido |
| Se afirmaba que 14/15 perfiles no tenían pérdidas | Se corrigió a 13/15; Spread/Fuego y Spread/Hielo son los dos perfiles con derrotas | Corregido |
| Se confundían cinco celdas calibradas con cinco que cumplen aceptación | Se distingue entre 5 celdas experimentales y 4 aceptadas al reevaluar todas las filas; solo Alto/Pierce usa exclusivamente calibración | Corregido |
| El plan usaba `unavailable_no_progression_pair` | Se conserva el plan y se explicita la etiqueta final `unavailable_no_elemental_bow_in_proxy` | Corregido |

Las dos primeras correcciones se incorporaron al generador y se materializaron en el checkpoint v6. Los cinco CSV numéricos son idénticos a v5; cambian el Markdown de ramas y los metadatos del resumen. La reauditoría final detectó los tres hallazgos adicionales anteriores. El conteo de aceptación se incorporó al generador y se materializó en v7; los cinco CSV numéricos siguen idénticos a v6. Recomendación, continuidad y diagnóstico también se corrigieron. Los checkpoints v5 y v6 se preservan sin sobrescribir.

## 3. Recalculado desde `RESULTADOS_ITERACION_05.csv`

| Split | Escenario | n favorable | Victorias | Derrotas | Media % | Mediana % | p10 % | Mín % | Máx % |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| calibración | objetivo fijo | 23 | 21 | 2 | 15,4634 | 15,7927 | 1,5763 | -4,1553 | 42,6426 |
| calibración | ruta | 20 | 19 | 1 | 13,7416 | 14,2093 | 5,7589 | -4,1553 | 32,3420 |
| validación | objetivo fijo | 6 | 6 | 0 | 16,9011 | 16,7656 | 5,2377 | 2,4561 | 34,1344 |
| validación | ruta | 6 | 6 | 0 | 17,8130 | 18,1150 | 7,7462 | 6,3516 | 32,6322 |
| neutral suplementario | objetivo fijo | 6 | 1 | 5 | -14,2973 | -13,9853 | -23,4258 | -29,4982 | 1,4139 |

La fila neutral no usa bandas objetivo de debilidad; se incluye como pantalla suplementaria, no como criterio de aceptación.

Estados de rama recalculados: 9 dentro de banda, 18 fuera de banda y 2 con alguna pérdida favorable. Las derrotas se mantienen explícitas:

- Hecate Claroluna: -0,0341% en objetivo fijo y +5,4531% en ruta.
- Destrucción de Ukanlos: -4,1553% en ambos escenarios.

G regular/Spread conserva 5 victorias y 3 pérdidas favorables, media +7,5229% y p10 -4,1553%. Una media positiva no elimina esas pérdidas.

## 4. Sensibilidades reauditadas

- En 806 filas protegidas, el daño Raw permanece idéntico al de referencia.
- `motionValues_minus_10pct`: 55/55 deltas negativos; media -5,0539 pp.
- `motionValues_plus_10pct`: 55/55 deltas positivos; media +4,2235 pp.
- `coatingStrength_1.00` y `noElementCoatings` producen el mismo daño en las 58 filas de cada variante. La razón es matemática: multiplicador elemental 1,00 neutraliza el recubrimiento; puede cambiar la etiqueta elegida, pero no el total.
- C4 directo solo dispone de 5 filas favorables; no permite una conclusión general.

## 5. Holdout y exposición histórica

El split predeclarado contiene 73 monstruos de calibración y 21 de validación. Hay 14 monstruos elegibles históricamente inéditos, pero ninguno aporta una fila favorable canónica usable en las 29 parejas guardadas.

El uso efectivo fue:

- Calibración: 23 parejas contra los monstruos 40, 65, 96 y 113.
- Validación: 6 parejas, todas contra el monstruo 67.

El monstruo 67 ya tenía 1.339 filas históricas antes de I05. Por tanto, las 6/6 victorias de validación **no constituyen un holdout genuinamente inédito**. La limitación está registrada en `results/RESUMEN_EVALUACION_I05.json` y en `results/EXPOSICION_MONSTRUOS_I05.csv`.

## 6. Dictamen

La evaluación v7 del modelo v5 es internamente reproducible y sus correcciones de código están verificadas. No demuestra causalidad exclusiva del arco porque las 29 parejas no son equivalentes en habilidades, no valida mecánicas de Recomp y no ofrece una validación favorable inédita. La decisión aplicable sigue siendo **no implementar todavía**; las 20 excepciones son candidatos de investigación, no overrides aprobados.

La reauditoría final focalizada emitió dictamen conforme, sin hallazgos altos, medios ni bajos en su alcance, y confirmó 11/11 hashes de entrada, 8/8 hashes de salida y la preservación íntegra de v5 y v6.
