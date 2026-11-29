# Diagnóstico de Iteración 04

Fecha: 2026-11-28.  
Estado: diagnóstico cuantitativo local; no es una medición de MHGU Recomp.

## 1. Pregunta y alcance

Iteración 03 mostró que el paquete integral no resuelve la directriz de balance: Rapid sigue perdiendo, mientras Spread y Pierce presentan ventajas excesivas. Este diagnóstico pregunta qué variables explican esas diferencias antes de seleccionar parámetros E/F/G.

Se recalculó el paquete integral y ocho ablaciones sobre las mismas 762 hitzones favorables de Iteración 03. Cada fila compara la build elemental y la build Raw de la modalidad B, con igual gasto de ranuras, durante 60 liberaciones modeladas. No se cambian monstruos, hitzones, builds ni condiciones entre ablaciones.

Entradas verificadas:

- `DB/mhgu_elemental_bow.sqlite`, SHA-256 `533fc6dc97007f9a66f8099108c9c23630fedd979269b46fe4f5ffdfa6afd868`.
- `DB/mhgu_armaduras_joyas.sqlite`, SHA-256 `522384fe5beeb3ee0142c3d691981373141935d9bf20a63a0122c2e7d6265dac`.
- `analysis/v03-audit/iteration-03/results/comparaciones_paquetes_v3.csv`, SHA-256 `5b18698800174798798813abb0534396cf47485b4b7db74007162b236d82a2d2`.

Evidencia detallada: `results/ABLACIONES_DIAGNOSTICO_I04.csv`, `results/RESUMEN_ABLACIONES_I04.csv` y `results/MANIFIESTO_DIAGNOSTICO_I04.json`.

## 2. Resultado integral por familia

| Familia | Victorias | Media | Mediana | p10 | p90 | Mínimo | Máximo |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rapid | 80/254 | −7,5712% | −11,7592% | −29,4241% | +18,9882% | −41,6710% | +64,5071% |
| Spread | 239/254 | +43,3676% | +37,8735% | +3,4808% | +93,2460% | −12,8130% | +164,6986% |
| Pierce | 254/254 | +65,1813% | +57,6042% | +24,9198% | +112,8169% | +5,1724% | +203,2292% |

Las 189 derrotas favorables se reparten así: 174 Rapid, 15 Spread y 0 Pierce. Por banda de debilidad son 110 moderadas, 68 claras y 11 muy altas. Una media global positiva no corrige estas pérdidas individuales.

### Dependencia de la debilidad

| Familia | Moderada | Clara | Muy alta |
|---|---:|---:|---:|
| Rapid | −25,07% | −4,71% | +17,65% |
| Spread | +15,28% | +49,30% | +81,24% |
| Pierce | +33,31% | +72,11% | +107,77% |

Rapid necesita una mejora estructural en debilidades moderadas y claras. Spread supera el objetivo ya en moderadas. Pierce supera el objetivo incluso en moderadas y alcanza excesos muy superiores al +25% deseado en debilidades muy altas.

## 3. Descomposición física/elemental

Las contribuciones se expresan en puntos porcentuales sobre el daño total Raw de referencia.

| Familia | Contribución física | Contribución elemental | Participación elemental en el daño elemental |
|---|---:|---:|---:|
| Rapid | −66,8521 pp | +59,1432 pp | 62,4686% |
| Spread | −50,8600 pp | +94,4052 pp | 64,0399% |
| Pierce | −44,9058 pp | +110,1563 pp | 65,0219% |

La pérdida física es mayor en Rapid que en las otras familias, y su ganancia elemental no la compensa. En Spread y Pierce ocurre lo contrario: el elemento compensa holgadamente el déficit físico. Por tanto, no es correcto tratar el problema como un único multiplicador elemental global.

## 4. Efectos de las ablaciones

La ablación integral reproduce 573/762 victorias y +33,6592% medio, coherente con Iteración 03.

