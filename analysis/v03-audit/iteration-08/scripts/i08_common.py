from __future__ import annotations

import copy
import csv
import hashlib
import json
import math
import os
import sys
import tempfile
from collections import defaultdict
from pathlib import Path
from statistics import mean, median
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parents[3]
AUDIT = ROOT.parents[0]
I03 = AUDIT / "iteration-03"
I04 = AUDIT / "iteration-04"
I05 = AUDIT / "iteration-05"
I07 = AUDIT / "iteration-07"
sys.path.insert(0, str(I07 / "scripts"))

import i07_common as i07

cal = i07.cal
dm = i07.dm
STAGE_DATA = i07.STAGE_DATA
I05_PARAMETERS = i07.I05_PARAMETERS
I05_SPLIT = i07.I05_SPLIT
I04_PARAMETERS = i07.I04_PARAMETERS
CURVES = i07.CURVES
MATRIX = i07.MATRIX
I05_RESULTS = i07.I05_RESULTS
MODEL_V5 = i07.MODEL_V5
MODEL_V4 = i07.MODEL_V4
HITZONE_CSV = i07.HITZONE_CSV
I07_SCENARIOS = I07 / "ESCENARIOS_SIMULACION_I07.csv"
I07_RESULTS = I07 / "RESULTADOS_SIMULACION_I07.csv"
I07_RUN_MANIFEST = I07 / "RUN_MANIFEST_I07.json"
I07_HASH_MANIFEST = I07 / "MANIFEST_HASHES_I07.json"
EXCLUDED_MONSTERS = {72, 105}
FAMILIES = i07.FAMILIES
STAGES = i07.STAGES
ELEMENTS = i07.ELEMENTS
TARGET_BANDS = i07.TARGET_BANDS
PACKAGE_ORDER = i07.PACKAGE_ORDER
SAMPLES = ("all_eligible_hitzones", "representative_no_shot_filter")
SAMPLE_LABELS = {
    "all_eligible_hitzones": "Todas las hitzones elegibles; evaluación principal",
    "representative_no_shot_filter": "Una zona representante por tipo sin filtro de Disparo; comparabilidad I07",
}
PACKAGE_FILES = {
    "BALANCE_A_CONSERVATIVE": "PARAMETROS_CANDIDATO_A_I07.json",
    "BALANCE_B_MODERATE": "PARAMETROS_CANDIDATO_B_I07.json",
    "BALANCE_C_AGGRESSIVE": "PARAMETROS_CANDIDATO_C_I07.json",
}
EXPECTED_HASHES = {
    cal.WEAPON_DB: "533fc6dc97007f9a66f8099108c9c23630fedd979269b46fe4f5ffdfa6afd868",
    cal.GEAR_DB: "522384fe5beeb3ee0142c3d691981373141935d9bf20a63a0122c2e7d6265dac",
    STAGE_DATA: "6774b23ff70b179e08cd35be61223004988f950d5d0abf5fd985b31b3a1fb756",
    MODEL_V5: "1ea1e9d145edb63830e9101d087588b679af278531808a7b788c1f11025b4d66",
    I05_PARAMETERS: "83d1d40554ce967cdc8efa868e46f61ba433871da1c0eeddd7430aae7ec9f20c",
    HITZONE_CSV: "18a0d0edc5a91224688f92ea34fcca5eb88fa5d5afb570d26094979476f18ebc",
    MODEL_V4: "c73d71718f888293f51809dc04ad4a5e17ca111d9e3bc0ddfe1f227581a56cd3",
    I05_SPLIT: "0c70b9d9a31cfcfebfe75c162eca91a5c3e7e7e1dd300c6624b560d36d257506",
    I04_PARAMETERS: "250ba92d2ffec5d5812a25143f8e9ba625eb7806a0a7e55d8596f83115a4b362",
    CURVES: "58831b4cc2eecf2ae866f1808a66a7d5db6a77187920ca51f5f3840c367003b2",
    MATRIX: "b0797897ac80bc39e1eade834b999019d727039d3b5e07e9de98c37ef2faa249",
    I05_RESULTS: "1c914fc7fca7db7814698a58475f859feb402785da1c72e93fbc9c8d0096d690",
    I07 / "scripts" / "i07_common.py": "45968723ba7882e62fb0144d3992fff066c8d60184dfa0cbb6b55e903f8a6fc1",
    I07_SCENARIOS: "2077768133bc043b09f84d5546af1f78c7b80faf1fff926c69a526c4fbbf75ca",
    I07_RESULTS: "1c11fc5c582d9f8482c8298c9ef688f19761f3b2300db9fcadfd0832a89cd721",
    I07 / "PARAMETROS_CANDIDATO_A_I07.json": "6c5d2fa58f21c85ef523f84b226492d0ec119854df265e8c39a29bfefa5e4fb6",
    I07 / "PARAMETROS_CANDIDATO_B_I07.json": "24abc47b46047e5ed79bf805c781ab0ca7217ce3913e6e9aa90b2153562f7e76",
    I07 / "PARAMETROS_CANDIDATO_C_I07.json": "fdf923443ab26973eec0acb0a3ff7be4a80ce72904cc6f18dafd48f406f14baf",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def canonical_hash(value: Any) -> str:
    payload = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def repo_path(path: Path) -> str:
    return path.resolve().relative_to(PROJECT.resolve()).as_posix()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"No hay filas para escribir en {path}")
    fields = list(dict.fromkeys(key for row in rows for key in row))
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            for row in rows:
                writer.writerow({key: json.dumps(value, ensure_ascii=False, separators=(",", ":"))
                                 if isinstance(value, (dict, list)) else value for key, value in row.items()})
        temporary.replace(path)
    finally:
        if temporary.exists():
            temporary.unlink()


