from __future__ import annotations

import argparse
import csv
import json
import sys
import tempfile
from collections import defaultdict
from pathlib import Path
from statistics import mean

I07 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(I07 / "scripts"))
import i07_common as common

REPORTS = (
    "AUDITORIA_I06.md", "MODELO_SIMULACION_I07.md", "SUPUESTOS_Y_LIMITACIONES_I07.md",
    "RECOMENDACION_FINAL.md", "CONTINUIDAD_EJECUCION.md",
)


def read_csv(name: str) -> list[dict[str, str]]:
    with (I07 / name).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def fmt(value: object, digits: int = 2) -> str:
    if value is None or value == "":
        return "—"
    if isinstance(value, bool):
        return "sí" if value else "no"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return f"{value:.{digits}f}"
    return str(value).replace("|", "\\|")


def table(headers: list[str], rows: list[list[object]]) -> str:
    output = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    output.extend("| " + " | ".join(fmt(value) for value in row) + " |" for row in rows)
    return "\n".join(output)


def audit_report(manifest: dict) -> str:
    hashes = manifest["inputHashes"]
    model_hash = hashes[common.repo_path(common.MODEL_V5)]
    parameter_hash = hashes[common.repo_path(common.I05_PARAMETERS)]
    return f"""# Auditoría rápida de I06 — Iteración 07

## Alcance

I07 parte de `iteration-06-recomp-validation` en `5a98c39cb41c08980317a3d54589da1ad7b83ebd` y trabaja en `iteration-07-simulacion-balance`. El árbol de entrada estaba limpio. No se modifican `main`, I03–I06, MHGU Recomp ni las bases locales.

## Comprobaciones

- `audit_iteration_05_i06.py --check`: auditoría I05 conforme.
- `generate_i06_templates.py --check`: 18 artefactos I06 reproducibles.
- Pruebas I06: 10/10; regresión I05: 22/22.
- I06 conserva 55 casos Recomp `not_tested`, 29 comparaciones por categoría sin ejecutar, 0/29 builds equivalentes y 0 recetas MHGU verificadas.
- La rama publicada I06 y el HEAD local coincidían en `5a98c39`.

## Reutilización

Se reutilizan las 29 parejas guardadas, las 735 curvas, la matriz de 60 celdas, los parámetros etapa/familia, el split I05, la población I04, las hitzones canónicas y el modelo v5. No se repite la reconstrucción ni la calibración exhaustiva I05.

## Discrepancias registradas

1. `CONTINUIDAD_EJECUCION.md` de I06 dice que no se había hecho commit/push de I06. Ese texto es histórico: la publicación autorizada posteriormente produjo el commit `5a98c39`.
2. I06 recomienda no abrir otra ronda de balance hasta obtener evidencia Recomp. La orden explícita de I07 autoriza una simulación exploratoria, no revierte ese bloqueo de implementación ni valida el modelo.
3. El modelo v5 vigente tiene SHA-256 `{model_hash}`, coincidente con la predeclaración I06. El hash histórico `375df83f...` incrustado en I05 no coincide con el archivo vigente.
4. `PARAMETROS_ETAPA_FAMILIA.json` tiene SHA-256 actual `{parameter_hash}`. I07 registra este valor real en lugar de asumir el hash histórico del documento.

## Decisión de alcance

La ausencia de mediciones Recomp, builds equivalentes demostradas y progresión verificada impide aprobar o implementar el balance. I07 solo compara candidatos dentro del mismo modelo y conserva esa limitación en todos los resultados.
"""


def model_report(manifest: dict) -> str:
    return f"""# Modelo de simulación I07

## Identidad

- Modelo: `iteration-05/scripts/damage_model_v5.py`, extensión de v4.
- SHA-256: `{manifest['modelSha256']}`.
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
"""