| Variable modificada | Media global | Victorias | Efecto aproximado |
|---|---:|---:|---:|
| Integral | +33,6592% | 573/762 | — |
| Raw factor 0,70 | +27,4763% | 527/762 | −6,18 pp |
| Offset elemental 0,00 | +24,5127% | 532/762 | −9,15 pp |
| Capacidad elemental 20 | +15,9765% | 477/762 | −17,68 pp |
| Recubrimientos ×1,35/×1,50 | +28,6521% | 548/762 | −5,01 pp |
| Sin recubrimientos elementales | +4,1879% | 408/762 | −29,47 pp |
| Power Shot elemental 1,00 | +27,0890% | 546/762 | −6,57 pp |
| Shot Up elemental 1,00 | +29,2981% | 560/762 | −4,36 pp |
| C4 sin retipar | +28,2348% | 549/762 | −5,42 pp |

Estos efectos no son aditivos ni deben extrapolarse por separado a otros paquetes.

### Efecto por familia

| Ablación | Rapid medio | Spread medio | Pierce medio |
|---|---:|---:|---:|
| Integral | −7,5712% | +43,3676% | +65,1813% |
| Raw factor 0,70 | −12,2274% | +36,0815% | +58,5750% |
| Offset elemental 0,00 | −13,6047% | +34,2586% | +52,8841% |
| Capacidad 20 | −19,4156% | +24,4418% | +42,9032% |
| Recubrimientos v0.3 | −10,7781% | +37,9167% | +58,8178% |
| Sin recubrimientos elementales | −27,3119% | +11,8247% | +28,0511% |
| Power Shot elemental 1,00 | −11,9446% | +36,2906% | +56,9210% |
| Shot Up elemental 1,00 | −10,5096% | +43,3676% | +55,0364% |
| C4 original | −12,5361% | +39,3405% | +57,9000% |

Conclusiones:

1. **Raw:** reducir el factor de 0,80 a 0,70 empeora todas las familias, especialmente Rapid. Subir Raw solo en Rapid es una vía para reducir su déficit físico sin levantar indiscriminadamente Spread/Pierce.
2. **Elemento:** el offset 0,20 aporta daño en las tres familias, pero no basta para Rapid y contribuye al exceso de Spread/Pierce.
3. **Recubrimientos:** la capacidad 50 y los recubrimientos elementales son una causa importante del exceso. Sin embargo, Spread y Pierce siguen teniendo +11,82% y +28,05% sin recubrimientos elementales; el problema no es solo el recubrimiento.
4. **Power Shot:** eliminarlo como bonus elemental perjudica a las tres familias. No explica por sí solo la diferencia entre ellas.
5. **Shot Up:** no cambia Spread en esta pantalla, pero reduce Pierce unos 10,14 pp y Rapid unos 2,94 pp. Su contribución depende de las habilidades activas de cada build.
6. **C4:** retipificar C4 ayuda a las tres familias. Aun sin retipar, Pierce gana 251/254, por lo que conserva otra fuente de ventaja.
7. **Patrón e hitzones:** las diferencias que permanecen sin recubrimientos elementales apuntan a movimiento, número de impactos, déficit físico y distribución anatómica. Una ablación no demuestra cuál de esos factores domina dentro del juego.

## 5. Diagnóstico por perfil

Medias del integral en las 762 hitzones favorables:

| Familia | Fuego | Agua | Hielo | Trueno | Dragón |
|---|---:|---:|---:|---:|---:|
| Rapid | −1,36% | −9,61% | −15,19% | −9,22% | +2,60% |
| Spread | +61,51% | +63,19% | +35,44% | +27,97% | +30,23% |
| Pierce | +69,72% | +56,39% | +57,25% | +73,71% | +63,73% |

No todos los elementos necesitan la misma corrección. Rapid/Hielo es el perfil más débil; Rapid/Agua y Rapid/Trueno también requieren atención. Rapid/Fuego está cerca del equilibrio global, pero eso no demuestra que gane todas sus zonas. Rapid/Dragón es el único perfil Rapid con media positiva, aunque su distribución sigue debiendo revisarse.