def write_json(path: Path, document: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write(json.dumps(document, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
        temporary.replace(path)
    finally:
        if temporary.exists():
            temporary.unlink()


def percentile(values: list[float], quantile: float) -> float | None:
    return i07.percentile(values, quantile)


def pct(a: float, b: float) -> float | None:
    return i07.pct(a, b)


def weakness_band(value: int) -> str:
    return i07.weakness_band(value)


def target_type(element_hitzone: int) -> str:
    return i07.target_type(element_hitzone)


def active_signature(active: list[dict[str, Any]]) -> list[list[int]]:
    return i07.active_signature(active)


def validate_inputs() -> dict[str, str]:
    hashes: dict[str, str] = {}
    for path, expected in EXPECTED_HASHES.items():
        actual = sha256_file(path)
        if actual != expected:
            raise RuntimeError(f"Hash no verificado para {path}: esperado {expected}, actual {actual}")
        hashes[repo_path(path)] = actual
    for path in (I07_RUN_MANIFEST, I07_HASH_MANIFEST, Path(cal.__file__).resolve(),
                 Path(__file__).resolve(), ROOT / "scripts" / "simulate_iteration_08.py"):
        hashes[repo_path(path)] = sha256_file(path)
    return hashes


def published_i07_population() -> set[int]:
    return {int(row["monsterId"]) for row in read_csv(I07_SCENARIOS)}


def load_context() -> dict[str, Any]:
    context = i07.load_context()
    population = published_i07_population()
    if len(population) != 80 or population & EXCLUDED_MONSTERS:
        raise RuntimeError("La población ejecutable publicada de I07 no es la esperada de 80 monstruos.")
    context["splitMonsterIds"] = list(context["monsterIds"])
    context["monsterIds"] = sorted(population)
    context["calibrationIds"] &= population
    context["validationIds"] &= population
    return context


def make_packages(parameters: dict[str, Any], hashes: dict[str, str] | None = None) -> dict[str, dict[str, Any]]:
    packages = i07.make_packages(parameters)
    hashes = hashes or validate_inputs()
    for name, filename in PACKAGE_FILES.items():
        source = I07 / filename
        document = json.loads(source.read_text(encoding="utf-8"))
        if document["modelConfig"] != packages[name]:
            raise RuntimeError(f"La configuración {name} difiere de I07.")
        if document["modelSha256"] != hashes[repo_path(MODEL_V5)]:
            raise RuntimeError(f"El modelo declarado en {filename} no coincide con el vigente.")
        if sha256_file(source) != EXPECTED_HASHES[source]:
            raise RuntimeError(f"El archivo publicado {filename} no coincide con su hash esperado.")
    return packages


def write_package_files(packages: dict[str, dict[str, Any]], hashes: dict[str, str],
                        output_dir: Path) -> None:
    letters = {"BALANCE_A_CONSERVATIVE": "A", "BALANCE_B_MODERATE": "B", "BALANCE_C_AGGRESSIVE": "C"}
    for name, letter in letters.items():
        source = I07 / PACKAGE_FILES[name]
        document = copy.deepcopy(json.loads(source.read_text(encoding="utf-8")))
        document.update({
            "iteration": 8,
            "frozenSourceFile": repo_path(source),
            "frozenSourceFileSha256": sha256_file(source),
            "configSha256": canonical_hash(packages[name]),
            "samplingCorrectionOnly": True,
            "inputHashesI08": hashes,
        })
        write_json(output_dir / f"PARAMETROS_CANDIDATO_{letter}_I08.json", document)


def eligible_zones(catalogs: dict[str, Any], monster_id: int) -> list[dict[str, Any]]:
    unique: dict[int, dict[str, Any]] = {}
    for zone in catalogs["hitzones"]:
        if int(zone["id_monstruo"]) != int(monster_id) or zone["estado_tabla"] != "A":
            continue
        if int(zone.get("nombre_resuelto", 0) or 0) != 1 or int(zone.get("es_slot_interno", 0) or 0):
            continue
        zone_id = int(zone["id_hitzona"])
        if zone_id in unique and unique[zone_id] != zone:
            raise RuntimeError(f"Hitzone duplicada con valores conflictivos: {zone_id}")
        unique[zone_id] = zone
    return [unique[key] for key in sorted(unique)]


def representative_zone(zones: list[dict[str, Any]], column: str, kind: str) -> dict[str, Any] | None:
    return i07.representative_zone(zones, column, kind)


def request_for(build: dict[str, Any], monster_id: int, zone_id: int, charge: int,
                bow_level_id: int | None = None) -> dict[str, Any]:
    return i07.request_for(build, monster_id, zone_id, charge, bow_level_id)


def empty_build(bow_id: int) -> dict[str, Any]:
    return i07.empty_build(bow_id)


def build_is_legal(source: dict[str, Any], target_bow_id: int, catalogs: dict[str, Any],
                   monster_id: int, zone_id: int) -> bool:
    return i07.build_is_legal(source, target_bow_id, catalogs, monster_id, zone_id)


def common_build(pair: dict[str, Any], catalogs: dict[str, Any]) -> tuple[dict[str, Any], str] | None:
    return i07.common_build(pair, catalogs)


def max_charge_for_build(build: dict[str, Any], bow_id: int, catalogs: dict[str, Any],
                         monster_id: int, zone_id: int) -> int:
    return i07.max_charge_for_build(build, bow_id, catalogs, monster_id, zone_id)


def max_common_charge(elemental_build: dict[str, Any], raw_build: dict[str, Any],
                      catalogs: dict[str, Any], monster_id: int, zone_id: int) -> int:
    return i07.max_common_charge(elemental_build, raw_build, catalogs, monster_id, zone_id)


def scenario_row(pair_index: int, pair: dict[str, Any], category: str, monster_id: int,
                 zone: dict[str, Any], charge: int, elemental_build: dict[str, Any],
                 raw_build: dict[str, Any], common_label: str, partition: str,
                 sample: str, selection_rule: str) -> dict[str, Any]:
    column = cal.ELEMENT_COLUMN[pair["element"]]
    element_hitzone = int(zone.get(column, 0) or 0)
    pair_id = f"P{pair_index:02d}"
    prefix = "ALL" if sample == "all_eligible_hitzones" else "REP"
    return {
        "scenarioId": f"I08-{prefix}-{category}-{pair_id}-M{int(monster_id)}-Z{int(zone['id_hitzona'])}-C{charge}",
        "sample": sample, "sampleLabel": SAMPLE_LABELS[sample],
        "category": category, "categoryLabel": {
            "A": "arma_aislada_sin_habilidades", "B": "build_comun_vector_identico",
            "C": "builds_practicas_no_causal",
        }[category],
        "pairId": pair_id, "stage": pair["stage"], "family": pair["shotType"],
        "element": "Dragon" if pair["element"] == "Dragón" else pair["element"],
        "profile": pair["profile"].replace("Dragón", "Dragon"),
        "monsterId": int(monster_id), "monsterName": "",
        "hitzoneId": int(zone["id_hitzona"]), "part": zone["nombre_parte_es"],
        "shotHitzone": int(zone["disparo"] or 0), "physicalHitzone": int(zone["disparo"] or 0),
        "elementHitzone": element_hitzone,
        "weaknessBand": weakness_band(element_hitzone), "targetType": target_type(element_hitzone),
        "charge": int(charge), "sequence": "power", "coatingMode": "auto_best_per_weapon",
        "shotsPerTest": 60, "distanceMultiplier": 1.5, "questMultiplier": 1.0,
        "elementalWeaponLevelId": int(pair["elementalWeaponId"]),
        "rawWeaponLevelId": int(pair["rawWeaponId"]),
        "elementalBuildSource": "empty_control" if category == "A" else (
            "saved_elemental" if category == "C" else common_label),
        "rawBuildSource": "empty_control" if category == "A" else (
            "saved_raw" if category == "C" else common_label),
        "buildEquivalenceStatus": "identical_empty_control" if category == "A" else (
            "full_vector_identical_legal_on_both" if category == "B" else "not_equivalent_exploratory"),
        "causalWeaponEvidence": "yes_weapon_package_only" if category == "A" else (
            "yes_common_build_weapon_only" if category == "B" else "no_practical_choice"),
        "i05Partition": partition,
        "independentUnitId": f"monster:{int(monster_id)}",
        "dependencyMonsterGroup": f"monster:{int(monster_id)}",
        "dependencyWeaponGroup": f"pair:{pair_id}",
        "dependencyHitzoneGroup": f"hitzone:{int(zone['id_hitzona'])}",
        "dependencyGroupId": f"monster:{int(monster_id)}",
        "availabilityStatus": "available", "selectionRule": selection_rule,
    }


def build_scenarios(context: dict[str, Any], sample: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    if sample not in SAMPLES:
        raise ValueError(f"Muestra desconocida: {sample}")
    catalogs = context["catalogs"]
    monster_names = {int(m["id_monstruo"]): m["nombre_es"] for m in catalogs["monsters"]}
    rows: list[dict[str, Any]] = []
    unavailable: list[dict[str, Any]] = []
    for index, pair in enumerate(context["pairs"], 1):
        if int(pair["monsterId"]) in EXCLUDED_MONSTERS:
            continue
        pair_id = f"P{index:02d}"
        column = cal.ELEMENT_COLUMN[pair["element"]]
        empty_elemental = empty_build(pair["elementalWeaponId"])
        empty_raw = empty_build(pair["rawWeaponId"])
        max_charge = max_common_charge(empty_elemental, empty_raw, catalogs,
                                       int(pair["monsterId"]), int(pair["hitzoneId"]))
        for monster_id in context["monsterIds"]:
            if monster_id not in monster_names:
                continue
            zones = eligible_zones(catalogs, monster_id)
            partition = "calibration" if monster_id in context["calibrationIds"] else "validation_exploratory"
            if sample == "all_eligible_hitzones":
                selected_zones = zones
                selection_rule = "all_eligible_zones_no_shot_filter"
            else:
                selected_zones = []
                selection_rule = "deterministic_representative_zone_no_shot_filter"
                for kind in ("favorable", "neutral", "resistant"):
                    zone = representative_zone(zones, column, kind)
                    if zone is None:
                        unavailable.append({
                            "sample": sample, "pairId": pair_id, "stage": pair["stage"],
                            "family": pair["shotType"], "profile": pair["profile"],
                            "monsterId": monster_id, "targetType": kind, "category": "A",
                            "availabilityStatus": f"no_{kind}_hitzone_no_shot_filter",
                        })
                    else:
                        selected_zones.append(zone)
            for zone in selected_zones:
                for charge in range(1, max_charge + 1):
                    row = scenario_row(index, pair, "A", monster_id, zone, charge,
                                       empty_elemental, empty_raw, "not_applicable", partition,
                                       sample, selection_rule)
                    row["monsterName"] = monster_names[monster_id]
                    rows.append(row)
        shared = common_build(pair, catalogs)
        if shared is None:
            unavailable.append({
                "sample": sample, "pairId": pair_id, "stage": pair["stage"], "family": pair["shotType"],
                "profile": pair["profile"], "monsterId": int(pair["monsterId"]),
                "targetType": "all", "category": "B",
                "availabilityStatus": "no_common_legal_full_vector_build",
            })
        saved_zones = eligible_zones(catalogs, int(pair["monsterId"]))
        partition = "calibration" if int(pair["monsterId"]) in context["calibrationIds"] else "validation_exploratory"
        common_max = 0
        if shared is not None:
            source, _ = shared
            common_max = min(
                max_charge_for_build(source, int(pair["elementalWeaponId"]), catalogs,
                                     int(pair["monsterId"]), int(pair["hitzoneId"])),
                max_charge_for_build(source, int(pair["rawWeaponId"]), catalogs,
                                     int(pair["monsterId"]), int(pair["hitzoneId"])),
            )
        practical_max = max_common_charge(pair["elementalBuild"], pair["rawBuild"], catalogs,
                                          int(pair["monsterId"]), int(pair["hitzoneId"]))
        for zone in saved_zones:
            if shared is not None:
                for charge in range(1, common_max + 1):
                    source, label = shared
                    row = scenario_row(index, pair, "B", int(pair["monsterId"]), zone, charge,
                                       source, source, label, partition, sample,
                                       "all_eligible_saved_target_zones_no_shot_filter")
                    row["monsterName"] = monster_names[int(pair["monsterId"])]
                    rows.append(row)
            for charge in range(1, practical_max + 1):
                row = scenario_row(index, pair, "C", int(pair["monsterId"]), zone, charge,
                                   pair["elementalBuild"], pair["rawBuild"], "not_applicable", partition,
                                   sample, "all_eligible_saved_target_zones_no_shot_filter")
                row["monsterName"] = monster_names[int(pair["monsterId"])]
                rows.append(row)
    active_cells = {(pair["stage"], pair["shotType"]) for pair in context["pairs"]}
    for stage in STAGES:
        for family in FAMILIES:
            if (stage, family) not in active_cells:
                unavailable.append({
                    "sample": sample, "pairId": f"CELL_{stage}_{family}", "stage": stage, "family": family,
                    "profile": "all", "monsterId": "", "targetType": "all", "category": "A_B_C",
                    "availabilityStatus": "unavailable_no_elemental_bow_in_proxy",
                })
    for monster_id in sorted(set(context["splitMonsterIds"]) - set(context["monsterIds"])):
        unavailable.append({
            "sample": sample, "pairId": "POPULATION", "stage": "", "family": "", "profile": "all",
            "monsterId": monster_id, "targetType": "all", "category": "A_B_C",
            "availabilityStatus": "outside_published_i07_executable_population",
        })
    rows.sort(key=lambda row: row["scenarioId"])
    unavailable.sort(key=lambda row: (row["pairId"], str(row["monsterId"]), row["targetType"], row.get("category", "")))
    return rows, unavailable


def damage_by_charge(result: dict[str, Any]) -> dict[str, dict[str, float]]:
    return i07.damage_by_charge(result)


def simulate_pair(scenario: dict[str, Any], elemental_build: dict[str, Any], raw_build: dict[str, Any],
                  config: dict[str, Any], catalogs: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    return i07.simulate_pair(scenario, elemental_build, raw_build, config, catalogs)


def result_row(scenario: dict[str, Any], package: str, config: dict[str, Any],
               elemental: dict[str, Any], raw: dict[str, Any], model_hash: str,
               data_hashes: dict[str, str], source_file_hash: str) -> dict[str, Any]:
    row = i07.result_row(scenario, package, config, elemental, raw, model_hash, data_hashes)
    row["physicalHitzone"] = int(scenario["physicalHitzone"])
    row["configSourceFileSha256"] = source_file_hash
    return row


def numeric_values(rows: list[dict[str, Any]], key: str = "elementVsRawPct") -> list[float]:
    return [float(row[key]) for row in rows if row.get(key) is not None and row[key] != ""]


def summary(values: list[float | None]) -> dict[str, Any]:
    valid = [float(value) for value in values if value is not None]
    if not valid:
        return {"rows": 0, "unavailableRows": len(values), "wins": 0, "losses": 0, "ties": 0,
                "winRatePct": None, "lossRatePct": None, "tieRatePct": None,
                "mean": None, "median": None, "p10": None,
                "p90": None, "min": None, "max": None}
    wins = sum(value > 0 for value in valid)
    losses = sum(value < 0 for value in valid)
    ties = sum(value == 0 for value in valid)
    return {
        "rows": len(valid), "unavailableRows": len(values) - len(valid),
        "wins": wins, "losses": losses, "ties": ties,
        "winRatePct": round(wins / len(valid) * 100.0, 4),
        "lossRatePct": round(losses / len(valid) * 100.0, 4),
        "tieRatePct": round(ties / len(valid) * 100.0, 4),
        "mean": round(mean(valid), 4), "median": round(median(valid), 4),
        "p10": round(float(percentile(valid, 0.10)), 4),
        "p90": round(float(percentile(valid, 0.90)), 4),
        "min": round(min(valid), 4), "max": round(max(valid), 4),
    }


def grouped_rows(rows: list[dict[str, Any]], dimensions: tuple[str, ...]) -> list[dict[str, Any]]:
    groups: dict[tuple[Any, ...], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[tuple(row[key] for key in dimensions)].append(row)
    output = []
    for key, group in sorted(groups.items(), key=lambda item: tuple(str(value) for value in item[0])):
        item = dict(zip(dimensions, key))
        item.update(summary(numeric_values(group)))
        item["independentMonsterCount"] = len({row["monsterId"] for row in group})
        item["favorableLosses"] = sum(row["targetType"] == "favorable" and float(row["elementVsRawPct"]) < 0
                                      for row in group)
        item["favorableTies"] = sum(row["targetType"] == "favorable" and float(row["elementVsRawPct"]) == 0
                                    for row in group)
        item["excessiveAdvantages"] = sum(bool(row["excessiveAdvantage"]) for row in group)
        banded = [row for row in group if row["withinTargetBand"] is not None]
        item["withinBandRatePct"] = round(sum(bool(row["withinTargetBand"]) for row in banded) / len(banded) * 100.0, 4) if banded else None
        output.append(item)
    return output


def monster_unit_rows(rows: list[dict[str, Any]], include_band: bool = False,
                      include_category: bool = True, include_stage: bool = False) -> list[dict[str, Any]]:
    dimensions = ("package", "i05Partition")
    if include_category:
        dimensions += ("category",)
    if include_stage:
        dimensions += ("stage", "family", "element")
    dimensions += ("profile", "monsterId", "monsterName", "targetType")
    if include_band:
        dimensions += ("weaknessBand",)
    groups: dict[tuple[Any, ...], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[tuple(row[key] for key in dimensions)].append(row)
    output = []
    for key, group in sorted(groups.items(), key=lambda item: tuple(str(value) for value in item[0])):
        item = dict(zip(dimensions, key))
        if not include_stage:
            item["family"] = group[0]["family"]
            item["element"] = group[0]["element"]
            item["stagesPresent"] = sorted({row["stage"] for row in group})
        values = numeric_values(group)
        stats = summary(values)
        item.update(stats)
        item["scenarioRows"] = len(group)
        item["independentMonsterCount"] = 1
        item["monsterMedianPP"] = stats["median"]
        item["monsterMeanPP"] = stats["mean"]
        item["monsterP10PP"] = stats["p10"]
        item["monsterP90PP"] = stats["p90"]
        item["monsterWinMass"] = round(stats["wins"] / stats["rows"], 6) if stats["rows"] else None
        item["monsterHasAnyLoss"] = any(value < 0 for value in values) if values else None
        item["monsterHasAnyTie"] = any(value == 0 for value in values) if values else None
        item["monsterMedianDefeat"] = stats["median"] < 0 if stats["median"] is not None else None
        item["monsterMedianTie"] = stats["median"] == 0 if stats["median"] is not None else None
        item["monsterHasAnyExcessiveAdvantage"] = any(bool(row["excessiveAdvantage"]) for row in group)
        stage_values: dict[str, list[float]] = defaultdict(list)
        for row in group:
            stage_values[row["stage"]].append(float(row["elementVsRawPct"]))
        item["monsterMedianPPByStage"] = {
            stage: round(median(stage_values[stage]), 4) for stage in sorted(stage_values)
        }
        bands = sorted({row["weaknessBand"] for row in group})
        item["weaknessBandsPresent"] = bands
        item["weaknessBandCounts"] = {band: sum(row["weaknessBand"] == band for row in group) for band in bands}
        favorable = [row for row in group if row["targetType"] == "favorable"]
        if favorable:
            item["belowBandRate"] = round(sum(float(row["elementVsRawPct"]) < TARGET_BANDS[row["weaknessBand"]][0]
                                               for row in favorable) / len(favorable), 6)
            item["excessiveRate"] = round(sum(bool(row["excessiveAdvantage"]) for row in favorable) / len(favorable), 6)
        else:
            item["belowBandRate"] = None
            item["excessiveRate"] = None
        if len(bands) == 1 and bands[0] in TARGET_BANDS and stats["median"] is not None:
            item["monsterMedianExcessiveAdvantage"] = stats["median"] > TARGET_BANDS[bands[0]][1] + 5.0
        else:
            item["monsterMedianExcessiveAdvantage"] = None
        item["weightingRule"] = "one_equal_weight_per_monster_within_profile_and_target"
        output.append(item)
    return output


def weighted_grouped_rows(monster_rows: list[dict[str, Any]], dimensions: tuple[str, ...]) -> list[dict[str, Any]]:
    groups: dict[tuple[Any, ...], list[dict[str, Any]]] = defaultdict(list)
    for row in monster_rows:
        groups[tuple(row[key] for key in dimensions)].append(row)
    output = []
    for key, group in sorted(groups.items(), key=lambda item: tuple(str(value) for value in item[0])):
        item = dict(zip(dimensions, key))
        values = [row["monsterMedianPP"] for row in group]
        stats = summary(values)
        item.update(stats)
        item["monsterCount"] = stats["rows"]
        item["independentMonsterCount"] = len({row["monsterId"] for row in group})
        item["scenarioRows"] = sum(row["scenarioRows"] for row in group)
        item["meanOfMonsterMediansPP"] = stats["mean"]
        item["monsterWeightedMedianPP"] = stats["median"]
        item["monstersWithMedianDefeat"] = sum(row["monsterMedianDefeat"] is True for row in group)
        item["monstersWithMedianDefeatPct"] = round(item["monstersWithMedianDefeat"] / stats["rows"] * 100.0, 4) if stats["rows"] else None
        item["monstersWithMedianTie"] = sum(row["monsterMedianTie"] is True for row in group)
        item["monstersWithMedianTiePct"] = round(item["monstersWithMedianTie"] / stats["rows"] * 100.0, 4) if stats["rows"] else None
        item["monstersWithAnyLoss"] = sum(row["monsterHasAnyLoss"] is True for row in group)
        item["monstersWithAnyLossPct"] = round(item["monstersWithAnyLoss"] / stats["rows"] * 100.0, 4) if stats["rows"] else None
        item["monstersWithAnyTie"] = sum(row["monsterHasAnyTie"] is True for row in group)
        item["monstersWithAnyTiePct"] = round(item["monstersWithAnyTie"] / stats["rows"] * 100.0, 4) if stats["rows"] else None
        item["monstersWithAnyExcessiveAdvantage"] = sum(row["monsterHasAnyExcessiveAdvantage"] is True for row in group)
        item["monstersWithAnyExcessiveAdvantagePct"] = round(item["monstersWithAnyExcessiveAdvantage"] / stats["rows"] * 100.0, 4) if stats["rows"] else None
        item["excessiveAdvantages"] = item["monstersWithAnyExcessiveAdvantage"]
        excessive_medians = [row["monsterMedianExcessiveAdvantage"] for row in group
                             if row["monsterMedianExcessiveAdvantage"] is not None]
        item["monstersWithMedianExcessiveAdvantage"] = sum(excessive_medians)
        item["monstersWithMedianExcessiveAdvantagePct"] = round(sum(excessive_medians) / len(excessive_medians) * 100.0, 4) if excessive_medians else None
        item["weightingRule"] = "one_equal_weight_per_monster_within_profile_and_target"
        output.append(item)
    return output


def package_metrics_scenario(rows: list[dict[str, Any]], package: str,
                             partition: str = "calibration") -> dict[str, Any]:
    selected = [row for row in rows if row["package"] == package and row["i05Partition"] == partition
                and row["category"] in {"A", "B"}]
    favorable = [row for row in selected if row["targetType"] == "favorable"]
    neutral = [row for row in selected if row["targetType"] == "neutral"]
    resistant = [row for row in selected if row["targetType"] == "resistant"]
    favorable_values = numeric_values(favorable)
    neutral_values = numeric_values(neutral)
    resistant_values = numeric_values(resistant)
    profile_groups: dict[str, list[float]] = defaultdict(list)
    stage_groups: dict[str, list[float]] = defaultdict(list)
    monster_wins: dict[int, int] = defaultdict(int)
    for row in favorable:
        value = float(row["elementVsRawPct"])
        profile_groups[row["profile"]].append(value)
        stage_groups[row["stage"]].append(value)
        if value > 0:
            monster_wins[int(row["monsterId"])] += 1
    profile_medians = [median(values) for values in profile_groups.values() if values]
    stage_medians = [median(values) for values in stage_groups.values() if values]
    loss_rate = sum(value < 0 for value in favorable_values) / len(favorable_values) if favorable_values else None
    excessive_rate = (sum(bool(row["excessiveAdvantage"]) for row in favorable) / len(favorable)
                      if favorable else None)
    below_band_rate = (sum(float(row["elementVsRawPct"]) < TARGET_BANDS[row["weaknessBand"]][0]
                           for row in favorable) / len(favorable) if favorable else None)
    neutral_elemental_win_rate = sum(value > 0 for value in neutral_values) / len(neutral_values) if neutral_values else None
    resistant_elemental_win_rate = (sum(value > 0 for value in resistant_values) / len(resistant_values)
                                    if resistant_values else None)
    neutral_raw_win_rate = sum(value < 0 for value in neutral_values) / len(neutral_values) if neutral_values else None
    resistant_raw_win_rate = (sum(value < 0 for value in resistant_values) / len(resistant_values)
                              if resistant_values else None)
    profile_spread = max(profile_medians) - min(profile_medians) if profile_medians else None
    stage_spread = max(stage_medians) - min(stage_medians) if stage_medians else None
    total_wins = sum(monster_wins.values())
    max_monster_share = max(monster_wins.values()) / total_wins if total_wins else None
    score = None
    if all(value is not None for value in (loss_rate, excessive_rate, below_band_rate,
                                           neutral_elemental_win_rate, resistant_elemental_win_rate,
                                           profile_spread, stage_spread, max_monster_share)):
        score = (40.0 * loss_rate + 25.0 * excessive_rate + 15.0 * below_band_rate
                 + 10.0 * neutral_elemental_win_rate + 10.0 * resistant_elemental_win_rate
                 + 0.20 * profile_spread + 0.10 * stage_spread
                 + 10.0 * max(0.0, max_monster_share - 0.25))
    gates = {
        "favorableLossRateLe5Pct": loss_rate is not None and loss_rate <= 0.05,
        "favorableExcessiveRateLe5Pct": excessive_rate is not None and excessive_rate <= 0.05,
        "neutralRawWinRateGe50Pct": neutral_raw_win_rate is not None and neutral_raw_win_rate >= 0.50,
        "resistantRawWinRateGe50Pct": resistant_raw_win_rate is not None and resistant_raw_win_rate >= 0.50,
        "profileMedianSpreadLe20PP": profile_spread is not None and profile_spread <= 20.0,
        "stageMedianSpreadLe20PP": stage_spread is not None and stage_spread <= 20.0,
        "maxMonsterWinShareLe25Pct": max_monster_share is not None and max_monster_share <= 0.25,
        "all15ProfilesPresent": len(profile_groups) == 15,
        "all10ActiveCellsPresent": len({(row["stage"], row["family"]) for row in selected}) == 10,
    }
    return {
        "package": package, "partition": partition, "analysisLevel": "scenario",
        "objectiveScoreLowerBetter": round(score, 4) if score is not None else None,
        "favorableLossRatePct": round(loss_rate * 100.0, 4) if loss_rate is not None else None,
        "favorableExcessiveRatePct": round(excessive_rate * 100.0, 4) if excessive_rate is not None else None,
        "favorableBelowBandRatePct": round(below_band_rate * 100.0, 4) if below_band_rate is not None else None,
        "neutralElementalWinRatePct": round(neutral_elemental_win_rate * 100.0, 4) if neutral_elemental_win_rate is not None else None,
        "resistantElementalWinRatePct": round(resistant_elemental_win_rate * 100.0, 4) if resistant_elemental_win_rate is not None else None,
        "neutralRawWinRatePct": round(neutral_raw_win_rate * 100.0, 4) if neutral_raw_win_rate is not None else None,
        "resistantRawWinRatePct": round(resistant_raw_win_rate * 100.0, 4) if resistant_raw_win_rate is not None else None,
        "neutralTieRatePct": summary(neutral_values)["tieRatePct"],
        "resistantTieRatePct": summary(resistant_values)["tieRatePct"],
        "profileMedianSpreadPP": round(profile_spread, 4) if profile_spread is not None else None,
        "stageMedianSpreadPP": round(stage_spread, 4) if stage_spread is not None else None,
        "maxMonsterWinSharePct": round(max_monster_share * 100.0, 4) if max_monster_share is not None else None,
        "meetsSimulationGates": all(gates.values()), "failedGates": [key for key, value in gates.items() if not value],
        "gates": gates, "favorable": summary(favorable_values),
        "neutral": summary(neutral_values), "resistant": summary(resistant_values),
        "favorableIndependentMonsterCount": len({row["monsterId"] for row in favorable}),
    }


def package_metrics_monster(rows: list[dict[str, Any]], package: str,
                            partition: str = "calibration",
                            units: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    selected = [row for row in rows if row["package"] == package and row["i05Partition"] == partition
                and row["category"] in {"A", "B"}]
    if units is None:
        units = monster_unit_rows(selected, include_category=False)
    else:
        units = [row for row in units if row["package"] == package and row["i05Partition"] == partition
                 and row.get("category", "A_B_selection") in {"A", "B", "A_B_selection"}]
    favorable = [row for row in units if row["targetType"] == "favorable"]
    neutral = [row for row in units if row["targetType"] == "neutral"]
    resistant = [row for row in units if row["targetType"] == "resistant"]
    favorable_values = [row["monsterMedianPP"] for row in favorable]
    profile_groups: dict[str, list[float]] = defaultdict(list)
    stage_groups: dict[str, list[float]] = defaultdict(list)
    for row in favorable:
        if row["monsterMedianPP"] is not None:
            profile_groups[row["profile"]].append(row["monsterMedianPP"])
            for stage, value in row["monsterMedianPPByStage"].items():
                stage_groups[stage].append(value)
    profile_medians = [median(values) for values in profile_groups.values() if values]
    stage_medians = [median(values) for values in stage_groups.values() if values]
    loss_flags = [row["monsterMedianDefeat"] for row in favorable]
    tie_flags = [row["monsterMedianTie"] for row in favorable]
    excessive_flags = [row["monsterHasAnyExcessiveAdvantage"] for row in favorable]
    below_rates = [row["belowBandRate"] for row in favorable]
    loss_rate = mean(loss_flags) if loss_flags and all(value is not None for value in loss_flags) else None
    tie_rate = mean(tie_flags) if tie_flags and all(value is not None for value in tie_flags) else None
    excessive_rate = mean(excessive_flags) if excessive_flags else None
    below_band_rate = mean(below_rates) if below_rates and all(value is not None for value in below_rates) else None
    neutral_values = [row["monsterMedianPP"] for row in neutral]
    resistant_values = [row["monsterMedianPP"] for row in resistant]
    neutral_elemental_win_rate = mean(value > 0 for value in neutral_values) if neutral_values and all(value is not None for value in neutral_values) else None
    resistant_elemental_win_rate = mean(value > 0 for value in resistant_values) if resistant_values and all(value is not None for value in resistant_values) else None
    neutral_raw_win_rate = mean(value < 0 for value in neutral_values) if neutral_values and all(value is not None for value in neutral_values) else None
    resistant_raw_win_rate = mean(value < 0 for value in resistant_values) if resistant_values and all(value is not None for value in resistant_values) else None
    profile_spread = max(profile_medians) - min(profile_medians) if profile_medians else None
    stage_spread = max(stage_medians) - min(stage_medians) if stage_medians else None
    monster_win_mass: dict[int, float] = defaultdict(float)
    for row in favorable:
        if row["monsterWinMass"] is not None:
            monster_win_mass[int(row["monsterId"])] += float(row["monsterWinMass"])
    win_masses = list(monster_win_mass.values())
    total_win_mass = sum(win_masses)
    max_monster_share = max(win_masses) / total_win_mass if total_win_mass else None
    score = None
    if all(value is not None for value in (loss_rate, excessive_rate, below_band_rate,
                                           neutral_elemental_win_rate, resistant_elemental_win_rate,
                                           profile_spread, stage_spread, max_monster_share)):
        score = (40.0 * loss_rate + 25.0 * excessive_rate + 15.0 * below_band_rate
                 + 10.0 * neutral_elemental_win_rate + 10.0 * resistant_elemental_win_rate
                 + 0.20 * profile_spread + 0.10 * stage_spread
                 + 10.0 * max(0.0, max_monster_share - 0.25))
    gates = {
        "favorableLossRateLe5Pct": loss_rate is not None and loss_rate <= 0.05,
        "favorableExcessiveRateLe5Pct": excessive_rate is not None and excessive_rate <= 0.05,
        "neutralRawWinRateGe50Pct": neutral_raw_win_rate is not None and neutral_raw_win_rate >= 0.50,
        "resistantRawWinRateGe50Pct": resistant_raw_win_rate is not None and resistant_raw_win_rate >= 0.50,
        "profileMedianSpreadLe20PP": profile_spread is not None and profile_spread <= 20.0,
        "stageMedianSpreadLe20PP": stage_spread is not None and stage_spread <= 20.0,
        "maxMonsterWinShareLe25Pct": max_monster_share is not None and max_monster_share <= 0.25,
        "all15ProfilesPresent": len(profile_groups) == 15,
        "all10ActiveCellsPresent": len({(row["stage"], row["family"]) for row in selected}) == 10,
    }
    return {
        "package": package, "partition": partition, "analysisLevel": "monster_weighted",
        "weightingRule": "one_equal_weight_per_monster_within_profile_and_target",
        "objectiveScoreLowerBetter": round(score, 4) if score is not None else None,
        "favorableLossRatePct": round(loss_rate * 100.0, 4) if loss_rate is not None else None,
        "favorableTieRatePct": round(tie_rate * 100.0, 4) if tie_rate is not None else None,
        "favorableExcessiveRatePct": round(excessive_rate * 100.0, 4) if excessive_rate is not None else None,
        "favorableBelowBandRatePct": round(below_band_rate * 100.0, 4) if below_band_rate is not None else None,
        "neutralElementalWinRatePct": round(neutral_elemental_win_rate * 100.0, 4) if neutral_elemental_win_rate is not None else None,
        "resistantElementalWinRatePct": round(resistant_elemental_win_rate * 100.0, 4) if resistant_elemental_win_rate is not None else None,
        "neutralRawWinRatePct": round(neutral_raw_win_rate * 100.0, 4) if neutral_raw_win_rate is not None else None,
        "resistantRawWinRatePct": round(resistant_raw_win_rate * 100.0, 4) if resistant_raw_win_rate is not None else None,
        "neutralTieRatePct": round(mean(value == 0 for value in neutral_values) * 100.0, 4) if neutral_values and all(value is not None for value in neutral_values) else None,
        "resistantTieRatePct": round(mean(value == 0 for value in resistant_values) * 100.0, 4) if resistant_values and all(value is not None for value in resistant_values) else None,
        "profileMedianSpreadPP": round(profile_spread, 4) if profile_spread is not None else None,
        "stageMedianSpreadPP": round(stage_spread, 4) if stage_spread is not None else None,
        "maxMonsterWinSharePct": round(max_monster_share * 100.0, 4) if max_monster_share is not None else None,
        "meetsSimulationGates": all(gates.values()),
        "failedGates": [key for key, value in gates.items() if not value], "gates": gates,
        "favorable": summary(favorable_values), "neutral": summary([row["monsterMedianPP"] for row in neutral]),
        "resistant": summary([row["monsterMedianPP"] for row in resistant]),
        "favorableIndependentMonsterCount": len({row["monsterId"] for row in favorable}),
        "favorableMonsterProfileUnits": len(favorable),
        "favorableScenarioRows": sum(row["scenarioRows"] for row in favorable),
        "favorableMonstersWithAnyLossPct": round(sum(row["monsterHasAnyLoss"] is True for row in favorable) / len(favorable) * 100.0, 4) if favorable else None,
        "favorableMonstersWithAnyTiePct": round(sum(row["monsterHasAnyTie"] is True for row in favorable) / len(favorable) * 100.0, 4) if favorable else None,
        "favorableMonstersWithAnyExcessiveAdvantagePct": round(sum(row["monsterHasAnyExcessiveAdvantage"] is True for row in favorable) / len(favorable) * 100.0, 4) if favorable else None,
    }


def package_comparison_rows(rows: list[dict[str, Any]], sample: str) -> list[dict[str, Any]]:
    output = []
    selection_rows = [row for row in rows if row["category"] in {"A", "B"}]
    units = monster_unit_rows(selection_rows, include_category=False)
    for package in PACKAGE_ORDER:
        for partition in ("calibration", "validation_exploratory"):
            weighted = package_metrics_monster(rows, package, partition, units)
            scenario = package_metrics_scenario(rows, package, partition)
            practical = [row for row in rows if row["package"] == package and row["i05Partition"] == partition
                         and row["category"] == "C"]
            practical_stats = summary(numeric_values(practical))
            flat = {
                "sample": sample, "package": package, "partition": partition,
                "selectionBasis": "monster_weighted_median",
                "objectiveScoreLowerBetter": weighted["objectiveScoreLowerBetter"],
                "scenarioObjectiveScoreLowerBetter": scenario["objectiveScoreLowerBetter"],
                "favorableLossRatePct": weighted["favorableLossRatePct"],
                "scenarioFavorableLossRatePct": scenario["favorableLossRatePct"],
                "favorableTieRatePct": weighted["favorableTieRatePct"],
                "scenarioFavorableTieRatePct": scenario["favorable"]["tieRatePct"],
                "favorableExcessiveRatePct": weighted["favorableExcessiveRatePct"],
                "scenarioFavorableExcessiveRatePct": scenario["favorableExcessiveRatePct"],
                "favorableBelowBandRatePct": weighted["favorableBelowBandRatePct"],
                "neutralElementalWinRatePct": weighted["neutralElementalWinRatePct"],
                "scenarioNeutralElementalWinRatePct": scenario["neutralElementalWinRatePct"],
                "neutralRawWinRatePct": weighted["neutralRawWinRatePct"],
                "scenarioNeutralRawWinRatePct": scenario["neutralRawWinRatePct"],
                "neutralTieRatePct": weighted["neutralTieRatePct"],
                "scenarioNeutralTieRatePct": scenario["neutral"]["tieRatePct"],
                "resistantElementalWinRatePct": weighted["resistantElementalWinRatePct"],
                "scenarioResistantElementalWinRatePct": scenario["resistantElementalWinRatePct"],
                "resistantRawWinRatePct": weighted["resistantRawWinRatePct"],
                "scenarioResistantRawWinRatePct": scenario["resistantRawWinRatePct"],
                "resistantTieRatePct": weighted["resistantTieRatePct"],
                "scenarioResistantTieRatePct": scenario["resistant"]["tieRatePct"],
                "profileMedianSpreadPP": weighted["profileMedianSpreadPP"],
                "scenarioProfileMedianSpreadPP": scenario["profileMedianSpreadPP"],
                "stageMedianSpreadPP": weighted["stageMedianSpreadPP"],
                "scenarioStageMedianSpreadPP": scenario["stageMedianSpreadPP"],
                "maxMonsterWinSharePct": weighted["maxMonsterWinSharePct"],
                "meetsSimulationGates": weighted["meetsSimulationGates"],
                "meetsScenarioGates": scenario["meetsSimulationGates"],
                "failedGates": weighted["failedGates"], "gates": weighted["gates"],
                "scenarioFailedGates": scenario["failedGates"], "scenarioGates": scenario["gates"],
                "favorableMonsterCount": weighted["favorable"]["rows"],
                "favorableIndependentMonsterCount": weighted["favorableIndependentMonsterCount"],
                "favorableMonsterProfileUnits": weighted["favorableMonsterProfileUnits"],
                "favorableScenarioRows": weighted["favorableScenarioRows"],
                "favorableMedianPP": weighted["favorable"]["median"],
                "favorableP10PP": weighted["favorable"]["p10"],
                "favorableP90PP": weighted["favorable"]["p90"],
                "favorableMeanOfMonsterMediansPP": weighted["favorable"]["mean"],
                "favorableMonstersWithAnyLossPct": weighted["favorableMonstersWithAnyLossPct"],
                "favorableMonstersWithAnyTiePct": weighted["favorableMonstersWithAnyTiePct"],
                "favorableMonstersWithAnyExcessiveAdvantagePct": weighted["favorableMonstersWithAnyExcessiveAdvantagePct"],
                "scenarioFavorableRows": scenario["favorable"]["rows"],
                "scenarioFavorableWins": scenario["favorable"]["wins"],
                "scenarioFavorableLosses": scenario["favorable"]["losses"],
                "scenarioFavorableTies": scenario["favorable"]["ties"],
                "scenarioFavorableWinRatePct": scenario["favorable"]["winRatePct"],
                "scenarioFavorableMedianPP": scenario["favorable"]["median"],
                "scenarioFavorableP10PP": scenario["favorable"]["p10"],
                "scenarioFavorableP90PP": scenario["favorable"]["p90"],
                "practicalC_meanPP": practical_stats["mean"],
                "practicalC_winRatePct": practical_stats["winRatePct"],
                "practicalC_rows": practical_stats["rows"],
                "selectionUse": "candidate_selection" if partition == "calibration" else "exploratory_not_independent",
            }
            output.append(flat)
    return output


def comparison_rows(rows: list[dict[str, Any]], sample: str,
                    monster_rows: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    output = []
    dimensions = ("package", "i05Partition", "category", "targetType")
    for row in grouped_rows(rows, dimensions):
        row["analysisLevel"] = "scenario"
        row["sample"] = sample
        output.append(row)
    units = monster_rows if monster_rows is not None else monster_unit_rows(rows)
    for row in weighted_grouped_rows(units, dimensions):
        row["analysisLevel"] = "monster_weighted"
        row["sample"] = sample
        output.append(row)
    return output


def charge_summary(rows: list[dict[str, Any]], sample: str) -> list[dict[str, Any]]:
    groups: dict[tuple[Any, ...], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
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
            item["elementVsRawPct"] = pct(elemental["total"], raw["total"])
            item["elementalWin"] = elemental["total"] > raw["total"]
            groups[(row["package"], row["i05Partition"], row["category"], row["stage"],
                    row["family"], row["element"], row["targetType"], charge)].append(item)
    output = []
    for key, group in sorted(groups.items(), key=lambda item: tuple(str(value) for value in item[0])):
        item = dict(zip(("package", "i05Partition", "category", "stage", "family", "element", "targetType", "charge"), key))
        item.update(summary(numeric_values(group)))
        item["independentMonsterCount"] = len({row["monsterId"] for row in group})
        item["sample"] = sample
        output.append(item)
    return output


def hitzone_audit(context: dict[str, Any]) -> dict[str, Any]:
    zones: dict[int, dict[str, Any]] = {}
    duplicates = 0
    for zone in context["catalogs"]["hitzones"]:
        zone_id = int(zone["id_hitzona"])
        if zone_id in zones:
            duplicates += 1
        if int(zone["id_monstruo"]) not in context["monsterIds"] or zone["estado_tabla"] != "A":
            continue
        if int(zone.get("nombre_resuelto", 0) or 0) != 1 or int(zone.get("es_slot_interno", 0) or 0):
            continue
        zones[zone_id] = zone
    low = [zone for zone in zones.values() if int(zone["disparo"] or 0) < 45]
    columns = {"Fuego": "fuego", "Agua": "agua", "Hielo": "hielo", "Trueno": "trueno", "Dragon": "dragon"}
    by_element = {element: sum(int(zone.get(column, 0) or 0) >= 15 for zone in low)
                  for element, column in columns.items()}
    unique_favorable_low = sum(any(int(zone.get(column, 0) or 0) >= 15 for column in columns.values())
                               for zone in low)
    monsters_favorable_low = len({int(zone["id_monstruo"]) for zone in low
                                  if any(int(zone.get(column, 0) or 0) >= 15 for column in columns.values())})
    actual = {
        "eligibleAll": len(zones),
        "eligibleI07ShotGe45": sum(int(zone["disparo"] or 0) >= 45 for zone in zones.values()),
        "excludedShotLt45": len(low),
        "excludedFavorableRecordsByElement": by_element,
        "excludedFavorableUniqueZones": unique_favorable_low,
        "monstersWithExcludedFavorable": monsters_favorable_low,
    }
    expected = {
        "eligibleAll": 538, "eligibleI07ShotGe45": 136, "excludedShotLt45": 402,
        "excludedFavorableRecordsByElement": {"Fuego": 124, "Agua": 92, "Hielo": 94, "Trueno": 142, "Dragon": 83},
        "excludedFavorableUniqueZones": 282, "monstersWithExcludedFavorable": 74,
    }
    return {
        "actual": actual, "expectedDirective": expected, "matchesDirective": actual == expected,
        "splitIdsAfterExclusions": len(context["splitMonsterIds"]),
        "publishedExecutableMonsterCount": len(context["monsterIds"]),
        "nonExecutableSplitMonsterIds": sorted(set(context["splitMonsterIds"]) - set(context["monsterIds"])),
        "duplicateHitzoneRowsInCatalog": duplicates,
        "physicalHitzoneField": "disparo", "elementHitzoneRule": "column_for_weapon_element",
    }


def load_result_rows(path: Path) -> list[dict[str, Any]]:
    boolean_fields = {"elementalWin", "withinTargetBand", "excessiveAdvantage", "runtimeFullVectorEquivalent"}
    integer_fields = {"monsterId", "hitzoneId", "charge", "elementalWeaponLevelId", "rawWeaponLevelId",
                      "elementalModelWeaponLevelId", "rawModelWeaponLevelId", "shotsPerTest",
                      "shotHitzone", "physicalHitzone", "elementHitzone"}
    float_fields = {"elementVsRawPct", "elementalPhysical60", "elementalElement60", "elementalTotal60",
                    "rawPhysical60", "rawElement60", "rawTotal60", "distanceMultiplier", "questMultiplier",
                    "physicalDifference60", "elementDifference60", "physicalContributionPP", "elementContributionPP",
                    "elementalWeaponRaw", "elementalWeaponElement", "rawWeaponRaw", "rawWeaponElement",
                    "elementalAffinity", "rawAffinity", "effectiveRawFactor", "effectiveElementOffset"}
    json_fields = {"elementalDamageByCharge", "rawDamageByCharge"}
    rows = []
    for source in read_csv(path):
        row = dict(source)
        for key in boolean_fields:
            row[key] = None if row.get(key, "") == "" else row.get(key) == "True"
        for key in integer_fields:
            row[key] = int(row[key]) if row.get(key) else None
        for key in float_fields:
            row[key] = float(row[key]) if row.get(key) else None
        for key in json_fields:
            row[key] = json.loads(row[key]) if row.get(key) else {}
        rows.append(row)
    return rows


def validate_results(scenarios: list[dict[str, Any]], results: list[dict[str, Any]],
                     packages: dict[str, dict[str, Any]] | None = None) -> None:
    if packages is None:
        packages = make_packages(load_context()["parameters"])
    expected_configs = {name: canonical_hash(config) for name, config in packages.items()}
    expected_sources = {"V03_BASELINE": expected_configs["V03_BASELINE"], **{
        name: EXPECTED_HASHES[I07 / filename] for name, filename in PACKAGE_FILES.items()
    }}
    expected_model = EXPECTED_HASHES[MODEL_V5]
    expected_input_data = EXPECTED_HASHES[cal.WEAPON_DB]
    scenario_ids = {row["scenarioId"] for row in scenarios}
    if len(scenario_ids) != len(scenarios):
        raise RuntimeError("Hay escenarios duplicados.")
    expected_keys = {(scenario_id, package) for scenario_id in scenario_ids for package in PACKAGE_ORDER}
    if len(results) != len(expected_keys):
        raise RuntimeError("El número de resultados no corresponde a escenarios × paquetes.")
    by_id = {row["scenarioId"]: row for row in scenarios}
    immutable_fields = (
        "sample", "category", "pairId", "stage", "family", "element", "profile", "monsterId",
        "hitzoneId", "part", "shotHitzone", "physicalHitzone", "elementHitzone", "weaknessBand",
        "targetType", "charge", "sequence", "coatingMode", "shotsPerTest", "distanceMultiplier",
        "questMultiplier", "elementalWeaponLevelId", "rawWeaponLevelId", "elementalBuildSource",
        "rawBuildSource", "buildEquivalenceStatus", "causalWeaponEvidence", "i05Partition",
        "independentUnitId", "dependencyMonsterGroup", "dependencyWeaponGroup", "dependencyHitzoneGroup",
        "dependencyGroupId", "availabilityStatus", "selectionRule",
    )
    seen: set[tuple[str, str]] = set()
    raw_signatures: dict[str, tuple[Any, ...]] = {}
    for row in results:
        key = (row["scenarioId"], row["package"])
        if key in seen:
            raise RuntimeError(f"Resultado duplicado: {key}")
        seen.add(key)
        package = row["package"]
        if package not in expected_configs:
            raise RuntimeError(f"Paquete desconocido: {key}")
        expected_provenance = {
            "configSha256": expected_configs[package], "modelSha256": expected_model,
            "configSourceFileSha256": expected_sources[package], "inputDataSha256": expected_input_data,
        }
        for field, expected in expected_provenance.items():
            if row.get(field) != expected:
                raise RuntimeError(f"Procedencia {field} incorrecta en {key}")
        scenario = by_id.get(row["scenarioId"])
        if scenario is None:
            raise RuntimeError(f"Resultado sin escenario: {row['scenarioId']}")
        for field in immutable_fields:
            if row.get(field) != scenario.get(field):
                raise RuntimeError(f"Metadato {field} alterado en {key}")
        if str(row["elementalModelWeaponLevelId"]) != str(scenario["elementalWeaponLevelId"]):
            raise RuntimeError(f"Identidad elemental incorrecta: {key}")
        if str(row["rawModelWeaponLevelId"]) != str(scenario["rawWeaponLevelId"]):
            raise RuntimeError(f"Identidad Raw incorrecta: {key}")
        for side in ("elemental", "raw"):
            physical = row[f"{side}Physical60"]
            element = row[f"{side}Element60"]
            total = row[f"{side}Total60"]
            if any(not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0
                   for value in (physical, element, total)):
                raise RuntimeError(f"Componente no finito o negativo en {key}: {side}")
            by_charge = row[f"{side}DamageByCharge"]
            for component in ("physical", "element", "total"):
                charge_sum = sum(float(item[component]) for item in by_charge.values())
                if not math.isclose(charge_sum, row[f"{side}{component.title()}60"],
                                    rel_tol=0.0, abs_tol=0.05):
                    raise RuntimeError(f"Daño por carga no concilia en {key}: {side}/{component}")
        advantage = row["elementVsRawPct"]
        if row["rawTotal60"] > 0 and (not isinstance(advantage, (int, float)) or not math.isfinite(advantage)):
            raise RuntimeError(f"Ventaja porcentual no finita en {key}")
        if row["elementalWin"] != (row["elementalTotal60"] > row["rawTotal60"]):
            raise RuntimeError(f"Victoria elemental inconsistente en {key}")
        raw_signature = (
            row["rawPhysical60"], row["rawElement60"], row["rawTotal60"],
            canonical_hash(row["rawDamageByCharge"]), row["rawModelWeaponLevelId"],
            row["rawActiveSkillSignature"],
        )
        previous = raw_signatures.setdefault(row["scenarioId"], raw_signature)
        if previous != raw_signature:
            raise RuntimeError(f"Raw no es invariante entre paquetes: {key}")
        if row["category"] == "B" and (not row["runtimeFullVectorEquivalent"]
                                       or row["elementalActiveSkillSignature"] != row["rawActiveSkillSignature"]):
            raise RuntimeError(f"Build B no equivalente: {key}")
        if row["category"] == "C" and row["causalWeaponEvidence"] != "no_practical_choice":
            raise RuntimeError(f"Categoría C marcada como causal: {key}")
    if seen != expected_keys:
        missing = sorted(expected_keys - seen)[:5]
        extra = sorted(seen - expected_keys)[:5]
        raise RuntimeError(f"Conjunto de resultados incorrecto; faltantes={missing}, extra={extra}")


def scenario_identity(row: dict[str, Any]) -> tuple[str, str, int, int, int]:
    return (str(row["category"]), str(row["pairId"]), int(row["monsterId"]),
            int(row["hitzoneId"]), int(row["charge"]))


def _comparison_scope(rows: list[dict[str, Any]], scope: str) -> list[dict[str, Any]]:
    if scope == "A_B_selection":
        return [row for row in rows if row["category"] in {"A", "B"}]
    return [row for row in rows if row["category"] == scope]


def _comparison_metric_values(metrics: dict[str, Any], rows: list[dict[str, Any]],
                              analysis_level: str) -> dict[str, Any]:
    favorable = metrics["favorable"]
    unit_name = "monsterUnits" if analysis_level == "monster_weighted" else "scenarioRows"
    return {
        "scenarioRows": len(rows),
        "favorableScenarioRows": sum(row["targetType"] == "favorable" for row in rows),
        "favorableMonsterProfileUnits": metrics.get("favorableMonsterProfileUnits")
        if analysis_level == "monster_weighted" else None,
        "independentMonsterCount": len({row["monsterId"] for row in rows}),
        "favorableIndependentMonsterCount": metrics.get("favorableIndependentMonsterCount",
                                                          len({row["monsterId"] for row in rows if row["targetType"] == "favorable"})),
        "favorableWins": favorable["wins"], "favorableLosses": favorable["losses"],
        "favorableTies": favorable["ties"],
        "favorableWinRatePct": favorable["winRatePct"],
        "favorableLossRatePct": metrics["favorableLossRatePct"],
        "favorableTieRatePct": metrics.get("favorableTieRatePct", favorable["tieRatePct"]),
        "favorableMedianPP": favorable["median"], "favorableMeanPP": favorable["mean"],
        "favorableP10PP": favorable["p10"], "favorableP90PP": favorable.get("p90"),
        "favorableMinPP": favorable["min"], "favorableMaxPP": favorable["max"],
        "favorableExcessiveRatePct": metrics["favorableExcessiveRatePct"],
        "favorableBelowBandRatePct": metrics["favorableBelowBandRatePct"],
        "neutralElementalWinRatePct": metrics["neutralElementalWinRatePct"],
        "neutralRawWinRatePct": metrics["neutralRawWinRatePct"],
        "neutralTieRatePct": metrics.get("neutralTieRatePct", metrics["neutral"]["tieRatePct"]),
        "resistantElementalWinRatePct": metrics["resistantElementalWinRatePct"],
        "resistantRawWinRatePct": metrics["resistantRawWinRatePct"],
        "resistantTieRatePct": metrics.get("resistantTieRatePct", metrics["resistant"]["tieRatePct"]),
        "profileMedianSpreadPP": metrics["profileMedianSpreadPP"],
        "stageMedianSpreadPP": metrics["stageMedianSpreadPP"],
        "maxMonsterWinSharePct": metrics["maxMonsterWinSharePct"],
        "objectiveScoreLowerBetter": metrics["objectiveScoreLowerBetter"],
        "meetsSimulationGates": metrics["meetsSimulationGates"],
        "analysisUnit": unit_name,
    }


def _delta(a: Any, b: Any) -> float | None:
    return round(float(b) - float(a), 4) if isinstance(a, (int, float)) and isinstance(b, (int, float)) else None


def comparison_i07_i08_rows(i07_rows: list[dict[str, Any]], all_rows: list[dict[str, Any]],
                            representative_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    i07_map = {(row["package"], scenario_identity(row)): row for row in i07_rows}
    rep_map = {(row["package"], scenario_identity(row)): row for row in representative_rows}
    all_map = {(row["package"], scenario_identity(row)): row for row in all_rows}
    if len(i07_map) != len(i07_rows) or len(rep_map) != len(representative_rows) or len(all_map) != len(all_rows):
        raise RuntimeError("Hay identidades duplicadas en la comparación I07/I08.")
    matched_all_keys = set(i07_map) & set(all_map)
    missing_all = set(i07_map) - matched_all_keys
    if missing_all:
        raise RuntimeError(f"ALL no cubre todos los escenarios I07; faltantes={sorted(missing_all)[:5]}")
    matched_keys = set(i07_map) & set(rep_map)
    if not matched_keys:
        raise RuntimeError("La muestra representante no tiene escenarios coincidentes con I07.")
    for package in PACKAGE_ORDER:
        if not any(key[0] == package for key in matched_keys):
            raise RuntimeError(f"La muestra representante no tiene coincidencias para {package}.")
    matched_numeric_fields = (
        "elementalTotal60", "rawTotal60", "elementVsRawPct", "elementalPhysical60",
        "rawPhysical60", "elementalElement60", "rawElement60", "elementalDamageByCharge",
        "rawDamageByCharge", "configSha256", "modelSha256", "inputDataSha256",
    )
    mismatches = []
    for label, new_map, keys in (("REP", rep_map, matched_keys), ("ALL", all_map, matched_all_keys)):
        for key in sorted(keys):
            old, new = i07_map[key], new_map[key]
            for field in matched_numeric_fields:
                if old.get(field) != new.get(field):
                    mismatches.append((label, key, field, old.get(field), new.get(field)))
    if mismatches:
        raise RuntimeError(f"Hay diferencias de datos/modelo en escenarios coincidentes I07/I08: {mismatches[:5]}")
    output: list[dict[str, Any]] = []
    for package in PACKAGE_ORDER:
        old_package = [row for row in i07_rows if row["package"] == package]
        rep_package = [row for row in representative_rows if row["package"] == package]
        all_package = [row for row in all_rows if row["package"] == package]
        for partition in ("calibration", "validation_exploratory"):
            old_partition = [row for row in old_package if row["i05Partition"] == partition]
            rep_partition = [row for row in rep_package if row["i05Partition"] == partition]
            all_partition = [row for row in all_package if row["i05Partition"] == partition]
            for scope in ("A_B_selection", "A", "B"):
                old_scope = _comparison_scope(old_partition, scope)
                rep_scope = _comparison_scope(rep_partition, scope)
                all_scope = _comparison_scope(all_partition, scope)
                matched_old = [row for row in old_scope if (package, scenario_identity(row)) in matched_keys]
                matched_rep = [row for row in rep_scope if (package, scenario_identity(row)) in matched_keys]
                added_rep = [row for row in rep_scope if (package, scenario_identity(row)) not in i07_map]
                removed_rep = [row for row in old_scope if (package, scenario_identity(row)) not in rep_map]
                added_all = [row for row in all_scope if (package, scenario_identity(row)) not in i07_map]
                unit_sets = {
                    "old": monster_unit_rows(old_scope, include_category=False),
                    "rep": monster_unit_rows(rep_scope, include_category=False),
                    "all": monster_unit_rows(all_scope, include_category=False),
                    "matched_old": monster_unit_rows(matched_old, include_category=False),
                    "matched_rep": monster_unit_rows(matched_rep, include_category=False),
                    "added_rep": monster_unit_rows(added_rep, include_category=False),
                    "removed_rep": monster_unit_rows(removed_rep, include_category=False),
                    "added_all": monster_unit_rows(added_all, include_category=False),
                }
                for analysis_level in ("scenario", "monster_weighted"):
                    def metrics_for(rows: list[dict[str, Any]], unit_key: str) -> dict[str, Any]:
                        if analysis_level == "scenario":
                            return package_metrics_scenario(rows, package, partition)
                        return package_metrics_monster(rows, package, partition, unit_sets[unit_key])

                    old_values = _comparison_metric_values(metrics_for(old_scope, "old"), old_scope, analysis_level)
                    rep_values = _comparison_metric_values(metrics_for(rep_scope, "rep"), rep_scope, analysis_level)
                    all_values = _comparison_metric_values(metrics_for(all_scope, "all"), all_scope, analysis_level)
                    matched_old_values = _comparison_metric_values(
                        metrics_for(matched_old, "matched_old"), matched_old, analysis_level)
                    matched_rep_values = _comparison_metric_values(
                        metrics_for(matched_rep, "matched_rep"), matched_rep, analysis_level)
                    added_rep_values = _comparison_metric_values(
                        metrics_for(added_rep, "added_rep"), added_rep, analysis_level)
                    removed_rep_values = _comparison_metric_values(
                        metrics_for(removed_rep, "removed_rep"), removed_rep, analysis_level)
                    added_all_values = _comparison_metric_values(
                        metrics_for(added_all, "added_all"), added_all, analysis_level)
                    for metric in old_values:
                        output.append({
                            "comparisonType": "package_metric", "package": package, "partition": partition,
                            "categoryScope": scope, "analysisLevel": analysis_level, "metric": metric,
                            "i07Value": old_values[metric],
                            "i08RepresentativeValue": rep_values[metric],
                            "i08AllHitzonesValue": all_values[metric],
                            "filterEffectRepresentative": _delta(old_values[metric], rep_values[metric]),
                            "allHitzonesSamplingEffect": _delta(rep_values[metric], all_values[metric]),
                            "i07ToAllHitzonesEffect": _delta(old_values[metric], all_values[metric]),
                            "matchedI07Value": matched_old_values[metric],
                            "matchedI08RepresentativeValue": matched_rep_values[metric],
                            "matchedNumericDelta": _delta(matched_old_values[metric], matched_rep_values[metric]),
                            "matchedAllI07Value": old_values[metric],
                            "matchedAllI08Value": old_values[metric],
                            "matchedAllNumericDelta": _delta(old_values[metric], old_values[metric]),
                            "addedRepresentativeValue": added_rep_values[metric],
                            "removedRepresentativeValue": removed_rep_values[metric],
                            "addedAllHitzonesValue": added_all_values[metric],
                            "matchedScenarioKeys": len(matched_old),
                            "matchedAllScenarioKeys": len(old_scope),
                            "addedRepresentativeScenarioKeys": len(added_rep),
                            "removedRepresentativeScenarioKeys": len(removed_rep),
                            "addedAllHitzonesScenarioKeys": len(added_all),
                            "populationDifference": "none_80_frozen_published_i07_monsters",
                            "dataOrModelDifferenceOnMatchedScenarios": "none_rep_and_all_verified",
                            "interpretation": "representative_delta_includes_filter_and_new_representative_choices;"
                                              "all_hitzones_delta_includes_expanded_sampling;"
                                              "all_covers_i07_exactly_and_matches_numerically",
                        })
    audit_sets = {
        "I07": [scenario_identity(row) for row in i07_rows],
        "I08_REP": [scenario_identity(row) for row in representative_rows],
        "I08_ALL": [scenario_identity(row) for row in all_rows],
    }
    for label, identities in audit_sets.items():
        rows = i07_rows if label == "I07" else representative_rows if label == "I08_REP" else all_rows
        unique_hitzones = {int(row["hitzoneId"]) for row in rows}
        favorable_hitzones = {int(row["hitzoneId"]) for row in rows if row["targetType"] == "favorable"}
        favorable_monsters = {int(row["monsterId"]) for row in rows if row["targetType"] == "favorable"}
        scenario_keys = {row["scenarioId"] for row in rows}
        favorable_scenario_keys = {row["scenarioId"] for row in rows if row["targetType"] == "favorable"}
        values = {
            "scenarioRows": len(scenario_keys), "uniqueHitzones": len(unique_hitzones),
            "uniqueFavorableHitzones": len(favorable_hitzones),
            "favorableScenarioRows": len(favorable_scenario_keys),
            "favorableIndependentMonsterCount": len(favorable_monsters),
            "independentMonsterCount": len({int(row["monsterId"]) for row in rows}),
        }
        for metric, value in values.items():
            output.append({
                "comparisonType": "sampling_audit", "package": "ALL_PACKAGES", "partition": "all",
                "categoryScope": "A_B_C", "analysisLevel": "audit", "metric": metric,
                "i07Value": value if label == "I07" else None,
                "i08RepresentativeValue": value if label == "I08_REP" else None,
                "i08AllHitzonesValue": value if label == "I08_ALL" else None,
                "populationDifference": "none_80_frozen_published_i07_monsters",
                "dataOrModelDifferenceOnMatchedScenarios": "none",
            })
    return output


def _profile_flat(row: dict[str, Any], weighted: bool) -> dict[str, Any]:
    return {
        "rows": row.get("monsterCount") if weighted else row["rows"],
        "scenarioRows": row.get("scenarioRows", row["rows"]),
        "monsterCount": row.get("monsterCount", row["independentMonsterCount"]),
        "winRatePct": row["winRatePct"], "lossRatePct": row["lossRatePct"],
        "tieRatePct": row["tieRatePct"],
        "medianPP": row.get("monsterWeightedMedianPP") if weighted else row["median"],
        "meanPP": row.get("meanOfMonsterMediansPP") if weighted else row["mean"],
        "p10PP": row["p10"], "p90PP": row["p90"], "minPP": row["min"], "maxPP": row["max"],
        "excessiveAdvantages": row["excessiveAdvantages"],
        "monstersWithMedianDefeatPct": row.get("monstersWithMedianDefeatPct"),
        "monstersWithMedianTiePct": row.get("monstersWithMedianTiePct"),
        "monstersWithAnyExcessiveAdvantagePct": row.get("monstersWithAnyExcessiveAdvantagePct"),
    }


def profile_change_rows(i07_rows: list[dict[str, Any]], all_rows: list[dict[str, Any]],
                        representative_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    dimensions = ("package", "i05Partition", "category", "profile", "targetType")
    output = []
    for weighted in (False, True):
        analysis_level = "monster_weighted" if weighted else "scenario"
        if weighted:
            old = {tuple(row[key] for key in dimensions): row for row in weighted_grouped_rows(
                monster_unit_rows(i07_rows), dimensions)}
            rep = {tuple(row[key] for key in dimensions): row for row in weighted_grouped_rows(
                monster_unit_rows(representative_rows), dimensions)}
            all_sample = {tuple(row[key] for key in dimensions): row for row in weighted_grouped_rows(
                monster_unit_rows(all_rows), dimensions)}
        else:
            old = {tuple(row[key] for key in dimensions): row for row in grouped_rows(i07_rows, dimensions)}
            rep = {tuple(row[key] for key in dimensions): row for row in grouped_rows(representative_rows, dimensions)}
            all_sample = {tuple(row[key] for key in dimensions): row for row in grouped_rows(all_rows, dimensions)}
        for key in sorted(set(old) | set(rep) | set(all_sample), key=lambda item: tuple(map(str, item))):
            old_values = _profile_flat(old[key], weighted) if key in old else {}
            rep_values = _profile_flat(rep[key], weighted) if key in rep else {}
            all_values = _profile_flat(all_sample[key], weighted) if key in all_sample else {}
            for metric in sorted(set(old_values) | set(rep_values) | set(all_values)):
                row = dict(zip(dimensions, key))
                row.update({
                    "analysisLevel": analysis_level, "metric": metric,
                    "i07Value": old_values.get(metric), "i08RepresentativeValue": rep_values.get(metric),
                    "i08AllHitzonesValue": all_values.get(metric),
                    "filterEffectRepresentative": _delta(old_values.get(metric), rep_values.get(metric)),
                    "allHitzonesSamplingEffect": _delta(rep_values.get(metric), all_values.get(metric)),
                })
                output.append(row)
    return output
