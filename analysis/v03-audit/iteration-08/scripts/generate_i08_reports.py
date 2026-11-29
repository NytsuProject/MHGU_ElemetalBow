from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


def read_csv(name: str) -> list[dict[str, str]]:
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def fmt(value: Any, digits: int = 2) -> str:
    if value is None or value == "":
        return "—"
    if isinstance(value, bool):
        return "sí" if value else "no"
    if isinstance(value, float):
        return f"{value:.{digits}f}"
    return str(value).replace("|", "\\|")


def table(headers: list[str], rows: list[list[Any]]) -> str:
    output = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    output.extend("| " + " | ".join(fmt(value) for value in row) + " |" for row in rows)
    return "\n".join(output)


def yes(value: Any) -> str:
    return "sí" if str(value) == "True" else "no"


def audit_report(manifest: dict[str, Any], audit: dict[str, Any]) -> str:
    hashes = manifest["inputHashes"]
    actual = audit["actual"]
    return f"""# Auditoría de I07 — Iteración 08

## Punto de partida

I08 parte de `iteration-07-simulacion-balance`, commit `d6af608761ac6840519d1d233ff2b9d5c35be037`, y trabaja en `iteration-08-correccion-hitzones`. I07 publicó 8.422 escenarios, 33.688 resultados, 80 monstruos, 15 perfiles y 10 celdas etapa × familia. Su cierre fue `NO_ACCEPTABLE_PACKAGE`; B fue el menor score, pero no superó los gates.

No se modifican I07, `main`, las bases SQLite, los CSV canónicos, los JSON de armas, las hitzones originales, MHGU Recomp ni el mod.

## Entradas congeladas verificadas

| Entrada | SHA-256 |
|---|---|
| Modelo v5 | `{hashes['MHGU_ElemetalBow/analysis/v03-audit/iteration-05/scripts/damage_model_v5.py']}` |
| Parámetros I05 | `{hashes['MHGU_ElemetalBow/analysis/v03-audit/iteration-05/PARAMETROS_ETAPA_FAMILIA.json']}` |
| CSV de hitzones | `{hashes['MHGU_ElemetalBow/data/csv/monstruo_hitzonas.csv']}` |
| Base de armas | `{hashes['DB/mhgu_elemental_bow.sqlite']}` |
| Base de armadura/joyas | `{hashes['DB/mhgu_armaduras_joyas.sqlite']}` |
| Escenarios I07 | `{hashes['MHGU_ElemetalBow/analysis/v03-audit/iteration-07/ESCENARIOS_SIMULACION_I07.csv']}` |
| Resultados I07 | `{hashes['MHGU_ElemetalBow/analysis/v03-audit/iteration-07/RESULTADOS_SIMULACION_I07.csv']}` |

Las configuraciones A/B/C se comparan con los JSON publicados y sus hashes; sus `modelConfig` son idénticos. Raw permanece protegido con `allowRawReferenceChanges=false`.

## Defecto metodológico confirmado

`i07_common.eligible_zones()` exigía `disparo >= 45`. Esa condición mezclaba elegibilidad elemental con daño físico. El modelo v4 usa `disparo` exclusivamente para el componente físico y la columna del elemento del arco para el componente elemental; una zona con Disparo bajo podía ser favorable elementalmente.

Recuento recalculado sobre los 80 monstruos publicados:

| Comprobación | Directiva | Recalculado | Coincide |
|---|---:|---:|---|
| Hitzones elegibles sin filtro | 538 | {actual['eligibleAll']} | {yes(actual['eligibleAll'] == audit['expectedDirective']['eligibleAll'])} |
| Hitzones con Disparo ≥45 | 136 | {actual['eligibleI07ShotGe45']} | {yes(actual['eligibleI07ShotGe45'] == audit['expectedDirective']['eligibleI07ShotGe45'])} |
| Hitzones excluidas por Disparo <45 | 402 | {actual['excludedShotLt45']} | {yes(actual['excludedShotLt45'] == audit['expectedDirective']['excludedShotLt45'])} |
| Zonas de Disparo bajo con algún elemento ≥15 | 282 | {actual['excludedFavorableUniqueZones']} | {yes(actual['excludedFavorableUniqueZones'] == audit['expectedDirective']['excludedFavorableUniqueZones'])} |
| Monstruos con una zona favorable excluida | 74 | {actual['monstersWithExcludedFavorable']} | {yes(actual['monstersWithExcludedFavorable'] == audit['expectedDirective']['monstersWithExcludedFavorable'])} |
| Filas duplicadas de hitzone en el catálogo | 0 | {audit['duplicateHitzoneRowsInCatalog']} | {yes(audit['duplicateHitzoneRowsInCatalog'] == 0)} |

Registros favorables excluidos por elemento: Fuego {actual['excludedFavorableRecordsByElement']['Fuego']}, Agua {actual['excludedFavorableRecordsByElement']['Agua']}, Hielo {actual['excludedFavorableRecordsByElement']['Hielo']}, Trueno {actual['excludedFavorableRecordsByElement']['Trueno']} y Dragón {actual['excludedFavorableRecordsByElement']['Dragon']}. Los conteos se superponen porque una zona puede ser débil a varios elementos.

## Población

El split I04/I05 contiene 92 IDs tras excluir 72 y 105. I07 solo publicó escenarios ejecutables para 80. I08 congela exactamente esos 80 y registra los 12 restantes como fuera de la población ejecutable publicada: {', '.join(map(str, audit['nonExecutableSplitMonsterIds']))}. No se incorporan monstruos nuevos.

## Alcance de la auditoría

La corrección es metodológica. No valida mecánicas, motion values, recetas, builds equivalentes fuera del runtime ni correspondencia exacta con MHGU Recomp. La partición validation I05 sigue siendo exploratoria y no independiente.
"""


