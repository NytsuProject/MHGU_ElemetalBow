from __future__ import annotations

import argparse
import copy
import csv
import json
import tempfile
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

import i07_common as common


NUMERIC_OUTPUTS = (
    "ESCENARIOS_SIMULACION_I07.csv",
    "DISPONIBILIDAD_ESCENARIOS_I07.csv",
    "RESULTADOS_SIMULACION_I07.csv",
    "RESUMEN_POR_ETAPA_FAMILIA_I07.csv",
    "RESUMEN_POR_ELEMENTO_I07.csv",
    "RESUMEN_POR_PERFIL_I07.csv",
    "RESUMEN_POR_MONSTRUO_I07.csv",
    "RESUMEN_POR_HITZONE_I07.csv",
    "RESUMEN_POR_CARGA_I07.csv",
    "COMPARACIONES_RAW_ELEMENTAL_I07.csv",
    "SENSIBILIDAD_PARAMETROS_I07.csv",
    "COMPARACION_PAQUETES_I07.csv",
    "PARAMETROS_CANDIDATO_A_I07.json",
    "PARAMETROS_CANDIDATO_B_I07.json",
    "PARAMETROS_CANDIDATO_C_I07.json",
    "RUN_MANIFEST_I07.json",
)


def builds_for_scenario(scenario: dict[str, Any], context: dict[str, Any], common_cache: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    pair = context["pairs"][int(scenario["pairId"][1:]) - 1]
    if scenario["category"] == "A":
        return common.empty_build(pair["elementalWeaponId"]), common.empty_build(pair["rawWeaponId"])
    if scenario["category"] == "C":
        return pair["elementalBuild"], pair["rawBuild"]
    if scenario["pairId"] not in common_cache:
        common_cache[scenario["pairId"]] = common.common_build(pair, context["catalogs"])
    shared = common_cache[scenario["pairId"]]
    if shared is None:
        raise RuntimeError(f"La categoría B no tiene build común para {scenario['pairId']}")
    source, _ = shared
    return source, source


def simulate_cached(scenario: dict[str, Any], elemental_build: dict[str, Any], raw_build: dict[str, Any],
                    config: dict[str, Any], context: dict[str, Any],
                    raw_cache: dict[str, dict[str, Any]]) -> tuple[dict[str, Any], dict[str, Any]]:
    elemental_request = common.request_for(elemental_build, scenario["monsterId"], scenario["hitzoneId"], scenario["charge"],
                                           scenario["elementalWeaponLevelId"])
    elemental = common.dm.simulate(elemental_request, context["catalogs"], config)
    if scenario["scenarioId"] not in raw_cache:
        raw_request = common.request_for(raw_build, scenario["monsterId"], scenario["hitzoneId"], scenario["charge"],
                                         scenario["rawWeaponLevelId"])
        raw = common.dm.simulate(raw_request, context["catalogs"], config)
        raw_cache[scenario["scenarioId"]] = {
            "rebalance": raw["rebalance"], "build": raw["build"], "warnings": raw["warnings"],
            "model": raw["model"],
        }
    return elemental, raw_cache[scenario["scenarioId"]]


def write_charge_summary(results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: dict[tuple[Any, ...], list[dict[str, Any]]] = defaultdict(list)
    for row in results:
        for charge in range(1, 5):
            elemental = row["elementalDamageByCharge"].get(str(charge), {"physical": 0.0, "element": 0.0, "total": 0.0})
            raw = row["rawDamageByCharge"].get(str(charge), {"physical": 0.0, "element": 0.0, "total": 0.0})
            if raw["total"] == 0:
                continue
            item = dict(row)
            item["charge"] = charge
            item["elementalPhysical60"] = elemental["physical"]
            item["elementalElement60"] = elemental["element"]
            item["elementalTotal60"] = elemental["total"]
            item["rawPhysical60"] = raw["physical"]
            item["rawElement60"] = raw["element"]
            item["rawTotal60"] = raw["total"]
            item["elementVsRawPct"] = common.pct(elemental["total"], raw["total"])
            item["elementalWin"] = elemental["total"] > raw["total"]
            groups[(row["package"], row["i05Partition"], row["category"], row["stage"],
                    row["family"], row["element"], row["targetType"], charge)].append(item)
    rows = []
    for key, group in sorted(groups.items(), key=lambda item: tuple(str(value) for value in item[0])):
        values = [float(row["elementVsRawPct"]) for row in group]
        item = dict(zip(("package", "i05Partition", "category", "stage", "family", "element", "targetType", "charge"), key))
        item.update(common.summary(values))
        item["independentMonsterCount"] = len({row["monsterId"] for row in group})
        rows.append(item)
    return rows


def comparison_rows(results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: dict[tuple[Any, ...], list[dict[str, Any]]] = defaultdict(list)
    for row in results:
        groups[(row["package"], row["i05Partition"], row["category"], row["targetType"])].append(row)
    rows = []
    for key, group in sorted(groups.items(), key=lambda item: tuple(str(value) for value in item[0])):
        values = [float(row["elementVsRawPct"]) for row in group]
        elemental_total = sum(float(row["elementalTotal60"]) for row in group)
        raw_total = sum(float(row["rawTotal60"]) for row in group)
        item = dict(zip(("package", "i05Partition", "category", "targetType"), key))
        item.update(common.summary(values))
        item.update({
            "elementalPhysical60": round(sum(float(row["elementalPhysical60"]) for row in group), 3),
            "elementalElement60": round(sum(float(row["elementalElement60"]) for row in group), 3),
            "elementalTotal60": round(elemental_total, 3),
            "rawPhysical60": round(sum(float(row["rawPhysical60"]) for row in group), 3),
            "rawElement60": round(sum(float(row["rawElement60"]) for row in group), 3),
            "rawTotal60": round(raw_total, 3),
            "aggregateElementVsRawPct": common.pct(elemental_total, raw_total),
            "independentMonsterCount": len({row["monsterId"] for row in group}),
            "dependencyWarning": "rows_are_not_independent_monster_is_the_unit",
        })
        rows.append(item)
    return rows


def sensitivity_rows(results: list[dict[str, Any]], scenarios: list[dict[str, Any]],
                     context: dict[str, Any], packages: dict[str, dict[str, Any]],
                     model_hash: str, data_hashes: dict[str, str],
                     raw_cache: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    by_id = {row["scenarioId"]: row for row in scenarios}
    selected = [row for row in scenarios if row["category"] in {"B", "C"} and row["charge"] == 3
                and row["i05Partition"] == "calibration"]
    base_rows = [row for row in results if row["package"] == "BALANCE_B_MODERATE"
                 and row["scenarioId"] in {item["scenarioId"] for item in selected}]
    variants = common.sensitivity_variants(packages["BALANCE_B_MODERATE"])
    output = []
    common_cache: dict[str, Any] = {}
    for name, config in variants.items():
        variant_results = []
        for scenario in selected:
            elemental_build, raw_build = builds_for_scenario(scenario, context, common_cache)
            elemental, raw = simulate_cached(scenario, elemental_build, raw_build, config, context, raw_cache)
            variant_results.append(common.result_row(scenario, name, config, elemental, raw, model_hash, data_hashes))
        for category in ("ALL", "B", "C"):
            base = [row for row in base_rows if category == "ALL" or row["category"] == category]
            variant = [row for row in variant_results if category == "ALL" or row["category"] == category]
            for target in ("favorable", "neutral", "resistant", "all"):
                base_target = [row for row in base if target == "all" or row["targetType"] == target]
                variant_target = [row for row in variant if target == "all" or row["targetType"] == target]
                if not base_target or not variant_target:
                    continue
                base_values = [float(row["elementVsRawPct"]) for row in base_target]
                variant_values = [float(row["elementVsRawPct"]) for row in variant_target]
                base_stats = common.summary(base_values)
                variant_stats = common.summary(variant_values)
                output.append({
                    "variant": name, "categoryScope": category, "targetScope": target,
                    "scope": "saved_progression_targets_C3_calibration_B_and_C",
                    "changedParameter": name, "oneParameterAtATime": True,
                    "rows": len(variant_values), "independentMonsterCount": len({row["monsterId"] for row in variant_target}),
                    "baselineMeanPP": base_stats["mean"], "variantMeanPP": variant_stats["mean"],
                    "meanDeltaPP": round(variant_stats["mean"] - base_stats["mean"], 4),
                    "baselineMedianPP": base_stats["median"], "variantMedianPP": variant_stats["median"],
                    "baselineP10PP": base_stats["p10"], "variantP10PP": variant_stats["p10"],
                    "baselineWinRatePct": base_stats["winRatePct"], "variantWinRatePct": variant_stats["winRatePct"],
                    "maxAbsoluteRowDeltaPP": round(max(abs(a - b) for a, b in zip(base_values, variant_values)), 4),
                    "favorableLosses": variant_stats["losses"] if target == "favorable" else None,
                    "evidenceStatus": "simulation_sensitivity_not_mechanics_approval",
                })
        print(f"Sensibilidad completada: {name}", flush=True)
    return output


def package_comparison_rows(results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows = []
    for package in common.PACKAGE_ORDER:
        for partition in ("calibration", "validation_exploratory"):
            metrics = common.package_metrics(results, package, partition)
            flat = {key: value for key, value in metrics.items() if key not in {"gates", "favorable", "neutral", "resistant"}}
            flat["gates"] = metrics["gates"]
            for target in ("favorable", "neutral", "resistant"):
                for key, value in metrics[target].items():
                    flat[f"{target}_{key}"] = value
            category_c = [row for row in results if row["package"] == package and row["i05Partition"] == partition
                          and row["category"] == "C"]
            c_stats = common.summary([float(row["elementVsRawPct"]) for row in category_c])
            flat["practicalC_meanPP"] = c_stats["mean"]
            flat["practicalC_winRatePct"] = c_stats["winRatePct"]
            flat["practicalC_rows"] = c_stats["rows"]
            flat["selectionUse"] = "candidate_selection" if partition == "calibration" else "exploratory_not_independent"
            rows.append(flat)
    return rows


def build_manifest(output_dir: Path, hashes: dict[str, str], model_hash: str,
                   scenarios: list[dict[str, Any]], unavailable: list[dict[str, Any]],
                   results: list[dict[str, Any]]) -> dict[str, Any]:
    package_metrics = [common.package_metrics(results, package, "calibration") for package in common.PACKAGE_ORDER]
    eligible = [item for item in package_metrics if item["package"] != "V03_BASELINE" and item["meetsSimulationGates"]]
    candidates = [item for item in package_metrics if item["package"] != "V03_BASELINE"]
    best = min(eligible or candidates, key=lambda item: item["objectiveScoreLowerBetter"])
    return {
        "schemaVersion": 1, "iteration": "07", "status": "simulation_only_not_recomp_measurement",
        "branchExpected": "iteration-07-simulacion-balance", "baseCommitExpected": "5a98c39cb41c08980317a3d54589da1ad7b83ebd",
        "seed": "not_applicable_deterministic", "randomness": "none",
        "modelSha256": model_hash, "inputHashes": hashes,
        "scenarioCount": len(scenarios), "resultCount": len(results),
        "scenarioCounts": {
            "byCategory": {category: sum(row["category"] == category for row in scenarios) for category in ("A", "B", "C")},
            "byTarget": {target: sum(row["targetType"] == target for row in scenarios) for target in ("favorable", "neutral", "resistant")},
            "byPartition": {partition: sum(row["i05Partition"] == partition for row in scenarios) for partition in ("calibration", "validation_exploratory")},
            "independentMonsterCount": len({row["monsterId"] for row in scenarios}),
        },
        "unavailableScenarioCount": len(unavailable), "packages": list(common.PACKAGE_ORDER),
        "bestSimulationPackage": best["package"], "bestPackageMeetsGates": best["meetsSimulationGates"],
        "candidateGateResults": package_metrics,
        "excludedMonsterIds": sorted(common.EXCLUDED_MONSTERS),
        "outputHashes": {name: common.sha256_file(output_dir / name) for name in NUMERIC_OUTPUTS if name != "RUN_MANIFEST_I07.json"},
        "limitations": [
            "No Recomp measurements or manual tests.",
            "I05 validation partition is exploratory, not independent evidence.",
            "Category C is practical and non-causal.",
            "Rows share monsters, weapons and hitzones; they are not independent trials.",
            "Rarity stages and all motion values remain proxies/assumptions.",
        ],
    }


def generate(output_dir: Path) -> dict[str, Any]:
    started = time.monotonic()
    hashes = common.validate_inputs()
    context = common.load_context()
    model_hash = hashes[common.repo_path(common.MODEL_V5)]
    packages = common.make_packages(context["parameters"])
    scenarios, unavailable = common.build_scenarios(context)
    common.write_csv(output_dir / "ESCENARIOS_SIMULACION_I07.csv", scenarios)
    common.write_csv(output_dir / "DISPONIBILIDAD_ESCENARIOS_I07.csv", unavailable)
    common.write_package_files(packages, model_hash, hashes, output_dir)
    results: list[dict[str, Any]] = []
    common_cache: dict[str, Any] = {}
    raw_cache: dict[str, dict[str, Any]] = {}
    total = len(scenarios) * len(packages)
    completed = 0
    for package in common.PACKAGE_ORDER:
        config = packages[package]
        for scenario in scenarios:
            elemental_build, raw_build = builds_for_scenario(scenario, context, common_cache)
            elemental, raw = simulate_cached(scenario, elemental_build, raw_build, config, context, raw_cache)
            results.append(common.result_row(scenario, package, config, elemental, raw, model_hash, hashes))
            completed += 1
            if completed % 2000 == 0:
                print(f"Simulaciones completadas: {completed}/{total}", flush=True)
    common.write_csv(output_dir / "RESULTADOS_SIMULACION_I07.csv", results)
    common.write_csv(output_dir / "RESUMEN_POR_ETAPA_FAMILIA_I07.csv",
                     common.grouped_rows(results, ("package", "i05Partition", "category", "stage", "family", "targetType")))
    common.write_csv(output_dir / "RESUMEN_POR_ELEMENTO_I07.csv",
                     common.grouped_rows(results, ("package", "i05Partition", "category", "element", "targetType")))
    common.write_csv(output_dir / "RESUMEN_POR_PERFIL_I07.csv",
                     common.grouped_rows(results, ("package", "i05Partition", "category", "profile", "targetType")))
    common.write_csv(output_dir / "RESUMEN_POR_MONSTRUO_I07.csv",
                     common.grouped_rows(results, ("package", "i05Partition", "category", "monsterId", "monsterName", "targetType")))
    common.write_csv(output_dir / "RESUMEN_POR_HITZONE_I07.csv",
                     common.grouped_rows(results, ("package", "i05Partition", "category", "hitzoneId", "monsterId", "part", "targetType")))
    common.write_csv(output_dir / "RESUMEN_POR_CARGA_I07.csv", write_charge_summary(results))
    common.write_csv(output_dir / "COMPARACIONES_RAW_ELEMENTAL_I07.csv", comparison_rows(results))
    common.write_csv(output_dir / "COMPARACION_PAQUETES_I07.csv", package_comparison_rows(results))
    sensitivity = sensitivity_rows(results, scenarios, context, packages, model_hash, hashes, raw_cache)
    common.write_csv(output_dir / "SENSIBILIDAD_PARAMETROS_I07.csv", sensitivity)
    manifest = build_manifest(output_dir, hashes, model_hash, scenarios, unavailable, results)
    common.write_json(output_dir / "RUN_MANIFEST_I07.json", manifest)
    return manifest


def load_result_rows(path: Path) -> list[dict[str, Any]]:
    boolean_fields = {"elementalWin", "withinTargetBand", "excessiveAdvantage", "runtimeFullVectorEquivalent"}
    integer_fields = {"monsterId", "hitzoneId", "charge", "elementalWeaponLevelId", "rawWeaponLevelId",
                      "elementalModelWeaponLevelId", "rawModelWeaponLevelId", "shotsPerTest"}
    float_fields = {"elementVsRawPct", "elementalPhysical60", "elementalElement60", "elementalTotal60",
                    "rawPhysical60", "rawElement60", "rawTotal60"}
    json_fields = {"elementalDamageByCharge", "rawDamageByCharge"}
    rows = []
    for source in common.read_csv(path):
        row = dict(source)
        for key in boolean_fields:
            row[key] = None if row[key] == "" else row[key] == "True"
        for key in integer_fields:
            row[key] = int(row[key]) if row[key] else None
        for key in float_fields:
            row[key] = float(row[key]) if row[key] else None
        for key in json_fields:
            row[key] = json.loads(row[key])
        rows.append(row)
    return rows


def aggregate_only(output_dir: Path) -> dict[str, Any]:
    hashes = common.validate_inputs()
    context = common.load_context()
    model_hash = hashes[common.repo_path(common.MODEL_V5)]
    packages = common.make_packages(context["parameters"])
    scenarios, unavailable = common.build_scenarios(context)
    results = load_result_rows(output_dir / "RESULTADOS_SIMULACION_I07.csv")
    common.write_csv(output_dir / "ESCENARIOS_SIMULACION_I07.csv", scenarios)
    common.write_csv(output_dir / "DISPONIBILIDAD_ESCENARIOS_I07.csv", unavailable)
    common.write_package_files(packages, model_hash, hashes, output_dir)
    common.write_csv(output_dir / "RESUMEN_POR_ETAPA_FAMILIA_I07.csv",
                     common.grouped_rows(results, ("package", "i05Partition", "category", "stage", "family", "targetType")))
    common.write_csv(output_dir / "RESUMEN_POR_ELEMENTO_I07.csv",
                     common.grouped_rows(results, ("package", "i05Partition", "category", "element", "targetType")))
    common.write_csv(output_dir / "RESUMEN_POR_PERFIL_I07.csv",
                     common.grouped_rows(results, ("package", "i05Partition", "category", "profile", "targetType")))
    common.write_csv(output_dir / "RESUMEN_POR_MONSTRUO_I07.csv",
                     common.grouped_rows(results, ("package", "i05Partition", "category", "monsterId", "monsterName", "targetType")))
    common.write_csv(output_dir / "RESUMEN_POR_HITZONE_I07.csv",
                     common.grouped_rows(results, ("package", "i05Partition", "category", "hitzoneId", "monsterId", "part", "targetType")))
    common.write_csv(output_dir / "RESUMEN_POR_CARGA_I07.csv", write_charge_summary(results))
    common.write_csv(output_dir / "COMPARACIONES_RAW_ELEMENTAL_I07.csv", comparison_rows(results))
    common.write_csv(output_dir / "COMPARACION_PAQUETES_I07.csv", package_comparison_rows(results))
    sensitivity = sensitivity_rows(results, scenarios, context, packages, model_hash, hashes, {})
    common.write_csv(output_dir / "SENSIBILIDAD_PARAMETROS_I07.csv", sensitivity)
    manifest = build_manifest(output_dir, hashes, model_hash, scenarios, unavailable, results)
    common.write_json(output_dir / "RUN_MANIFEST_I07.json", manifest)
    return manifest


def check() -> None:
    with tempfile.TemporaryDirectory(prefix="i07-check-") as temporary:
        output_dir = Path(temporary)
        manifest = generate(output_dir)
        for name in NUMERIC_OUTPUTS:
            if name == "RUN_MANIFEST_I07.json":
                continue
            generated = output_dir / name
            existing = common.ROOT / name
            if not existing.exists() or common.sha256_file(generated) != common.sha256_file(existing):
                raise RuntimeError(f"Artefacto no reproducible: {name}")
        existing_manifest = json.loads((common.ROOT / "RUN_MANIFEST_I07.json").read_text(encoding="utf-8"))
        if manifest != existing_manifest:
            changed = sorted(key for key in set(manifest) | set(existing_manifest)
                             if manifest.get(key) != existing_manifest.get(key))
            raise RuntimeError("Manifiesto no reproducible: " + ", ".join(changed))
    print("I07 reproducible: artefactos numéricos y manifiesto verificados.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Ejecuta las simulaciones deterministas de Iteración 07.")
    parser.add_argument("--check", action="store_true", help="Regenera en temporal y compara sin sobrescribir entregables.")
    parser.add_argument("--aggregate-only", action="store_true", help="Recalcula resúmenes, sensibilidades y manifiesto sin repetir los paquetes principales.")
    parser.add_argument("--output-dir", type=Path, default=common.ROOT)
    args = parser.parse_args()
    if args.check:
        check()
        return
    started = time.monotonic()
    if args.aggregate_only:
        manifest = aggregate_only(args.output_dir.resolve())
    else:
        manifest = generate(args.output_dir.resolve())
    print(json.dumps({"scenarios": manifest["scenarioCount"], "results": manifest["resultCount"],
                      "bestPackage": manifest["bestSimulationPackage"],
                      "bestMeetsGates": manifest["bestPackageMeetsGates"],
                      "elapsedSeconds": round(time.monotonic() - started, 3)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
