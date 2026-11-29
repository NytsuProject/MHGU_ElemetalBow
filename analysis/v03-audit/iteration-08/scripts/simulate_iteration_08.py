from __future__ import annotations

import argparse
import json
import shutil
import tempfile
import time
from pathlib import Path
from typing import Any

import i08_common as common


SAMPLE_FILES = {
    "all_eligible_hitzones": {
        "scenarios": "ESCENARIOS_SIMULACION_I08.csv",
        "results": "RESULTADOS_SIMULACION_I08.csv",
        "packages": "COMPARACION_PAQUETES_I08.csv",
        "representativePackages": "COMPARACION_PAQUETES_REPRESENTATIVOS_I08.csv",
    },
    "representative_no_shot_filter": {
        "scenarios": "ESCENARIOS_REPRESENTATIVOS_I08.csv",
        "results": "RESULTADOS_REPRESENTATIVOS_I08.csv",
        "packages": "COMPARACION_PAQUETES_REPRESENTATIVOS_I08.csv",
        "representativePackages": "COMPARACION_PAQUETES_REPRESENTATIVOS_I08.csv",
    },
}
SUMMARY_OUTPUTS = (
    "DISPONIBILIDAD_ESCENARIOS_I08.csv", "RESUMEN_POR_MONSTRUO_I08.csv",
    "RESUMEN_POR_PERFIL_I08.csv", "RESUMEN_POR_ETAPA_FAMILIA_I08.csv",
    "RESUMEN_POR_ELEMENTO_I08.csv", "RESUMEN_POR_HITZONE_I08.csv",
    "RESUMEN_POR_BANDA_I08.csv", "RESUMEN_POR_CARGA_I08.csv",
    "COMPARACIONES_RAW_ELEMENTAL_I08.csv", "COMPARACION_I07_I08.csv",
    "CAMBIOS_POR_PERFIL_I07_I08.csv", "AUDITORIA_ELEGIBILIDAD_HITZONES_I08.json",
)


def builds_for_scenario(scenario: dict[str, Any], context: dict[str, Any],
                        common_cache: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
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
                    raw_cache: dict[tuple[Any, ...], dict[str, Any]]) -> tuple[dict[str, Any], dict[str, Any]]:
    elemental_request = common.request_for(elemental_build, scenario["monsterId"], scenario["hitzoneId"],
                                           scenario["charge"], scenario["elementalWeaponLevelId"])
    elemental = common.dm.simulate(elemental_request, context["catalogs"], config)
    cache_key = (
        scenario["scenarioId"], common.canonical_hash(raw_build), int(scenario["rawWeaponLevelId"]),
        config.get("allowRawReferenceChanges") is False,
    )
    if cache_key not in raw_cache:
        raw_request = common.request_for(raw_build, scenario["monsterId"], scenario["hitzoneId"],
                                         scenario["charge"], scenario["rawWeaponLevelId"])
        raw = common.dm.simulate(raw_request, context["catalogs"], config)
        raw_cache[cache_key] = {
            "rebalance": raw["rebalance"], "build": raw["build"],
            "warnings": raw["warnings"], "model": raw["model"],
        }
    return elemental, raw_cache[cache_key]


def expected_pair_ids(context: dict[str, Any], sample: str) -> list[str]:
    scenarios, _ = common.build_scenarios(context, sample)
    return sorted({str(row["pairId"]) for row in scenarios})


def prepare(output_dir: Path, sample: str) -> dict[str, Any]:
    hashes = common.validate_inputs()
    context = common.load_context()
    packages = common.make_packages(context["parameters"], hashes)
    scenarios, unavailable = common.build_scenarios(context, sample)
    common.write_csv(output_dir / SAMPLE_FILES[sample]["scenarios"], scenarios)
    common.write_json(output_dir / "AUDITORIA_ELEGIBILIDAD_HITZONES_I08.json", common.hitzone_audit(context))
    common.write_package_files(packages, hashes, output_dir)
    return {
        "hashes": hashes, "context": context, "packages": packages,
        "scenarios": scenarios, "unavailable": unavailable,
    }


