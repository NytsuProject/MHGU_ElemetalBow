# Diagnóstico y datos — Iteración 05

Fecha: 2026-11-28.  
Estado: auditoría y preparación de calibración. Ningún parámetro está aprobado para implementación.

## 1. Alcance y decisiones previas

Iteración 05 continúa la auditoría de arco elemental sin repetir la búsqueda E/F/G de Iteración 04 y sin aplicar otro multiplicador global. El objetivo es representar la progresión real por rama y nivel, calibrar diferencias por etapa y familia, y reservar excepciones por perfil o arma para casos con evidencia suficiente.

Se conservan estas restricciones:

- No modificar `main`, Iteraciones 02–04 ni MHGU Recomp.
- No fusionar el PR #6.
- No hacer commit, push, merge ni crear otro PR sin autorización.
- No implementar todavía el balance definitivo.
- No inventar recetas, materiales, desbloqueos, curvas, hitzones, motion values ni mecánicas.
- No sobrescribir resultados previos ni publicar bases de datos locales.
- Toda validación manual pendiente debe permanecer explícitamente pendiente.

## 2. Entradas verificadas

| Entrada | SHA-256 | Uso |
|---|---|---|
| `DB/mhgu_elemental_bow.sqlite` | `533fc6dc97007f9a66f8099108c9c23630fedd979269b46fe4f5ffdfa6afd868` | Base canónica local de arcos, monstruos e hitzones |
| `DB/mhgu_armaduras_joyas.sqlite` | `522384fe5beeb3ee0142c3d691981373141935d9bf20a63a0122c2e7d6265dac` | Armaduras, habilidades y joyas del modelo |
| I03 `comparaciones_paquetes_v3.csv` | `5b18698800174798798813abb0534396cf47485b4b7db74007162b236d82a2d2` | Catálogo histórico de enfrentamientos y exposición |
| I03 `builds_progresion_v3.json` | `6774b23ff70b179e08cd35be61223004988f950d5d0abf5fd985b31b3a1fb756` | 29 parejas de progresión guardadas |
| I04 `RESULTADOS_PAQUETES_EFG.csv` | `9a31ed7e5e7285a269c921300be3b427dbc60039a633c205d6b990f06e352239` | Exposición histórica y comparaciones E/F/G |
| I04 `PARAMETROS_PAQUETES_EFG.json` | `250ba92d2ffec5d5812a25143f8e9ba625eb7806a0a7e55d8596f83115a4b362` | Protocolo I04 y población de monstruos evaluable |
| I04 `PACKAGE_v03_baseline_catalog.csv` | `ac0b3c7b60c697387c4deaea69be32d22c33b24b76b809cb249cf6be5c9d1b27` | 762 filas favorables y 900 neutrales reutilizables |

La base de arcos incluida en el repositorio no se usa como sustituto de la base canónica. Las bases SQLite se leen localmente y no se copian al repositorio.

## 3. Reconstrucción de progresión

La reconstrucción local cubre:

- 107 ramas.
- 735 niveles de arco con identificador estable.
- 172 niveles con referencias Hyper en la fuente Kiranico.
- 60 celdas de la matriz 4 etapas × 15 perfiles.
- 7.286 filas de recetas y desbloqueos, todas con su estado de evidencia.

La identidad utilizada por el modelo v5 es:

- `weaponLevelId = id_nivel`.
- `branchId = id_arma`.
- `upgradeLevel = nivel`.
- Familia obtenida del tipo de disparo C3 original.
- Elemento normalizado, incluido `Dragon`.
- Etapa explícita o proxy por rareza.

### Etapas

| Clave | Ventana de rareza | Naturaleza |
|---|---:|---|
| `Bajo_rango_proxy` | 1–3 | Proxy secundario |
| `Alto_rango_proxy` | 4–6 | Proxy secundario |
| `G_regular_proxy` | 7–10 | Proxy secundario |
| `Desviante_rareza_11` | 11 | Proxy secundario |