def correction_report(manifest: dict[str, Any], audit: dict[str, Any]) -> str:
    sampling = [row for row in read_csv("COMPARACION_I07_I08.csv") if row["comparisonType"] == "sampling_audit"]
    lookup = {}
    for row in sampling:
        for column in ("i07Value", "i08RepresentativeValue", "i08AllHitzonesValue"):
            if row[column] not in {"", None}:
                lookup[(row["metric"], column)] = row[column]
    scenario_rows = []
    for sample, label in (("all_eligible_hitzones", "Todas las hitzones"),
                          ("representative_no_shot_filter", "Representante sin filtro")):
        scenario_rows.append([label, manifest["scenarioCountsBySample"][sample],
                              manifest["resultCountsBySample"][sample], "principal" if sample.startswith("all_") else "secundaria"])
    return f"""# Corrección de hitzones I08

## Regla corregida

La elegibilidad de I08 requiere únicamente:

1. Monstruo perteneciente a los 80 publicados por I07.
2. `estado_tabla == A`.
3. `nombre_resuelto == 1`.
4. `es_slot_interno == 0`.

No existe ningún umbral de Disparo para elegir una hitzone. `disparo` se conserva como dato físico real; no se promedia, sustituye ni intercambia con el elemento.

## Muestras separadas

| Muestra | Escenarios | Resultados | Uso |
|---|---:|---:|---|
{chr(10).join('| ' + ' | '.join(map(str, row)) + ' |' for row in scenario_rows)}

- `all_eligible_hitzones`: A recorre todas las zonas de cada monstruo; B/C amplían sus monstruos guardados a todas las zonas elegibles. Es la evaluación principal.
- `representative_no_shot_filter`: A conserva una zona determinista por monstruo/tipo, pero sin filtro de Disparo. Sirve para aislar el efecto del filtro. B/C siguen ampliadas a todas sus zonas, como exige la directiva.
- Los IDs, CSV y resultados de ambas muestras son distintos y no se combinan.

## Efecto del muestreo

| Métrica | I07 | I08 representante | I08 todas |
|---|---:|---:|---:|
| Escenarios | {lookup.get(('scenarioRows', 'i07Value'), '—')} | {lookup.get(('scenarioRows', 'i08RepresentativeValue'), '—')} | {lookup.get(('scenarioRows', 'i08AllHitzonesValue'), '—')} |
| Hitzones únicas seleccionadas | {lookup.get(('uniqueHitzones', 'i07Value'), '—')} | {lookup.get(('uniqueHitzones', 'i08RepresentativeValue'), '—')} | {lookup.get(('uniqueHitzones', 'i08AllHitzonesValue'), '—')} |
| Hitzones únicas favorables | {lookup.get(('uniqueFavorableHitzones', 'i07Value'), '—')} | {lookup.get(('uniqueFavorableHitzones', 'i08RepresentativeValue'), '—')} | {lookup.get(('uniqueFavorableHitzones', 'i08AllHitzonesValue'), '—')} |
| Escenarios favorables | {lookup.get(('favorableScenarioRows', 'i07Value'), '—')} | {lookup.get(('favorableScenarioRows', 'i08RepresentativeValue'), '—')} | {lookup.get(('favorableScenarioRows', 'i08AllHitzonesValue'), '—')} |
| Monstruos con escenarios favorables | {lookup.get(('favorableIndependentMonsterCount', 'i07Value'), '—')} | {lookup.get(('favorableIndependentMonsterCount', 'i08RepresentativeValue'), '—')} | {lookup.get(('favorableIndependentMonsterCount', 'i08AllHitzonesValue'), '—')} |

La comparación directa separa tres efectos:

1. **Filtro de Disparo:** I07 frente a la muestra representativa sin filtro. Si la zona representante cambia, el cambio se atribuye al conjunto de elegibilidad, no a parámetros.
2. **Ampliación a todas las hitzones:** representante sin filtro frente a todas las hitzones.
3. **Población/datos/modelo:** los 80 IDs y los hashes son iguales. Todos los escenarios coincidentes I07/I08 se recalculan y exigen igualdad exacta en daño físico, elemental, total y diferencia porcentual. La agregación se detiene si aparece una discrepancia.

## Independencia estadística

Cada fila conserva perfil, monstruo, hitzone, parte, elemento, familia, etapa, carga, componentes de daño, total, diferencia porcentual, banda y estado. Para la selección, A/B se colapsan en una unidad paquete/partición/perfil/monstruo/objetivo; las etapas no vuelven a pesar. La dispersión por etapa usa medianas etapa × monstruo en una agregación separada. Los estadísticos posteriores dan un peso igual a cada monstruo; un monstruo con más hitzones no pesa más.

Se publican ambos niveles, p10/p90, monstruos con derrota, monstruos con cualquier pérdida, monstruos con ventaja excesiva y medianas excesivas cuando la banda es única. Las bandas mixtas no reciben una banda inventada: se conservan sus conteos y se publican separadas en `RESUMEN_POR_BANDA_I08.csv`.

## Gates

Los gates se calculan por escenario y por unidad monstruo. La selección principal usa la ponderación por monstruo. Una métrica ausente no aprueba un gate. Las tasas de pérdida y exceso por monstruo usan la mediana interna para derrota y cualquier exceso interno para ventaja excesiva; esta última regla es conservadora y queda declarada. Las victorias y derrotas son estrictas; los empates se reportan aparte y no cuentan como victorias de Raw.
"""