def assumptions_report(manifest: dict) -> str:
    return f"""# Supuestos y limitaciones I07

## Reglas de escenario

- Población: unión I04/I05, 94 monstruos; se excluyen por completo 72 y 105.
- Estado de hitzone: A, zona resuelta, no slot interno, `disparo >= 45`.
- Favorable: elemento ≥15; neutral: 5–14; resistente: ≤4. Es una regla de análisis I07, no una etiqueta del juego.
- Categoría A: misma build vacía, sin habilidades, y una zona representante determinista por monstruo/tipo:
  - favorable: mayor elemento, luego mayor `disparo`;
  - neutral: distancia a 10, luego mayor `disparo`;
  - resistente: menor elemento, luego mayor `disparo`.
- Categoría B: una build práctica completa, legal y con vector idéntico en ambos arcos. Se prueba primero la build elemental y después la Raw. No se busca una build nueva.
- Categoría C: builds prácticas guardadas; no es evidencia causal del arma.
- Todas usan 60 disparos, quest 1,0, distancia 1,5, estado A, secuencia Power y recubrimiento auto por arma.
- A cubre matchups transversales para análisis de sensibilidad del arma; no afirma que esa progresión esté disponible en cada quest.

## Dependencia

Cada fila es una condición de simulación, no un ensayo independiente. `independentUnitId` y `dependencyGroupId` son el monstruo. También se registran grupos de pareja/arma e hitzone. Como máximo hay {manifest['scenarioCounts']['independentMonsterCount']} unidades monstruo, no {manifest['scenarioCount']} observaciones independientes.

## Selección y optimización

Se prueban cuatro configuraciones: referencia BASELINE previa y tres candidatos acotados A/B/C. B es I05 seleccionado; A resta 0,10 Raw/elemento por celda; C suma 0,10, con límites explícitos. No hay búsqueda exhaustiva ni aleatoriedad.

El objetivo usa solo calibración I05 y categorías A/B. Penaliza pérdidas favorables, ventajas > banda+5 pp, valores bajo banda, victorias elementales neutrales/resistentes, dispersión entre perfiles/etapas y concentración de victorias en un monstruo. C no entra en el objetivo porque no aísla el arma.

Gates de simulación: pérdidas favorables ≤5%, excesos ≤5%, Raw gana ≥50% en neutral/resistente, dispersión de medianas ≤20 pp, ningún monstruo aporta >25% de victorias, 15 perfiles y 10 celdas activas. Superarlos no equivale a aprobar el balance.

## Limitaciones decisivas

1. No hay mediciones Recomp ni pruebas manuales.
2. Los MVs, constantes de carga, distancia, críticos y recubrimientos siguen siendo supuestos del modelo.
3. La partición de validación I05 se usa solo como exploración; no es evidencia independiente y no se utiliza para elegir parámetros.
4. Las builds comunes son legales según slots/runtime, pero las recetas MHGU y talismanes siguen sin verificación.
5. Solo 80 monstruos aportan escenarios ejecutables; las combinaciones ausentes quedan en `DISPONIBILIDAD_ESCENARIOS_I07.csv`. Las celdas `G_regular_proxy/Pierce` y `Desviante_rareza_11/Spread` permanecen `unavailable_no_elemental_bow_in_proxy`.
6. A usa una zona representante por tipo; B/C usan todas las zonas elegibles de sus cinco monstruos guardados.
7. Las 29 parejas originales no son equivalentes. B construye una comparación común solo con builds ya guardadas; C permanece no causal.
8. La etapa por rareza no prueba desbloqueo ni progresión real.
9. Auto recubrimiento y capacidad modelada no miden inventario, consumo real, stamina, DPS, precisión ni tiempo.
10. Ningún resultado autoriza implementar el mod, cambiar el juego o afirmar que una configuración es definitiva.
"""