La rareza no demuestra el momento real de desbloqueo. Las curvas son estimaciones reconstruidas, no mediciones de Recomp.

## 4. Evidencia de recetas y desbloqueos

Kiranico etiqueta las páginas como MHGU, pero incluye referencias Hyper/MHXX que requieren comprobación de versión y región. La fuente local MHXX coincide en nombre inglés y nivel explícito para los 735 niveles, pero pertenece a otra versión del juego.

Cruces disponibles:

| Comprobación | Resultado |
|---|---:|
| Niveles MHXX emparejados de forma única | 735/735 |
| Raw iguales | 735/735 |
| Rareza iguales | 735/735 |
| Ranuras iguales | 735/735 |
| Afinidad diferente | 252 |
| Afinidad igual | 483 |
| Claves de material Kiranico | 2.791 |
| Claves de material MHXX | 2.280 |
| Claves compartidas | 2.097 |
| Cantidades iguales en claves compartidas | 2.097/2.097 |
| Recetas MHGU verificadas | 0 |

Por tanto:

- `recipe_material` y `price` proceden de Kiranico, pero no se promueven a receta MHGU verificada cuando hay ambigüedad de versión.
- `recipe_material_candidate`, `price_candidate` y `arena_association_candidate` permanecen como candidatos.
- Las asociaciones de arena no proporcionan un mapa general de desbloqueos.
- Los significados P/U y ProPx/LvUpPx siguen siendo hipótesis sin diccionario local formal.

## 5. Matriz de 60 celdas

Disponibilidad de armas en el proxy:

| Estado | Celdas |
|---|---:|
| Disponible con progresión aproximada | 29 |
| Sin arco elemental en el proxy | 26 |
| Sin referencia Raw en el proxy | 5 |

Evidencia de comparación:

| Estado | Celdas |
|---|---:|
| Sin pareja de etapa guardada | 31 |
| Pareja guardada no equivalente | 29 |
| Pareja equivalente validada | 0 |

Las 29 parejas de progresión no incluyen un campo explícito de equivalencia, pero registran `equivalentRoleCount`. La regla de Iteración 02 exige que las siete funciones alcancen exactamente el tier solicitado en ambas builds. Los conteos guardados son 0–3 de 7; en consecuencia, las 29 parejas son `not_equivalent`.

Esto impide afirmar que una diferencia de daño se deba únicamente al arma. La calibración I05 debe reportar siempre:

- `equivalenceStatus`.
- `equivalentRoleCount` y `roleCount`.
- Presupuesto de ranuras usado.
- Build exacta utilizada.

Las 29 parejas ocupan 10 celdas etapa × familia. Las otras dos celdas no tienen pareja de progresión:

- `G_regular_proxy / Pierce`: no hay arco Pierce elemental en el proxy.
- `Desviante_rareza_11 / Spread`: no hay arco Spread elemental en el proxy.

Esas dos celdas deben figurar como no calibrables, no rellenarse con parámetros inventados ni tomar prestados sin declararlo.

## 6. Exposición histórica y split I05

La exposición histórica se define como la presencia de un monstruo en cualquiera de estas salidas:

- I03 `comparaciones_paquetes_v3.csv`.
- I03 `comparacion_builds_progresion_v3.csv`.
- I04 `RESULTADOS_PAQUETES_EFG.csv`.
- I04 `ABLACIONES_DIAGNOSTICO_I04.csv`.
- I04 `ABLACIONES_I04.csv`.

Resultado:

- 80 monstruos ya observados.
- 14 monstruos elegibles según la población I04 que no tenían filas históricas:
  `43, 51, 61, 69, 72, 81, 85, 92, 93, 98, 105, 117, 125, 130`.
- De esos 14, ninguno tiene una hitzone que cumpla simultáneamente `disparo >= 45` y `elemento >= 15` para alguno de los cinco elementos.

### Split predeclarado