def model_report(manifest: dict[str, Any]) -> str:
    hashes = manifest["inputHashes"]
    return f"""# Modelo y condiciones I08

## Identidad

- Modelo: `iteration-05/scripts/damage_model_v5.py`, extensión de v4.
- SHA-256: `{hashes['MHGU_ElemetalBow/analysis/v03-audit/iteration-05/scripts/damage_model_v5.py']}`.
- Parámetros I05: `{hashes['MHGU_ElemetalBow/analysis/v03-audit/iteration-05/PARAMETROS_ETAPA_FAMILIA.json']}`.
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
"""


def recommendation_report(manifest: dict[str, Any]) -> str:
    best_name = manifest["bestSimulationPackage"]
    audit = json.loads((ROOT / "AUDITORIA_ELEGIBILIDAD_HITZONES_I08.json").read_text(encoding="utf-8"))
    hitzone_counts = audit["actual"]
    packages = [row for row in read_csv("COMPARACION_PAQUETES_I08.csv")
                if row["partition"] == "calibration" and row["sample"] == "all_eligible_hitzones"]
    direct = read_csv("COMPARACION_I07_I08.csv")
    profiles = [row for row in read_csv("RESUMEN_POR_PERFIL_I08.csv")
                if row["sample"] == "all_eligible_hitzones" and row["i05Partition"] == "calibration"
                and row["package"] == best_name and row["category"] == "A" and row["targetType"] == "favorable"
                and row["analysisLevel"] == "monster_weighted"]
    stages = [row for row in read_csv("RESUMEN_POR_ETAPA_FAMILIA_I08.csv")
              if row["sample"] == "all_eligible_hitzones" and row["i05Partition"] == "calibration"
              and row["package"] == best_name and row["category"] == "A" and row["targetType"] == "favorable"
              and row["analysisLevel"] == "monster_weighted"]
    elements = [row for row in read_csv("RESUMEN_POR_ELEMENTO_I08.csv")
                if row["sample"] == "all_eligible_hitzones" and row["i05Partition"] == "calibration"
                and row["package"] == best_name and row["category"] == "A" and row["targetType"] == "favorable"
                and row["analysisLevel"] == "monster_weighted"]
    bands = [row for row in read_csv("RESUMEN_POR_BANDA_I08.csv")
             if row["sample"] == "all_eligible_hitzones" and row["i05Partition"] == "calibration"
             and row["package"] == best_name and row["category"] == "A" and row["targetType"] == "favorable"
             and row["analysisLevel"] == "monster_weighted"]
    changes = [row for row in read_csv("CAMBIOS_POR_PERFIL_I07_I08.csv")
               if row["i05Partition"] == "calibration" and row["package"] == best_name and row["category"] == "A"
               and row["targetType"] == "favorable" and row["analysisLevel"] == "monster_weighted"
               and row["metric"] == "medianPP"]
    change_by_profile = {row["profile"]: row for row in changes}
    best = next(row for row in packages if row["package"] == best_name)
    passing = [row["package"] for row in packages if row["package"] != "V03_BASELINE"
               and row["meetsSimulationGates"] == "True"]
    status = manifest["status"]
    failed = json.loads(best["failedGates"])
    failed_text = ", ".join(failed) or "ninguno"

    package_table = table(
        ["Paquete", "Score", "Pérdidas fav %", "Excesos %", "Mediana pp", "p10 pp", "p90 pp",
         "Elemental gana neutral %", "Elemental gana resistente %", "Dispersión perfiles pp", "Dispersión etapas pp", "Monstruos", "Gates"],
        [[row["package"], row["objectiveScoreLowerBetter"], row["favorableLossRatePct"],
          row["favorableExcessiveRatePct"], row["favorableMedianPP"], row["favorableP10PP"],
          row["favorableP90PP"], row["neutralElementalWinRatePct"], row["resistantElementalWinRatePct"],
          row["profileMedianSpreadPP"], row["stageMedianSpreadPP"], row["favorableIndependentMonsterCount"],
          yes(row["meetsSimulationGates"])] for row in packages],
    )
    profile_table = table(
        ["Perfil", "Monstruos", "Victorias %", "Mediana monstruo pp", "p10 pp", "p90 pp", "Mín pp", "Máx pp",
         "Derrota mediana %", "Alguna pérdida %", "Algún exceso %"],
        [[row["profile"], row["monsterCount"], row["winRatePct"], row["monsterWeightedMedianPP"],
          row["p10"], row["p90"], row["min"], row["max"], row["monstersWithMedianDefeatPct"],
          row["monstersWithAnyLossPct"], row["monstersWithAnyExcessiveAdvantagePct"]] for row in profiles],
    )
    change_table = table(
        ["Perfil", "Mediana I07 pp", "Mediana representante pp", "Δ filtro pp", "Mediana todas pp", "Δ muestreo pp"],
        [[row["profile"], row["i07Value"], row["i08RepresentativeValue"], row["filterEffectRepresentative"],
          row["i08AllHitzonesValue"], row["allHitzonesSamplingEffect"]] for row in changes],
    )
    stage_table = table(
        ["Etapa", "Familia", "Unidades monstruo", "Victorias %", "Mediana pp", "p10 pp", "Máx pp"],
        [[row["stage"], row["family"], row["monsterCount"], row["winRatePct"],
          row["monsterWeightedMedianPP"], row["p10"], row["max"]] for row in stages],
    )
    element_table = table(
        ["Elemento", "Unidades monstruo", "Victorias %", "Mediana pp", "p10 pp", "Máx pp"],
        [[row["element"], row["monsterCount"], row["winRatePct"], row["monsterWeightedMedianPP"],
          row["p10"], row["max"]] for row in elements],
    )
    band_table = table(
        ["Perfil", "Banda", "Unidades monstruo", "Victorias %", "Mediana pp", "p10 pp", "p90 pp"],
        [[row["profile"], row["weaknessBand"], row["monsterCount"], row["winRatePct"], row["monsterWeightedMedianPP"],
          row["p10"], row["p90"]] for row in bands],
    )

    def direct_value(metric: str, column: str, level: str = "monster_weighted") -> str:
        row = next(row for row in direct if row["comparisonType"] == "package_metric"
                   and row["package"] == best_name and row["partition"] == "calibration"
                   and row["categoryScope"] == "A_B_selection" and row["analysisLevel"] == level
                   and row["metric"] == metric)
        return row[column]

    comparison_table = table(
        ["Métrica", "I07", "I08 representante", "I08 todas", "Δ filtro", "Δ ampliación"],
        [[label, direct_value(metric, "i07Value"), direct_value(metric, "i08RepresentativeValue"),
          direct_value(metric, "i08AllHitzonesValue"), direct_value(metric, "filterEffectRepresentative"),
          direct_value(metric, "allHitzonesSamplingEffect")]
         for metric, label in (("favorableScenarioRows", "Escenarios favorables"),
                               ("favorableWins", "Victorias elementales favorables"),
                               ("favorableLosses", "Derrotas elementales favorables"),
                               ("favorableLossRatePct", "Pérdidas favorables %"),
                               ("favorableMedianPP", "Mediana favorable pp"),
                               ("favorableP10PP", "p10 favorable pp"),
                               ("favorableExcessiveRatePct", "Excesos favorables %"),
                               ("profileMedianSpreadPP", "Dispersión perfiles pp"))],
    )
    losing = sorted((row for row in profiles if float(row["monstersWithMedianDefeatPct"] or 0) > 0),
                    key=lambda row: (-float(row["monstersWithMedianDefeatPct"]), row["profile"]))
    excessive = sorted((row for row in profiles if float(row["monstersWithAnyExcessiveAdvantagePct"] or 0) > 0),
                       key=lambda row: -float(row["monstersWithAnyExcessiveAdvantagePct"]))
    losing_text = ", ".join(f"{row['profile']} ({row['monstersWithMedianDefeatPct']}%)" for row in losing) or "ninguno"
    excessive_text = ", ".join(f"{row['profile']} ({row['monstersWithAnyExcessiveAdvantagePct']}%)" for row in excessive) or "ninguno"
    i07_median = float(direct_value("favorableMedianPP", "i07Value"))
    rep_median = float(direct_value("favorableMedianPP", "i08RepresentativeValue"))
    bias_answer = ("sí, el filtro subestimaba la ventaja elemental favorable en la mediana ponderada"
                   if rep_median > i07_median else
                   "no en la mediana ponderada favorable; el efecto aparece en otras métricas y debe leerse por perfil")
    return f"""# Recomendación final — Iteración 08

## Estado de cierre

**{status}**

Mejor compromiso de simulación: **{best_name}**. Score de calibración: **{best['objectiveScoreLowerBetter']}** (menor es mejor). Gates superados: **{yes(best['meetsSimulationGates'])}**. Fallos: {failed_text}.

Este estado no certifica MHGU Recomp y no autoriza implementar el mod.

## Respuestas directas

1. **¿El filtro anterior sesgaba los resultados?** {bias_answer}. La comparación usa la mediana de medianas por monstruo, no el conteo bruto de filas.
2. **¿Cuántas zonas adicionales se incorporaron?** {hitzone_counts['excludedShotLt45']} hitzones con Disparo <45; {hitzone_counts['excludedFavorableUniqueZones']} tienen al menos un elemento ≥15 y {hitzone_counts['monstersWithExcludedFavorable']} monstruos tenían una zona favorable excluida.
3. **¿Qué cambió en los perfiles?** Se muestran los {len(profiles)} perfiles por separado; no se compensa automáticamente ningún perfil débil.
4. **¿Qué paquete ofrece el mejor compromiso?** {best_name}, según el score multi-componente de calibración y la selección ponderada por monstruo. La recomendación I07 de no aceptar ningún paquete {'se mantiene' if status == 'NO_ACCEPTABLE_PACKAGE' else 'debe revisarse a la luz del nuevo estado'}.
5. **¿Qué paquete satisface los gates?** {', '.join(passing) if passing else 'ninguno'}.
6. **¿Qué perfiles continúan perdiendo?** {losing_text}.
7. **¿Qué perfiles tienen ventaja excesiva?** {excessive_text}.
8. **¿Raw sigue competitivo en neutral/resistente?** En {best_name}, el elemental gana {best['neutralElementalWinRatePct']}% de unidades monstruo neutrales y {best['resistantElementalWinRatePct']}% de resistentes; Raw gana {best['neutralRawWinRatePct']}% y {best['resistantRawWinRatePct']}%, respectivamente. Los empates son {best['neutralTieRatePct']}% y {best['resistantTieRatePct']}%, y no se atribuyen a Raw.
9. **¿Qué limitaciones siguen sin resolverse?** No hay mediciones Recomp; MVs, carga, distancia, críticos, coatings y Power Shot elemental siguen siendo supuestos; C no es causal; validation no es independiente; las recetas MHGU no están verificadas.
10. **¿Qué paso técnico debe seguir?** Medir casos controlados en MHGU Recomp y auditar el modelo antes de otra optimización o implementación. No elevar multiplicadores para corregir resultados simulados.

## Comparación de paquetes — muestra principal, calibración, ponderación por monstruo

{package_table}

`V03_BASELINE` es referencia y no compite como candidato. La jerarquía se decide por score y gates, no por porcentaje de victorias.

## I07 frente a I08 — {best_name}, A/B, calibración

{comparison_table}

Los escenarios coincidentes de REP y ALL tienen daño idéntico; ALL cubre además exactamente todos los escenarios publicados por I07. Por tanto, las diferencias agregadas proceden del muestreo de hitzones, no de cambios de población, modelo, armas o parámetros. El delta de la muestra representativa incluye el nuevo conjunto elegible y posibles cambios de zona representante; el delta de todas las hitzones añade la ampliación del muestreo.

## Cambios de mediana favorable por perfil

{change_table}

## Perfiles elementales — {best_name}, categoría A, favorable, muestra principal

{profile_table}

## Etapa × familia — {best_name}

{stage_table}

## Elementos — {best_name}

{element_table}

## Bandas de debilidad — {best_name}

{band_table}

En las tablas de etapa, elemento y banda, «unidades monstruo» cuenta unidades de ponderación perfil × monstruo × objetivo, con las dimensiones de cada tabla; no equivale al número de monstruos independientes. La tabla de perfiles sí usa un monstruo por perfil y objetivo.

## Lectura causal

Las tablas identifican resultados de simulación. Una pérdida puede deberse a bajo componente físico, baja contribución elemental, poca debilidad, perfil de disparo, estadísticas del arco o limitación del modelo; esas causas no se afirman sin evidencia adicional. La clasificación por hitzone permanece visible para localizar el fenómeno.
"""


