# Modelo de simulación I07

## Identidad

- Modelo: `iteration-05/scripts/damage_model_v5.py`, extensión de v4.
- SHA-256: `1ea1e9d145edb63830e9101d087588b679af278531808a7b788c1f11025b4d66`.
- Fórmulas canónicas: no se modifican.
- Raw protegido: `allowRawReferenceChanges=false` en todos los paquetes.
- Resultado: estimación determinista del modelo, nunca medición de MHGU Recomp.

## Procedencia por componente

| Componente | Procedencia | Tratamiento I07 |
|---|---|---|
| Estadísticas de arco e hitzones | `documented` en bases locales | Se leen sin modificar; su correspondencia exacta con Recomp es `unknown` |
| Etapa por rareza | `inferred` | Proxy de progresión, no desbloqueo |
| Recetas y fabricabilidad | `unknown` | No se usan para afirmar legalidad real |
| Raw verdadero = Raw/1,2 + efectos | `assumed` | Se conserva v4/v5 |
| Hitzone físico `disparo` | `documented` como dato; aplicación `inferred` | Se aplica solo al componente físico |
| Hitzone elemental | `documented` como dato; aplicación `inferred` | Se aplica solo al componente elemental |
| Separación física/elemental | `documented` en el código; exactitud de juego `unknown` | Se revisa sin cambiar fórmulas |
| `CHARGE_RAW` y `CHARGE_ELEMENT` | `assumed` | Se conservan constantes v4 |
| Motion values Rapid/Spread/Pierce | `assumed` | Tabla estática; no se promueve a dato Recomp |
| Distancia, quest y secuencia | `assumed` | 1,5; 1,0; Power Shot |
| Shot Up físico y elemental | `assumed` | Tablas/multiplicadores existentes |
| Power Shot elemental ×1,10 | `assumed` | Propuesta del proyecto, no mecánica confirmada |
| Afinidad y críticos | `inferred` matemáticamente; factores `assumed` | Valor esperado 1,25/1,40 y 0,75 |
| Critical Element ×1,35 | `assumed` | Solo si la build activa la habilidad |
| Recubrimientos y capacidad | `assumed` | Auto por arma; 60 disparos; no es inventario medido |
| Habilidades de daño | `inferred` desde catálogo local | Efectos del modelo; no validación Recomp |
| Redondeos y orden | `documented` en implementación; exactitud `unknown` | Truncado antes de hitzone/afinidad según v4 |
| Ranuras y builds | `documented` en runtime | No reoptimizan builds ni demuestran recetas |

## Fórmula física

Para cada impacto:

```text
true_raw = max(0, raw/1.2 + rawFlat)
raw_core = floor(true_raw × CHARGE_RAW[carga] × MV/100 × ShotUpRaw × coatingRaw)
raw_distance = floor(raw_core × distancia)
raw_base = raw_distance × hitzoneFisico
raw_esperado = afinidad × raw_critico + (1-afinidad) × raw_normal
```

La afinidad negativa usa el factor 0,75. Critical Boost cambia el crítico positivo a 1,40. El elemento no recibe el crítico físico ordinario ni la distancia.

## Fórmula elemental

```text
true_element = max(0, (elementoBase × multiplicadorHabilidades + flats) × multiplicadorManual)
element_core = floor(true_element × CHARGE_ELEMENT[carga] × coatingElemental
                     × ShotUpElemental × PowerShotElemental)
element_normal = element_core × hitzoneElemental
element_esperado = chanceCriticoPositivo × element_normal × CriticalElement
                   + (1-chanceCriticoPositivo) × element_normal
```

El total por impacto combina físico y elemental antes del multiplicador de quest y promedia los resultados enteros normal/crítico. La contribución física y elemental frente a Raw se calcula contra el total Raw de referencia.

## Cargas y familias

- C1–C4 se ejecutan cuando ambas armas/builds pueden alcanzar la carga.
- Rapid/Spread/Pierce conservan sus MVs estáticos y su identidad familiar.
- El paquete B hereda C4 retipeado a C3 de I05; la sensibilidad no cambia MVs ni mecánicas.
- El desglose por carga suma los 60 disparos, incluido el cambio a sin recubrimiento tras agotar capacidad.

## Protección contra errores revisada

- Físico usa `disparo`; elemento usa la columna del elemento.
- Los componentes se suman una sola vez por impacto.
- El recubrimiento se elige una vez por variante y se descuenta por disparo.
- Raw no recibe elemento, overrides elementales ni multiplicadores físicos v5.
- Las firmas de habilidades se calculan en runtime para A/B/C.
- `elementalModelWeaponLevelId` y `rawModelWeaponLevelId` registran los arcos realmente simulados y deben coincidir con los IDs del escenario.
- Ningún paquete cambia ranuras, habilidades, MVs, hitzones ni recetas.