Dentro de Spread, Fuego y Agua presentan los mayores excesos. Dentro de Pierce, Trueno y Fuego son los más elevados. Hielo y Trueno de Spread son algo menores, pero siguen por encima del intervalo deseado.

## 6. Rutas y progresión

En la salida histórica de Iteración 03, las 15 rutas objetivo del integral en modalidad B obtenían 13/15 victorias y +60,359% medio; Rapid/Fuego (−5,092%) y Rapid/Trueno (−5,769%) perdían. El objetivo fijo B conservaba 13/15 y +55,083%.

La reejecución de Iteración 04 corrigió el fallback de ruta: cuando una zona preferida no existe, usa una zona visible del monstruo evaluado, no la zona objetivo. El objetivo fijo no cambia; la ruta histórica no debe compararse directamente con la corregida.

| Escenario | Modalidad | Histórico I03 | Runner I04 corregido |
|---|---|---:|---:|
| Objetivo fijo | A | 15/15; +70,471% | 15/15; +70,4709% |
| Objetivo fijo | B | 13/15; +55,083% | 13/15; +55,0834% |
| Ruta anatómica | A | 15/15; +74,248% | 15/15; +69,2404% |
| Ruta anatómica | B | 13/15; +60,359% | 13/15; +56,2762% |

El integral corregido mantiene dos derrotas en ruta B. G, con la misma ruta corregida, obtiene 14/15 y +35,1137%; su única pérdida es Rapid/Trueno (−2,7353%).

La progresión del integral también se reejecutó con el fallback corregido:

| Etapa | Integral histórico | Integral corregido |
|---|---:|---:|
| Bajo rango | 14/14; +38,91% | 13/14; +34,7907% |
| Alto rango | 5/5; +20,59% | 5/5; +17,6317% |
| G regular | 5/6; +11,76% | 5/6; +8,7794% |
| Desviante | 4/4; +27,99% | 3/4; +24,9549% |
| Total ruta | 28/29; +28,6275% | 26/29; +25,0940% |

El total medio sí cambia de forma material: pasa de +28,6275% a +25,0940%, unos 3,53 puntos porcentuales menos. También cambia la composición de victorias y derrotas. El integral sigue sobrepotenciando Bajo y Desviante y aún pierde un caso de G regular. Estas 29 parejas usan ventanas de rareza e igual gasto de ranuras, pero no son equivalentes en habilidades. La progresión es aproximada: la base local no contiene recetas ni desbloqueos completos de armas.

## 7. Implicaciones para E/F/G

- **E — familia:** debe separar Raw y offset elemental por Rapid/Spread/Pierce. Rapid puede necesitar más Raw; Spread y Pierce deben compensar con menos elemento y con la capacidad estándar de 20 recubrimientos.
- **F — progresión:** debe ajustar etapas sin asumir que una mejora global sirve para Bajo, Alto, G y Desviante. Debe evaluar objetivo fijo y ruta anatómica.
- **G — integración:** debe aplicar deltas de etapa sobre E y admitir excepciones de perfil solo cuando la evidencia de calibración las justifique. La validación por monstruo no debe usarse para seleccionar parámetros.
- **C1–C4 y estadísticas:** las sensibilidades de carga deben evaluarse por separado; el diagnóstico actual no autoriza cambios de motion values, afinidad o defensa sin una simulación adicional.
- **Recubrimientos:** deben conservarse como hipótesis explícitas. No se debe confundir una capacidad experimental con una mecánica confirmada de Recomp.

## 8. Límites

- Las 762 filas son una pantalla controlada de una hitzone por comparación, no una trayectoria observada.
- Las rutas anatómicas son supuestos repetibles de exposición.
- La modalidad B conserva diferencias de habilidades y rareza; igual gasto de ranuras no significa equivalencia.
- Los resultados son daño por 60 liberaciones, no DPS.
- No se miden cadencia, stamina, fallos, aperturas, vida del monstruo ni consumo real de recubrimientos.
- Las ablaciones son sensibilidades del modelo, no pruebas de mecánicas del juego.
