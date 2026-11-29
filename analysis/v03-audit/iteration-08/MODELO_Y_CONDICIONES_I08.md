# Modelo y condiciones I08

## Identidad

- Modelo: `iteration-05/scripts/damage_model_v5.py`, extensión de v4.
- SHA-256: `1ea1e9d145edb63830e9101d087588b679af278531808a7b788c1f11025b4d66`.
- Parámetros I05: `83d1d40554ce967cdc8efa868e46f61ba433871da1c0eeddd7430aae7ec9f20c`.
- Paquetes A/B/C: copias trazables de I07, sin cambios de `modelConfig`.
- Raw protegido: `allowRawReferenceChanges=false`.
- Resultado: simulación determinista, no medición de MHGU Recomp.

## Fórmula física

Para cada impacto:

```text
true_raw = max(0, raw/1.2 + rawFlat)
raw_core = floor(true_raw × CHARGE_RAW[carga] × MV/100 × ShotUpRaw × coatingRaw)
raw_distance = floor(raw_core × distancia)
raw_base = raw_distance × hitzoneFisico
raw_esperado = afinidad × raw_critico + (1-afinidad) × raw_normal
```

`hitzoneFisico` es exclusivamente `disparo/100`. La afinidad negativa usa 0,75; Critical Boost cambia el crítico positivo a 1,40.

## Fórmula elemental

```text
true_element = max(0, (elementoBase × habilidades + flats) × multiplicadorManual)
element_core = floor(true_element × CHARGE_ELEMENT[carga] × coatingElemental
                     × ShotUpElemental × PowerShotElemental)
element_normal = element_core × hitzoneElemental
element_esperado = chanceCriticoPositivo × element_normal × CriticalElement
                   + (1-chanceCriticoPositivo) × element_normal
```

`hitzoneElemental` es la columna del elemento del arco. El elemento no recibe distancia ni crítico físico ordinario. No se reutiliza la hitzone de otro elemento.

## Condiciones congeladas

- 60 disparos por prueba; quest 1,0; distancia 1,5; estado A; secuencia Power.
- Recubrimiento automático por arma y consumo por disparo tras agotar capacidad.
- Cargas posibles comunes a ambas armas/builds; C4 conserva el tratamiento histórico.
- MVs, constantes de carga, afinidad, críticos, habilidades, Power Shot, Shot Up, Critical Element, coatings y capacidad sin cambios.
- Armas, estadísticas, afinidad, ranuras, builds, población, split y hitzones originales sin cambios.
- Orden de operaciones y redondeos del modelo v4 sin cambios.

## Procedencia y límites

Las estadísticas e hitzones son datos locales documentados, pero su correspondencia exacta con Recomp no está demostrada. Las fórmulas de Raw verdadero, MVs, carga, distancia, críticos, recubrimientos y Power Shot elemental siguen siendo supuestos del proyecto. La etapa por rareza es un proxy, no una prueba de progresión. Las builds son legales según slots/runtime, no recetas MHGU verificadas.

Ningún resultado de I08 implementa el mod, certifica el modelo ni sustituye una medición controlada en Recomp.