def recommendation_report(manifest: dict) -> str:
    packages = read_csv("COMPARACION_PAQUETES_I07.csv")
    results = read_csv("RESULTADOS_SIMULACION_I07.csv")
    sensitivity = read_csv("SENSIBILIDAD_PARAMETROS_I07.csv")
    best_name = manifest["bestSimulationPackage"]
    best_cal = next(row for row in packages if row["package"] == best_name and row["partition"] == "calibration")
    best_exp = next(row for row in packages if row["package"] == best_name and row["partition"] == "validation_exploratory")
    candidate_cal = [row for row in packages if row["partition"] == "calibration" and row["package"] != "V03_BASELINE"]
    passing = [row for row in candidate_cal if row["meetsSimulationGates"] == "True"]
    if not passing:
        status = "NO_ACCEPTABLE_PACKAGE"
    elif best_exp["meetsSimulationGates"] == "True":
        status = "EXPERIMENTAL_CANDIDATE"
    else:
        status = "REVIEW"

    package_table = table(
        ["Paquete", "Score", "Pérdidas fav %", "Excesos %", "Mediana fav pp", "p10 fav pp", "Neutral elemental gana %", "Resistente elemental gana %", "Gates"],
        [[row["package"], row["objectiveScoreLowerBetter"], row["favorableLossRatePct"],
          row["favorableExcessiveRatePct"], row["favorable_median"], row["favorable_p10"],
          row["neutralElementalWinRatePct"], row["resistantElementalWinRatePct"],
          "sí" if row["meetsSimulationGates"] == "True" else "no"] for row in candidate_cal],
    )

    candidate_distribution_table = table(
        ["Paquete", "Filas fav", "Victorias", "Derrotas", "Victorias %", "Media pp", "Mediana pp", "p10 pp", "Mín pp", "Máx pp"],
        [[row["package"], row["favorable_rows"], row["favorable_wins"], row["favorable_losses"],
          row["favorable_winRatePct"], row["favorable_mean"], row["favorable_median"], row["favorable_p10"],
          row["favorable_min"], row["favorable_max"]] for row in candidate_cal],
    )

    best_rows = [row for row in results if row["package"] == best_name and row["i05Partition"] == "calibration"
                 and row["category"] in {"A", "B"}]
    favorable = [row for row in best_rows if row["targetType"] == "favorable"]
    profiles: dict[str, list[dict]] = defaultdict(list)
    families: dict[str, list[dict]] = defaultdict(list)
    elements: dict[str, list[dict]] = defaultdict(list)
    stages: dict[str, list[dict]] = defaultdict(list)
    bands: dict[str, list[dict]] = defaultdict(list)
    for row in favorable:
        profiles[row["profile"]].append(row)
        families[row["family"]].append(row)
        elements[row["element"]].append(row)
        stages[row["stage"]].append(row)
        bands[row["weaknessBand"]].append(row)
    losing = sorted(((name, len(rows), sum(row["elementalWin"] == "False" for row in rows),
                      common.summary([float(row["elementVsRawPct"]) for row in rows]))
                     for name, rows in profiles.items()), key=lambda item: (-item[2], item[3]["median"]))
    excessive_profiles = sorted(((name, sum(row["excessiveAdvantage"] == "True" for row in rows),
                                  common.summary([float(row["elementVsRawPct"]) for row in rows]))
                                 for name, rows in profiles.items()), key=lambda item: (-item[1], -item[2]["max"]))
    family_table = table(["Familia", "Filas fav", "Victorias %", "Mediana pp", "p10 pp", "Máx pp"],
                         [[name, len(rows), common.summary([float(r["elementVsRawPct"]) for r in rows])["winRatePct"],
                           common.summary([float(r["elementVsRawPct"]) for r in rows])["median"],
                           common.summary([float(r["elementVsRawPct"]) for r in rows])["p10"],
                           common.summary([float(r["elementVsRawPct"]) for r in rows])["max"]]
                          for name, rows in sorted(families.items())])
    element_table = table(["Elemento", "Filas fav", "Victorias %", "Mediana pp", "p10 pp"],
                          [[name, len(rows), common.summary([float(r["elementVsRawPct"]) for r in rows])["winRatePct"],
                            common.summary([float(r["elementVsRawPct"]) for r in rows])["median"],
                            common.summary([float(r["elementVsRawPct"]) for r in rows])["p10"]]
                           for name, rows in sorted(elements.items())])
    stage_table = table(["Etapa", "Filas fav", "Victorias %", "Mediana pp", "p10 pp"],
                        [[name, len(rows), common.summary([float(r["elementVsRawPct"]) for r in rows])["winRatePct"],
                          common.summary([float(r["elementVsRawPct"]) for r in rows])["median"],
                          common.summary([float(r["elementVsRawPct"]) for r in rows])["p10"]]
                         for name, rows in sorted(stages.items())])
    band_table = table(["Banda de debilidad", "Filas fav", "Victorias %", "Mediana pp", "p10 pp", "Mín pp", "Máx pp"],
                       [[name, len(rows), common.summary([float(r["elementVsRawPct"]) for r in rows])["winRatePct"],
                         common.summary([float(r["elementVsRawPct"]) for r in rows])["median"],
                         common.summary([float(r["elementVsRawPct"]) for r in rows])["p10"],
                         common.summary([float(r["elementVsRawPct"]) for r in rows])["min"],
                         common.summary([float(r["elementVsRawPct"]) for r in rows])["max"]]
                        for name, rows in sorted(bands.items())])
    worst_losses = sorted((row for row in favorable if row["elementalWin"] == "False"),
                          key=lambda row: float(row["elementVsRawPct"]))[:10]
    worst_losses_table = table(
        ["Escenario", "Categoría", "Perfil", "Monstruo", "Hitzone", "Carga", "Δ pp"],
        [[row["scenarioId"], row["category"], row["profile"], row["monsterName"],
          f"{row['part']} ({row['hitzoneId']})", row["charge"], row["elementVsRawPct"]]
         for row in worst_losses],
    )
    sensitivity_agg = [row for row in sensitivity if row["categoryScope"] == "ALL" and row["targetScope"] == "all"]
    sensitivity_agg.sort(key=lambda row: -float(row["maxAbsoluteRowDeltaPP"]))
    sensitivity_table = table(["Variación", "Δ media pp", "Δ máximo absoluto pp", "Victorias % base", "Victorias % variante"],
                              [[row["variant"], row["meanDeltaPP"], row["maxAbsoluteRowDeltaPP"],
                                row["baselineWinRatePct"], row["variantWinRatePct"]] for row in sensitivity_agg[:8]])
    top_sensitivity = ", ".join(f"`{row['variant']}`" for row in sensitivity_agg[:3])
    losing_text = ", ".join(f"{name} ({losses} pérdidas)" for name, _, losses, _ in losing if losses) or "ninguno"
    excessive_text = ", ".join(f"{name} ({count})" for name, count, _ in excessive_profiles if count) or "ninguno"
    failed_values = json.loads(best_cal["failedGates"]) if best_cal["failedGates"] else []
    failed = ", ".join(value.replace("_", " ") for value in failed_values) if failed_values else "ninguno"
    return f"""# Recomendación final — Iteración 07

## Estado de cierre

**{status}**

Mejor compromiso de simulación: **{best_name}**. Score de calibración: **{best_cal['objectiveScoreLowerBetter']}** (menor es mejor). Gates de calibración: **{'superados' if best_cal['meetsSimulationGates'] == 'True' else 'no superados'}**. Fallos: {failed}.

Este estado no confirma el balance en MHGU Recomp y no autoriza implementar el mod.

## Comparación de candidatos

{package_table}

Distribución favorable completa por candidato:

{candidate_distribution_table}

La referencia `V03_BASELINE` se conserva en todos los CSV; no compite como candidato I07. La validación I05 es exploratoria, no independiente: para {best_name}, pérdidas favorables {best_exp['favorableLossRatePct']}% y mediana {best_exp['favorable_median']} pp.

## 1. Qué paquete ofrece el mejor compromiso

{best_name}. Se elige por el objetivo multi-componente de calibración, no por la media global. Si no supera los gates, la recomendación es no aceptar ninguno, aunque sea el menos malo.

## 2. Qué familias y elementos mejoran

{family_table}

{element_table}

{stage_table}

Desglose por banda de debilidad:

{band_table}

En {best_name}, la mediana moderada de {common.summary([float(r['elementVsRawPct']) for r in bands['moderada']])['median']:.2f} pp cae dentro de +5–+12%, pero las medianas clara ({common.summary([float(r['elementVsRawPct']) for r in bands['clara']])['median']:.2f} pp) y muy alta ({common.summary([float(r['elementVsRawPct']) for r in bands['muy_alta']])['median']:.2f} pp) superan ampliamente sus bandas. El p10 moderado de {common.summary([float(r['elementVsRawPct']) for r in bands['moderada']])['p10']:.2f} pp confirma que una mediana positiva no elimina las derrotas.

La dispersión de medianas por etapa es {best_cal['stageMedianSpreadPP']} pp y por perfil {best_cal['profileMedianSpreadPP']} pp. La etapa supera su gate, pero la inconsistencia entre perfiles lo incumple.

Estas cifras comparan el arco elemental frente a Raw en categorías A/B; no separan artificialmente la contribución de builds prácticas C.

## 3. Qué perfiles continúan perdiendo

{losing_text}. El detalle por etapa, perfil, monstruo e hitzone está en los resúmenes y `RESULTADOS_SIMULACION_I07.csv`.

Las diez derrotas favorables más adversas de {best_name} en calibración son:

{worst_losses_table}

## 4. Dónde se producen ventajas excesivas

{excessive_text}. Un exceso significa superar la banda superior en más de 5 pp.

## 5. Qué supuestos influyen más

{sensitivity_table}

Las variaciones de mayor impacto absoluto por fila son {top_sensitivity}. No implican que esos parámetros deban cambiarse; señalan dónde el modelo es más incierto.

Las sensibilidades se ejecutan sobre objetivos guardados, C3, calibración y categorías B/C. Son diagnóstico del modelo, no aprobación de MVs, cargas, recubrimientos o habilidades.

## 6. Parámetros recomendados para continuar

- Conservar la protección Raw y la identidad etapa/familia.
- Conservar como referencia el candidato B completo; no tomar solo su media.
- Mantener A/C como límites de sensibilidad, no como implementación.
- No modificar `rawFactor`, recubrimientos, Power Shot ni Shot Up sin evidencia independiente: son los supuestos con mayor impacto observado.
- Si se autoriza otra optimización, ajustar `rawFactor`/`elementOffset` por celda y reevaluar con los mismos gates; no buscar una media global positiva.
- No modificar MVs, habilidades, cargas, C4 o recubrimientos sin fundamento y verificación independiente.
- Si se abre otra iteración, corregir primero los supuestos con mayor impacto y repetir una evaluación prospectiva una sola vez.

## 7. Por qué no es definitivo

No hay mediciones Recomp, recetas MHGU verificadas, validación favorable inédita ni optimización de builds tras cambios de ranuras. Los MVs y varias constantes son supuestos. Las filas comparten monstruos y armas. La etapa por rareza es un proxy. La categoría C no es causal. Estas limitaciones impiden aprobar o implementar el balance.
"""