def assumptions_report(manifest: dict[str, Any]) -> str:
    return f"""# Supuestos y limitaciones I08

## Reglas de escenario

- Población congelada: los 80 monstruos con escenarios publicados por I07; 72 y 105 excluidos.
- Split histórico I05 conservado; validation es exploratoria, no evidencia independiente.
- Estado A, nombre resuelto y no slot interno; sin filtro de Disparo.
- Favorable ≥15; neutral 5–14; resistente ≤4. Bandas: moderada 15–19, clara 20–29, muy alta ≥30.
- A principal: todas las hitzones elegibles, clasificadas para el elemento del arco.
- A secundario: una zona representante determinista por tipo, sin filtro; resultados separados.
- B: build común legal y vector completo idéntico; pocos monstruos independientes.
- C: builds prácticas guardadas; exploratoria y no causal.
- Todas las pruebas usan 60 disparos, quest 1,0, distancia 1,5, Power y recubrimiento auto.

## Ponderación

Dentro de paquete/partición/categoría/perfil/monstruo/objetivo se usa la mediana de las diferencias porcentuales. Después cada monstruo tiene un peso igual. La pérdida por monstruo se evalúa por su mediana; el exceso por monstruo se marca si cualquier zona supera la banda en más de 5 pp. También se publica la mediana excesiva cuando la banda es única. Las bandas mixtas se conservan y separan.

Las filas no son ensayos independientes: comparten monstruos, armas, hitzones y condiciones. Los perfiles repetidos sobre un monstruo tampoco son unidades independientes.

## Limitaciones decisivas

1. No hay mediciones ni pruebas manuales en MHGU Recomp.
2. El modelo, MVs, constantes de carga, distancia, críticos, coatings, Shot Up y Power Shot elemental no están validados contra el juego.
3. La partición I05 es exploratoria; no se usa para seleccionar parámetros y no es una validación independiente.
4. Las builds son legales según slots/runtime, pero recetas y talismanes MHGU siguen sin verificación.
5. Categoría C no aísla el arco y no se mezcla con A/B para selección.
6. La etapa por rareza no prueba desbloqueo ni progresión real.
7. Auto recubrimiento y capacidad modelada no miden inventario, consumo real, stamina, DPS, precisión ni tiempo.
8. La corrección amplía cobertura, pero no garantiza que cada hitzone represente una interacción práctica de quest.
9. Los 12 IDs del split sin escenarios publicados permanecen fuera; no se incorporan nuevos monstruos.
10. Ningún resultado autoriza implementar el mod, cambiar el juego o afirmar que una configuración es definitiva.
"""


