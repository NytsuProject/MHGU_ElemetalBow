# Modelo v5 — Iteración 05

Fecha: 2026-11-28.  
Estado: extensión experimental del modelo auditado v4; no es una medición de MHGU ni autoriza implementación.

## 1. Alcance

`scripts/damage_model_v5.py` carga `iteration-04/scripts/damage_model_v4.py` en un módulo separado y sustituye únicamente sus puntos de extensión. No modifica Iteración 04 ni sus resultados.

La variante `original` conserva la fórmula v4. La variante `rebalance` añade resolución de parámetros por etapa, familia, combinación etapa/familia, elemento, perfil, rama, mejora y arma, además de overrides de cargas, motion values y multiplicadores por carga.

La identidad de cálculo se fija antes de transformar el arco:

| Campo | Procedencia |
|---|---|
| `weaponLevelId` | `id_nivel` canónico |
| `branchId` | `id_arma` canónico |
| `upgradeLevel` | `nivel` canónico |
| `family` | C3 original |
| `element` | elemento canónico; `Dragón` se normaliza a `Dragon` |
| `profile` | `familia/elemento` para los cinco elementos normales |
| `stage` | `_i05_stage` explícito o proxy de rareza |
| `stageFamily` | `etapa/familia`; permite calibrar las 12 celdas sin sesgo de otra etapa |

La identidad se guarda en `_i05_identity` y sobrevive a cambios de C3/C4. Así, un override no cambia el ámbito que se le aplica.

## 2. Precedencia

El orden es estricto, de menor a mayor prioridad:

```text
global
→ byFamily
→ byStage
→ byStageFamily
→ byElement
→ byProfile
→ byBranch
→ byUpgradeLevel
→ byBranchUpgrade
→ byWeaponId
→ weaponOverrides
```

Las claves de rama, mejora y arma son cadenas numéricas. `byBranchUpgrade` usa `branchId:upgradeLevel`. `byStageFamily` usa `etapa/familia`, por ejemplo `G_regular_proxy/Spread`. Los diccionarios anidados se combinan por clave; los valores escalares se reemplazan.

Los campos terminados en `Delta` se acumulan sobre el valor ya resuelto:

- `rawFactorDelta`
- `elementOffsetDelta`
- `powerShotElementDelta`
- `shotUpElementDelta`
- `rawAdditiveDelta`
- `elementAdditiveDelta`
- `affinityDelta`
- `slotsDelta`

La configuración de entrada no se muta.

## 3. Etapas

| Etapa | Rareza | Evidencia |
|---|---:|---|
| `Bajo_rango_proxy` | 1–3 | proxy de rareza |
| `Alto_rango_proxy` | 4–6 | proxy de rareza |
| `G_regular_proxy` | 7–10 | proxy de rareza |
| `Desviante_rareza_11` | 11 | proxy de rareza |

`stageOverride` permite forzar una etapa en una simulación concreta. Es una herramienta de análisis; no demuestra desbloqueo ni fabricabilidad.

## 4. Parámetros elementales

Para un arco normal Rapid/Spread/Pierce, v4 calcula primero:

```text
Raw balanceado = redondeo(Raw original × rawFactor) + rawDelta
Elemento base = redondeo(Elemento original × factor_por_valor_final + elementOffset)
               + elementValueDelta
```

El factor por valor final procede de v4: 2,00 hasta 20; 1,75 hasta 30; 1,50 hasta 40; 1,30 por encima de 40.

v5 añade después:

```text
Raw balanceado += rawAdditive
Elemento balanceado = redondeo(Elemento base × elementFactorMultiplier)
                      + elementAdditive
Afinidad = clamp(afinidad original + affinityDelta, -100, 100)
Ranuras = clamp(ranuras originales + slotsDelta, 0, 3)
```

`affinityOverride` y `slotsOverride` sustituyen el resultado, no suman sobre él. Los valores negativos de Raw o elemento se limitan a cero.

### Referencia Raw

Un arco sin elemento no se modifica por `rawFactor`, `rawDelta`, `rawAdditive`, `chargeRawMultipliers` ni `powerShotRawMultiplier` mientras `allowRawReferenceChanges` sea `false`. La protección se aplica tanto a las estadísticas del arma como al cálculo de impactos. Solo una orden explícita `allowRawReferenceChanges: true` permite alterar Raw y sus multiplicadores físicos.

Los overrides v5 de tipos de carga, niveles y motion values se aplican únicamente a la clase `elemental`. Las referencias Raw, Heavy y Blast conservan la semántica heredada de v4, incluido `retypeC4`, pero no reciben estos overrides v5; así una sensibilidad elemental no altera también el denominador de la comparación.

## 5. Cargas y motion values

Parámetros disponibles:

- `chargeTypes`: tipo absoluto por número de carga.
- `chargeLevels`: nivel absoluto por número de carga, limitado a 1–5.
- `chargeLevelDeltas`: heredado de v4; suma niveles antes del override absoluto v5.
- `charge3Type` y `charge3Level`: aliases heredados de v4.
- `retypeC4`: heredado; convierte C4 al C3 si no existe un override explícito de C4.
- `motionValuesByTypeLevel`: lista por `tipo:nivel`.
- `motionValuesByCharge`: lista por carga o por `carga:tipo:nivel`.

La resolución de motion values es:

1. `motionValuesByCharge[carga]`.
2. `motionValuesByTypeLevel[tipo:nivel]`.
3. `motionValuesByCharge[carga:tipo:nivel]`.
4. Tabla estática heredada de v4.

Una lista debe ser no vacía y contener valores positivos. Si el tipo/nivel no existe en la tabla y no hay override, la carga no se considera calculable.

La tabla estática de v4 es un supuesto del modelo, no una extracción verificada de Recomp. Los overrides no certifican mecánicas del juego.

## 6. Multiplicadores de impacto

Para cada ataque:

```text
multiplicador Raw = chargeRawMultipliers[carga]
                    × powerShotRawMultiplier si es Power Shot
multiplicador elemento = chargeElementMultipliers[carga]
```

Estos multiplicadores modifican los valores base antes de que v4 aplique carga, motion value, recubrimiento, hitzone, afinidad y truncamientos. No reemplazan `CHARGE_RAW` ni `CHARGE_ELEMENT`; se componen con ellos.

La referencia Raw ignora el multiplicador Raw salvo opt-in explícito. Los multiplicadores de elemento no tienen efecto sobre un arco sin elemento.

## 7. Recubrimientos

Se mantiene la semántica v4:

- En `rebalance`, los arcos elementales normales dejan de ofrecer recubrimientos Power y ofrecen Element 1/2.
- `elementCoatingEnabled: false` elimina Element 1/2 del arco transformado.
- `elementCoatingCapacity`, `elementCoating1Multiplier` y `elementCoating2Multiplier` controlan capacidad y multiplicadores elementales.
- Los arcos Raw conservan sus recubrimientos físicos.

La capacidad modelada no es una medición de inventario ni de consumo real.

## 8. Builds y ranuras

`simulate()` recibe la build completa mediante `armorIds`, `jewels`, `charmSlots` y `charmPoints`. La selección de joyas y la activación de habilidades se calculan una vez con las ranuras originales del arma.

En consecuencia, `slotsDelta` y `slotsOverride` cambian las ranuras declaradas del resultado, pero **no reoptimizan la build ni recalculan qué joyas caben**. La calibración I05 no usará cambios de ranuras como palanca. Cualquier propuesta futura que los use debe reoptimizar builds y repetir la equivalencia de habilidades.

Las 29 parejas de progresión heredadas no son equivalentes en habilidades: comparten entre 0 y 3 de 7 roles. Igual gasto de ranuras no convierte la comparación en una equivalencia de build.

## 9. Salida y trazabilidad

Cada simulación v5 añade o amplía:

- `weaponLevelId`, `branchId`, `upgradeLevel`, `stage`, `stageFamily`, `profile`.
- `matchedScopes`.
- `configSha256`, calculado con JSON canónico ordenado.
- `effectiveRawFactor` y `effectiveElementOffset`.
- Identidad y parámetros efectivos del arco rebalanceado.

El hash de configuración identifica el payload completo, incluidos los ámbitos y overrides.

## 10. Pruebas

La suite `tests/test_iteration_05.py` cubre:

- Parseo separado de estadísticas y recetas Kiranico.
- Rareza romana y etiqueta `Arc Shot: Blast`.
- Cruce estricto MHXX por nombre inglés y `Lv.N`.
- Precedencia completa, incluida `byStageFamily`, e identidad estable.
- Aditivos de Raw/elemento, afinidad y ranuras.
- Protección de la referencia Raw.
- Overrides de cargas y motion values.
- Rechazo de motion values inválidos.
- Paridad de daño original frente a v4 para clases elemental, Raw, Heavy y Blast.
- Integridad de 735 curvas, 60 celdas y 7.286 filas de recetas/desbloqueos.
- Coherencia de las 29 parejas no equivalentes.
- Split I05 predeclarado y limitación de validación inédita.

La suite se ejecuta con `python -m unittest discover -s analysis/v03-audit/iteration-05/tests -p 'test_*.py' -v`.

## 11. Límites

- No valida fórmulas contra MHGU/Recomp.
- No demuestra recetas, desbloqueos ni disponibilidad temporal de armas.
- No reoptimiza builds tras cambios de ranuras.
- No convierte los motion values estáticos en datos verificados.
- No mide DPS, stamina, precisión, distancia real ni consumo de recubrimientos.
- No implementa el mod definitivo.