Archivo: `results/SPLIT_I05.json`.

- Sal: `MHGU-I05-holdout-v1`.
- Asignación: `SHA256(sal:monsterId)`, validación si los primeros ocho dígitos hexadecimales módulo 5 son cero.
- Unidad: monstruo completo; ninguna hitzone se divide entre particiones.
- Población: unión de las listas de calibración y validación I04, 94 monstruos.
- Calibración I05: 73 monstruos.
- Validación I05: 21 monstruos.
- Filas favorables I04 asignadas: 582 a calibración y 180 a validación.
- Monstruos inéditos en validación I05: 72 y 105.
- Monstruos inéditos con alguna fila favorable: 0.

**Interpretación obligatoria:** I05 tiene una partición de monstruos nueva, pero no existe un conjunto de validación favorable genuinamente inédito. La validación I05 es una validación de generalización sobre monstruos ya observados, no una validación fuera de toda exposición histórica.

La declaración completa y el detalle por monstruo se conservan en:

- `results/SPLIT_I05.json`.
- `results/EXPOSICION_MONSTRUOS_I05.csv`.

El split se creó antes de ejecutar la calibración I05.

## 7. Criterios de evaluación

Se comparan builds elemental y Raw bajo las mismas condiciones de quest, distancia, estado, carga, secuencia, recubrimiento y enfrentamiento. Las bandas de ventaja elemental son:

| Debilidad elemental | Ventaja total buscada |
|---|---:|
| Moderada, 15–19 | +5% a +12% |
| Clara, 20–29 | +10% a +20% |
| Muy alta, >=30 | +15% a +25% |

Cada resultado debe exponer, como mínimo:

- Número de filas.
- Victorias y derrotas.
- Media y mediana.
- Percentil 10 no negativo como objetivo de robustez.
- Mínimo y máximo.
- Medianas por banda de debilidad.
- Pérdidas favorables individuales.
- Filas por encima de la banda más un margen excesivo.
- Contribución física y elemental a la diferencia.
- Proporción elemental del daño total de la build elemental.

Las medias positivas no ocultan pérdidas favorables. Una celda con pérdidas favorables no se declara resuelta.

## 8. Plan de calibración predeclarado

1. Usar el split I05 sellado; no consultar filas de validación durante la selección de parámetros.
2. Evaluar por separado fijación de hitzone y ruta anatómica configurable.
3. Calibrar cada una de las 10 celdas etapa × familia con parejas disponibles.
4. Declarar las dos celdas sin cobertura; la etiqueta final usada es `unavailable_no_elemental_bow_in_proxy`.
5. Buscar primero factores Raw y offsets elementales acotados; no cambiar recubrimientos, motion values ni builds durante esta fase.
6. Priorizar pérdidas favorables y distancia a la banda; penalizar excesos grandes.
7. Guardar rejilla completa, semilla o sal, identificadores, hashes, configuraciones y checkpoints.
8. Añadir excepciones de perfil, rama o arma solo si la evidencia de calibración las sostiene y la validación no las contradice.
9. Ejecutar sensibilidades de carga, recubrimiento, ruta y escenario después de fijar la selección.
10. Mantener los resultados como candidatos experimentales hasta la validación independiente y Recomp.

## 9. Limitaciones que condicionan la conclusión

- No hay recetas MHGU generalmente verificadas.
- La etapa por rareza es un proxy, no una línea temporal de desbloqueo.
- Las 29 parejas de progresión no son equivalentes por habilidades.
- El optimizador I03 tiene límites de búsqueda y no demuestra optimalidad.
- No existe validación favorable en monstruos históricamente inéditos.
- Las rutas anatómicas son exposición configurable, no trayectorias medidas dentro del juego.
- Los resultados son estimaciones del modelo, no mediciones de runtime de MHGU Recomp.
- Cambiar ranuras mediante v5 no reoptimiza builds ni recoloca joyas; no se usará como palanca de calibración.