def continuity_report(manifest: dict[str, Any]) -> str:
    return f"""# Continuidad de ejecución I08

## Estado

Iteración 08 preparada localmente en `iteration-08-correccion-hitzones`, sin commit, push, merge, PR ni implementación del mod. I07 permanece intacto.

## Orden de ejecución

```bash
python analysis/v03-audit/iteration-08/scripts/simulate_iteration_08.py --mode prepare --sample all_eligible_hitzones
python analysis/v03-audit/iteration-08/scripts/simulate_iteration_08.py --mode prepare --sample representative_no_shot_filter
python analysis/v03-audit/iteration-08/scripts/simulate_iteration_08.py --mode pair --sample all_eligible_hitzones --pair P01
python analysis/v03-audit/iteration-08/scripts/simulate_iteration_08.py --mode pair --sample representative_no_shot_filter --pair P01
python analysis/v03-audit/iteration-08/scripts/simulate_iteration_08.py --mode merge --sample all_eligible_hitzones
python analysis/v03-audit/iteration-08/scripts/simulate_iteration_08.py --mode merge --sample representative_no_shot_filter
python analysis/v03-audit/iteration-08/scripts/simulate_iteration_08.py --mode aggregate
python analysis/v03-audit/iteration-08/scripts/simulate_iteration_08.py --mode verify-pair --sample all_eligible_hitzones --pair P01
python analysis/v03-audit/iteration-08/scripts/simulate_iteration_08.py --mode verify-pair --sample representative_no_shot_filter --pair P01
python analysis/v03-audit/iteration-08/scripts/simulate_iteration_08.py --mode check
python analysis/v03-audit/iteration-08/scripts/generate_i08_reports.py
python analysis/v03-audit/iteration-08/scripts/verify_i08_manifest.py --write
python analysis/v03-audit/iteration-08/scripts/verify_i08_manifest.py --check
python -m unittest discover -s analysis/v03-audit/iteration-08/tests -p test_iteration_08.py -v
```

## Archivos grandes

`RESULTADOS_SIMULACION_I08.csv` y `RESULTADOS_REPRESENTATIVOS_I08.csv` superan el límite de 100 MB por archivo de GitHub y se publican con Git LFS. Después de clonar, ejecutar `git lfs pull` para recuperar su contenido completo; los hashes del manifiesto corresponden al CSV completo, no al puntero LFS.

Los shards por pareja permiten reanudar cálculos largos. El manifiesto de shards conserva hashes; los CSV de shard son intermedios y no son necesarios para leer los resultados fusionados.

## Resultado

Estado: `{manifest['status']}`. Mejor paquete: `{manifest['bestSimulationPackage']}`. Escenarios: {manifest['scenarioCountsBySample']['all_eligible_hitzones']} principales y {manifest['scenarioCountsBySample']['representative_no_shot_filter']} representativos. Resultados: {manifest['resultCountsBySample']['all_eligible_hitzones']} y {manifest['resultCountsBySample']['representative_no_shot_filter']}.

## Siguiente paso

Revisar los entregables y obtener evidencia Recomp controlada. Cualquier commit, push, PR, fusión o implementación requiere autorización posterior del usuario.
"""


def main() -> None:
    manifest = json.loads((ROOT / "RUN_MANIFEST_I08.json").read_text(encoding="utf-8"))
    audit = json.loads((ROOT / "AUDITORIA_ELEGIBILIDAD_HITZONES_I08.json").read_text(encoding="utf-8"))
    reports = {
        "AUDITORIA_I07.md": audit_report(manifest, audit),
        "CORRECCION_HITZONES_I08.md": correction_report(manifest, audit),
        "MODELO_Y_CONDICIONES_I08.md": model_report(manifest),
        "RECOMENDACION_FINAL.md": recommendation_report(manifest),
        "SUPUESTOS_Y_LIMITACIONES_I08.md": assumptions_report(manifest),
        "CONTINUIDAD_EJECUCION.md": continuity_report(manifest),
    }
    for name, content in reports.items():
        (ROOT / name).write_text(content, encoding="utf-8")
    print(f"I08: {len(reports)} informes generados.")


if __name__ == "__main__":
    main()