def continuity_report() -> str:
    return """# Continuidad de ejecución — Iteración 07

## Estado

I07 es una simulación local reproducible. No hay commit, push, merge, PR ni implementación autorizados. No se han ejecutado pruebas manuales ni modificado Recomp, `main`, I03–I06 o bases de datos.

## Regeneración

Desde la raíz del repositorio:

```bash
python analysis/v03-audit/iteration-07/scripts/simulate_iteration_07.py
# Opcional, para regenerar resúmenes, sensibilidades y manifiesto desde RESULTADOS_SIMULACION_I07.csv:
python analysis/v03-audit/iteration-07/scripts/simulate_iteration_07.py --aggregate-only
python analysis/v03-audit/iteration-07/scripts/generate_i07_reports.py
python analysis/v03-audit/iteration-07/scripts/verify_i07_manifest.py --write
python analysis/v03-audit/iteration-07/scripts/simulate_iteration_07.py --check
python analysis/v03-audit/iteration-07/scripts/generate_i07_reports.py --check
python analysis/v03-audit/iteration-07/scripts/verify_i07_manifest.py --check
python -m unittest discover -s analysis/v03-audit/iteration-07/tests -p 'test_*.py' -v
```

## Orden de lectura

1. `RECOMENDACION_FINAL.md`.
2. `COMPARACION_PAQUETES_I07.csv`.
3. `RESUMEN_POR_ETAPA_FAMILIA_I07.csv`, `RESUMEN_POR_PERFIL_I07.csv` y `COMPARACIONES_RAW_ELEMENTAL_I07.csv`.
4. `SENSIBILIDAD_PARAMETROS_I07.csv`.
5. `SUPUESTOS_Y_LIMITACIONES_I07.md` y `MODELO_SIMULACION_I07.md`.

## Siguiente decisión

No implementar automáticamente el candidato. Primero obtener evidencia Recomp por componente, verificar progresión/recetas y construir o validar builds equivalentes. Cualquier nueva selección debe congelar parámetros y usar una evaluación prospectiva una única vez; 72/105 siguen excluidos de I07.
"""