def source_hashes() -> dict[str, str]:
    return {
        "V03_BASELINE": common.canonical_hash(common.i07.make_packages(
            json.loads(common.I05_PARAMETERS.read_text(encoding="utf-8")))["V03_BASELINE"]),
        **{name: common.sha256_file(common.I07 / filename) for name, filename in common.PACKAGE_FILES.items()},
    }


def run_pair(output_dir: Path, sample: str, pair_id: str, verify_only: bool = False) -> Path:
    hashes = common.validate_inputs()
    context = common.load_context()
    packages = common.make_packages(context["parameters"], hashes)
    if any(packages[name].get("allowRawReferenceChanges") is not False for name in common.PACKAGE_ORDER):
        raise RuntimeError("Uno o más paquetes no declaran Raw protegido.")
    scenarios, _ = common.build_scenarios(context, sample)
    selected = [row for row in scenarios if row["pairId"] == pair_id]
    if not selected:
        raise RuntimeError(f"La pareja {pair_id} no tiene escenarios en {sample}.")
    target = Path(tempfile.mkdtemp(prefix=f"i08-{sample}-{pair_id}-")) if verify_only else output_dir / "shards"
    target.mkdir(parents=True, exist_ok=True)
    destination = target / f"{sample}-{pair_id}.csv"
    config_sources = source_hashes()
    model_hash = hashes[common.repo_path(common.MODEL_V5)]
    results: list[dict[str, Any]] = []
    common_cache: dict[str, Any] = {}
    raw_cache: dict[tuple[Any, ...], dict[str, Any]] = {}
    started = time.monotonic()
    total = len(selected) * len(common.PACKAGE_ORDER)
    for package in common.PACKAGE_ORDER:
        config = packages[package]
        for scenario in selected:
            elemental_build, raw_build = builds_for_scenario(scenario, context, common_cache)
            elemental, raw = simulate_cached(scenario, elemental_build, raw_build, config, context, raw_cache)
            results.append(common.result_row(scenario, package, config, elemental, raw, model_hash,
                                             hashes, config_sources[package]))
        print(f"{sample} {pair_id}: {package} completado ({len(results)}/{total})", flush=True)
    common.write_csv(destination, results)
    print(f"{sample} {pair_id}: {len(results)} resultados en {time.monotonic() - started:.1f}s", flush=True)
    return destination


def merge(output_dir: Path, sample: str) -> dict[str, Any]:
    hashes = common.validate_inputs()
    context = common.load_context()
    packages = common.make_packages(context["parameters"], hashes)
    scenarios, unavailable = common.build_scenarios(context, sample)
    pair_ids = expected_pair_ids(context, sample)
    shard_paths = [output_dir / "shards" / f"{sample}-{pair_id}.csv" for pair_id in pair_ids]
    missing = [path.name for path in shard_paths if not path.exists()]
    if missing:
        raise RuntimeError("Faltan shards: " + ", ".join(missing))
    results: list[dict[str, Any]] = []
    for path in shard_paths:
        shard = common.load_result_rows(path)
        results.extend(shard)
    results.sort(key=lambda row: (row["scenarioId"], common.PACKAGE_ORDER.index(row["package"])))
    common.validate_results(scenarios, results, packages)
    common.write_csv(output_dir / SAMPLE_FILES[sample]["results"], results)
    common.write_package_files(packages, hashes, output_dir)
    document = {
        "sample": sample, "scenarioCount": len(scenarios), "resultCount": len(results),
        "pairShards": {path.name: common.sha256_file(path) for path in shard_paths},
        "mergedResultSha256": common.sha256_file(output_dir / SAMPLE_FILES[sample]["results"]),
    }
    common.write_json(output_dir / "shards" / f"MANIFEST_{sample}.json", document)
    return document