def generate(output_dir: Path) -> None:
    manifest = json.loads((I07 / "RUN_MANIFEST_I07.json").read_text(encoding="utf-8"))
    documents = {
        "AUDITORIA_I06.md": audit_report(manifest),
        "MODELO_SIMULACION_I07.md": model_report(manifest),
        "SUPUESTOS_Y_LIMITACIONES_I07.md": assumptions_report(manifest),
        "RECOMENDACION_FINAL.md": recommendation_report(manifest),
        "CONTINUIDAD_EJECUCION.md": continuity_report(),
    }
    for name, content in documents.items():
        path = output_dir / name
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(path.suffix + ".tmp")
        temporary.write_text(content.rstrip() + "\n", encoding="utf-8")
        temporary.replace(path)


def check() -> None:
    with tempfile.TemporaryDirectory(prefix="i07-reports-") as temporary:
        output_dir = Path(temporary)
        generate(output_dir)
        for name in REPORTS:
            if common.sha256_file(output_dir / name) != common.sha256_file(I07 / name):
                raise RuntimeError(f"Informe no reproducible: {name}")
    print("I07 reproducibles: 5 informes verificados.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Genera los informes reproducibles de Iteración 07.")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--output-dir", type=Path, default=I07)
    args = parser.parse_args()
    if args.check:
        check()
    else:
        generate(args.output_dir.resolve())
        print("I07: 5 informes generados.")


if __name__ == "__main__":
    main()