def _combined_summary_rows(rows: list[dict[str, Any]], sample: str, weighted: bool,
                           dimensions: tuple[str, ...],
                           monster_rows: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    if weighted:
        units = monster_rows if monster_rows is not None else common.monster_unit_rows(rows)
        output = common.weighted_grouped_rows(units, dimensions)
    else:
        output = common.grouped_rows(rows, dimensions)
    for row in output:
        row["analysisLevel"] = "monster_weighted" if weighted else "scenario"
        row["sample"] = sample
    return output


def aggregate(output_dir: Path, require_both: bool = True) -> dict[str, Any]:
    hashes = common.validate_inputs()
    context = common.load_context()
    packages = common.make_packages(context["parameters"], hashes)
    common.write_package_files(packages, hashes, output_dir)
    common.write_json(output_dir / "AUDITORIA_ELEGIBILIDAD_HITZONES_I08.json", common.hitzone_audit(context))
    loaded_results: dict[str, list[dict[str, Any]]] = {}
    all_unavailable: list[dict[str, Any]] = []
    all_packages: list[dict[str, Any]] = []
    combined = {name: [] for name in (
        "monster", "profile", "stage", "element", "hitzone", "band", "charge", "comparisons")}
    scenario_by_sample: dict[str, int] = {}
    result_by_sample: dict[str, int] = {}
    for sample in common.SAMPLES:
        files = SAMPLE_FILES[sample]
        if require_both and not (output_dir / files["results"]).exists():
            raise RuntimeError(f"Falta {files['results']}")
        if not (output_dir / files["results"]).exists():
            continue
        scenarios, unavailable = common.build_scenarios(context, sample)
        common.write_csv(output_dir / files["scenarios"], scenarios)
        all_unavailable.extend(unavailable)
        results = common.load_result_rows(output_dir / files["results"])
        common.validate_results(scenarios, results, packages)
        loaded_results[sample] = results
        scenario_by_sample[sample] = len(scenarios)
        result_by_sample[sample] = len(results)
        units = common.monster_unit_rows(results)
        for row in units:
            row["sample"] = sample
        combined["monster"].extend(units)
        profile_dimensions = ("package", "i05Partition", "category", "profile", "targetType")
        combined["profile"].extend(_combined_summary_rows(results, sample, False, profile_dimensions))
        combined["profile"].extend(_combined_summary_rows(results, sample, True, profile_dimensions, units))
        stage_dimensions = ("package", "i05Partition", "category", "stage", "family", "targetType")
        combined["stage"].extend(_combined_summary_rows(results, sample, False, stage_dimensions))
        combined["stage"].extend(_combined_summary_rows(
            results, sample, True, stage_dimensions, common.monster_unit_rows(results, include_stage=True)))
        element_dimensions = ("package", "i05Partition", "category", "element", "targetType")
        combined["element"].extend(_combined_summary_rows(results, sample, False, element_dimensions))
        combined["element"].extend(_combined_summary_rows(results, sample, True, element_dimensions, units))
        hitzone_rows = common.grouped_rows(
            results, ("package", "i05Partition", "category", "hitzoneId", "monsterId", "part", "targetType"))
        for row in hitzone_rows:
            row["sample"] = sample
        combined["hitzone"].extend(hitzone_rows)
        band_dimensions = ("package", "i05Partition", "category", "profile", "targetType", "weaknessBand")
        band_rows = common.grouped_rows(results, band_dimensions)
        band_rows += common.weighted_grouped_rows(
            common.monster_unit_rows(results, include_band=True), band_dimensions)
        for row in band_rows:
            row["sample"] = sample
            row["analysisLevel"] = "monster_weighted" if "monsterCount" in row else "scenario"
        combined["band"].extend(band_rows)
        charge_rows = common.charge_summary(results, sample)
        for row in charge_rows:
            row["sample"] = sample
        combined["charge"].extend(charge_rows)
        comparisons = common.comparison_rows(results, sample, units)
        for row in comparisons:
            row["sample"] = sample
        combined["comparisons"].extend(comparisons)
        all_packages.extend(common.package_comparison_rows(results, sample))
        print(f"Agregación completada: {sample}, {len(results)} resultados", flush=True)
    common.write_csv(output_dir / "DISPONIBILIDAD_ESCENARIOS_I08.csv", all_unavailable)
    output_names = {
        "monster": "RESUMEN_POR_MONSTRUO_I08.csv", "profile": "RESUMEN_POR_PERFIL_I08.csv",
        "stage": "RESUMEN_POR_ETAPA_FAMILIA_I08.csv", "element": "RESUMEN_POR_ELEMENTO_I08.csv",
        "hitzone": "RESUMEN_POR_HITZONE_I08.csv", "band": "RESUMEN_POR_BANDA_I08.csv",
        "charge": "RESUMEN_POR_CARGA_I08.csv", "comparisons": "COMPARACIONES_RAW_ELEMENTAL_I08.csv",
    }
    for key, name in output_names.items():
        common.write_csv(output_dir / name, combined[key])
    common.write_csv(output_dir / "COMPARACION_PAQUETES_I08.csv",
                     [row for row in all_packages if row["sample"] == "all_eligible_hitzones"])
    common.write_csv(output_dir / "COMPARACION_PAQUETES_REPRESENTATIVOS_I08.csv",
                     [row for row in all_packages if row["sample"] == "representative_no_shot_filter"])
    if len(loaded_results) == 2:
        all_results = loaded_results["all_eligible_hitzones"]
        rep_results = loaded_results["representative_no_shot_filter"]
        i07_results = common.load_result_rows(common.I07_RESULTS)
        common.write_csv(output_dir / "COMPARACION_I07_I08.csv",
                         common.comparison_i07_i08_rows(i07_results, all_results, rep_results))
        common.write_csv(output_dir / "CAMBIOS_POR_PERFIL_I07_I08.csv",
                         common.profile_change_rows(i07_results, all_results, rep_results))
    main_rows = [row for row in all_packages if row["sample"] == "all_eligible_hitzones"
                 and row["partition"] == "calibration"]
    candidates = [row for row in main_rows if row["package"] != "V03_BASELINE"]
    if not candidates:
        raise RuntimeError("No hay candidatos agregados para seleccionar.")
    passing = [row for row in candidates if row["meetsSimulationGates"]
               and row["objectiveScoreLowerBetter"] is not None]
    evaluable = [row for row in candidates if row["objectiveScoreLowerBetter"] is not None]
    if not evaluable:
        raise RuntimeError("No hay candidatos con score evaluable para seleccionar.")
    best = min(passing or evaluable, key=lambda row: float(row["objectiveScoreLowerBetter"]))
    manifest = build_manifest(output_dir, hashes, scenario_by_sample, result_by_sample,
                              all_packages, best, len(all_unavailable))
    common.write_json(output_dir / "RUN_MANIFEST_I08.json", manifest)
    return manifest


def build_manifest(output_dir: Path, hashes: dict[str, str], scenario_counts: dict[str, int],
                   result_counts: dict[str, int], package_rows: list[dict[str, Any]],
                   best: dict[str, Any], unavailable_count: int) -> dict[str, Any]:
    numeric_names = [files["scenarios"] for files in SAMPLE_FILES.values()]
    numeric_names += [files["results"] for files in SAMPLE_FILES.values()]
    numeric_names += list(SUMMARY_OUTPUTS) + ["COMPARACION_PAQUETES_I08.csv",
                                              "COMPARACION_PAQUETES_REPRESENTATIVOS_I08.csv",
                                              "PARAMETROS_CANDIDATO_A_I08.json",
                                              "PARAMETROS_CANDIDATO_B_I08.json",
                                              "PARAMETROS_CANDIDATO_C_I08.json"]
    shard_manifests = {}
    for sample in scenario_counts:
        path = output_dir / "shards" / f"MANIFEST_{sample}.json"
        if path.exists():
            shard_manifests[sample] = json.loads(path.read_text(encoding="utf-8"))
    return {
        "schemaVersion": 1, "iteration": "08",
        "status": "EXPERIMENTAL_CANDIDATE" if best["meetsSimulationGates"] else "NO_ACCEPTABLE_PACKAGE",
        "branchExpected": "iteration-08-correccion-hitzones",
        "baseCommitExpected": "d6af608761ac6840519d1d233ff2b9d5c35be037",
        "randomness": "none", "seed": "not_applicable_deterministic",
        "inputHashes": hashes, "scenarioCountsBySample": scenario_counts,
        "resultCountsBySample": result_counts, "unavailableRowCount": unavailable_count,
        "selectionBasis": "monster_weighted_median_all_eligible_hitzones_calibration_A_B",
        "bestSimulationPackage": best["package"],
        "bestPackageMeetsGates": bool(best["meetsSimulationGates"]),
        "bestFailedGates": best["failedGates"],
        "packageComparison": package_rows, "shardManifests": shard_manifests,
        "outputHashes": {name: common.sha256_file(output_dir / name) for name in numeric_names},
        "inputAndModelFreeze": {
            "modelSha256": hashes[common.repo_path(common.MODEL_V5)],
            "i05ParametersSha256": hashes[common.repo_path(common.I05_PARAMETERS)],
            "hitzoneCsvSha256": hashes[common.repo_path(common.HITZONE_CSV)],
            "i07ConfigurationsSha256": {name: common.sha256_file(common.I07 / filename)
                                        for name, filename in common.PACKAGE_FILES.items()},
            "population": "same_80_monsters_published_by_i07",
            "parametersChanged": False, "weaponsChanged": False, "modelChanged": False,
        },
        "limitations": [
            "No MHGU Recomp measurements or manual tests.",
            "I05 validation remains exploratory, not independent evidence.",
            "Category C remains practical and non-causal.",
            "Rows share monsters, weapons and hitzones; selection uses monster-weighted medians.",
            "Motion values, charge constants and other model assumptions remain unverified.",
        ],
    }


def verify_pair(output_dir: Path, sample: str, pair_id: str) -> None:
    existing = output_dir / "shards" / f"{sample}-{pair_id}.csv"
    if not existing.exists():
        raise RuntimeError(f"No existe el shard publicado localmente: {existing}")
    regenerated = run_pair(output_dir, sample, pair_id, verify_only=True)
    if common.sha256_file(existing) != common.sha256_file(regenerated):
        raise RuntimeError(f"Shard no reproducible: {sample} {pair_id}")
    shutil.rmtree(regenerated.parent)
    print(f"Shard reproducible: {sample} {pair_id}")


def check(output_dir: Path) -> None:
    hashes = common.validate_inputs()
    context = common.load_context()
    packages = common.make_packages(context["parameters"], hashes)
    scenario_counts = {}
    result_counts = {}
    shard_manifests = {}
    for sample in common.SAMPLES:
        scenarios, unavailable = common.build_scenarios(context, sample)
        expected_scenarios = output_dir / SAMPLE_FILES[sample]["scenarios"]
        results = common.load_result_rows(output_dir / SAMPLE_FILES[sample]["results"])
        common.validate_results(scenarios, results, packages)
        scenario_counts[sample] = len(scenarios)
        result_counts[sample] = len(results)
        shard_manifest_path = output_dir / "shards" / f"MANIFEST_{sample}.json"
        shard_manifest = json.loads(shard_manifest_path.read_text(encoding="utf-8"))
        if shard_manifest["scenarioCount"] != len(scenarios) or shard_manifest["resultCount"] != len(results):
            raise RuntimeError(f"Conteos de shard incorrectos: {sample}")
        if shard_manifest["mergedResultSha256"] != common.sha256_file(output_dir / SAMPLE_FILES[sample]["results"]):
            raise RuntimeError(f"Resultado fusionado no coincide con su manifiesto: {sample}")
        for name, expected in shard_manifest["pairShards"].items():
            if common.sha256_file(output_dir / "shards" / name) != expected:
                raise RuntimeError(f"Hash de shard no coincide: {name}")
        shard_manifests[sample] = shard_manifest
        with tempfile.TemporaryDirectory(prefix="i08-check-") as temporary:
            target = Path(temporary)
            common.write_csv(target / "scenarios.csv", scenarios)
            if common.sha256_file(target / "scenarios.csv") != common.sha256_file(expected_scenarios):
                raise RuntimeError(f"Escenarios no reproducibles: {sample}")
            common.write_package_files(packages, hashes, target)
            for letter in ("A", "B", "C"):
                name = f"PARAMETROS_CANDIDATO_{letter}_I08.json"
                if common.sha256_file(target / name) != common.sha256_file(output_dir / name):
                    raise RuntimeError(f"Paquete no reproducible: {name}")
    manifest = json.loads((output_dir / "RUN_MANIFEST_I08.json").read_text(encoding="utf-8"))
    if manifest["inputHashes"] != hashes:
        raise RuntimeError("Los hashes de entrada no coinciden con el manifiesto.")
    if manifest["scenarioCountsBySample"] != scenario_counts or manifest["resultCountsBySample"] != result_counts:
        raise RuntimeError("Los conteos no coinciden con el manifiesto.")
    if manifest["shardManifests"] != shard_manifests:
        raise RuntimeError("Los manifiestos de shards no coinciden con el manifiesto principal.")
    for name, expected in manifest["outputHashes"].items():
        actual = common.sha256_file(output_dir / name)
        if actual != expected:
            raise RuntimeError(f"Hash de salida no coincide: {name}")
    package_rows = common.read_csv(output_dir / "COMPARACION_PAQUETES_I08.csv")
    candidates = [row for row in package_rows if row["sample"] == "all_eligible_hitzones"
                  and row["partition"] == "calibration" and row["package"] != "V03_BASELINE"
                  and row["objectiveScoreLowerBetter"] not in {"", "None"}]
    if not candidates:
        raise RuntimeError("No hay candidatos evaluables en la comparación de paquetes.")
    passing = [row for row in candidates if row["meetsSimulationGates"] == "True"]
    best = min(passing or candidates, key=lambda row: float(row["objectiveScoreLowerBetter"]))
    if manifest["bestSimulationPackage"] != best["package"]:
        raise RuntimeError("La selección del mejor paquete no es reproducible.")
    expected_status = "EXPERIMENTAL_CANDIDATE" if best["meetsSimulationGates"] == "True" else "NO_ACCEPTABLE_PACKAGE"
    if manifest["status"] != expected_status or manifest["bestFailedGates"] != json.loads(best["failedGates"]):
        raise RuntimeError("El estado o los gates fallidos no coinciden con la selección.")
    print("I08: escenarios, resultados, paquetes, shards, selección e hashes verificados.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Simulación y agregación reproducible de Iteración 08.")
    parser.add_argument("--mode", choices=("prepare", "pair", "merge", "aggregate", "verify-pair", "check"), required=True)
    parser.add_argument("--sample", choices=common.SAMPLES, default="all_eligible_hitzones")
    parser.add_argument("--pair", help="Identificador de pareja, por ejemplo P01.")
    parser.add_argument("--output-dir", type=Path, default=common.ROOT)
    args = parser.parse_args()
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    if args.mode == "prepare":
        document = prepare(output_dir, args.sample)
        result = {"scenarios": len(document["scenarios"]), "unavailableRows": len(document["unavailable"])}
    elif args.mode == "pair":
        if not args.pair:
            parser.error("--pair es obligatorio en modo pair")
        path = run_pair(output_dir, args.sample, args.pair)
        result = {"shard": str(path), "sha256": common.sha256_file(path)}
    elif args.mode == "verify-pair":
        if not args.pair:
            parser.error("--pair es obligatorio en modo verify-pair")
        verify_pair(output_dir, args.sample, args.pair)
        result = {"verifiedPair": args.pair}
    elif args.mode == "merge":
        result = merge(output_dir, args.sample)
    elif args.mode == "aggregate":
        result = aggregate(output_dir)
    else:
        check(output_dir)
        result = {"check": "ok"}
    result["elapsedSeconds"] = round(time.monotonic() - started, 3)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
