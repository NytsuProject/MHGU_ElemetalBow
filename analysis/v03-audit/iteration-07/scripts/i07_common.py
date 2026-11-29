from __future__ import annotations

import copy
import csv
import hashlib
import json
import sys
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
I06 = AUDIT / "iteration-06"
sys.path.insert(0, str(I05 / "scripts"))

import calibrate_stage_family_i05 as cal
import damage_model_v5 as dm

STAGE_DATA = I03 / "results" / "builds_progresion_v3.json"
I05_PARAMETERS = I05 / "PARAMETROS_ETAPA_FAMILIA.json"
I05_SPLIT = I05 / "results" / "SPLIT_I05.json"
I04_PARAMETERS = I04 / "results" / "PARAMETROS_PAQUETES_EFG.json"
CURVES = I05 / "CURVAS_PROGRESION_ARCOS.csv"
MATRIX = I05 / "MATRIZ_60_PERFILES.csv"
I05_RESULTS = I05 / "checkpoints" / "evaluation_stage_family_v7" / "RESULTADOS_ITERACION_05.csv"
MODEL_V5 = I05 / "scripts" / "damage_model_v5.py"
MODEL_V4 = I04 / "scripts" / "damage_model_v4.py"
HITZONE_CSV = ROOT.parents[2] / "data" / "csv" / "monstruo_hitzonas.csv"
EXCLUDED_MONSTERS = {72, 105}
FAMILIES = ("Rapid", "Spread", "Pierce")
STAGES = ("Bajo_rango_proxy", "Alto_rango_proxy", "G_regular_proxy", "Desviante_rareza_11")
ELEMENTS = ("Fuego", "Agua", "Hielo", "Trueno", "Dragon")
TARGET_BANDS = {"moderada": (5.0, 12.0), "clara": (10.0, 20.0), "muy_alta": (15.0, 25.0)}
PACKAGE_ORDER = ("V03_BASELINE", "BALANCE_A_CONSERVATIVE", "BALANCE_B_MODERATE", "BALANCE_C_AGGRESSIVE")
EXPECTED_HASHES = {
    cal.WEAPON_DB: "533fc6dc97007f9a66f8099108c9c23630fedd979269b46fe4f5ffdfa6afd868",
    cal.GEAR_DB: "522384fe5beeb3ee0142c3d691981373141935d9bf20a63a0122c2e7d6265dac",
    STAGE_DATA: "6774b23ff70b179e08cd35be61223004988f950d5d0abf5fd985b31b3a1fb756",
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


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
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: json.dumps(value, ensure_ascii=False, separators=(",", ":"))
                             if isinstance(value, (dict, list)) else value for key, value in row.items()})
    temporary.replace(path)


def write_json(path: Path, document: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(document, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(path)


def percentile(values: list[float], quantile: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    position = (len(ordered) - 1) * quantile
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def pct(a: float, b: float) -> float | None:
    return round((a / b - 1.0) * 100.0, 4) if b else None


def weakness_band(value: int) -> str:
    if value >= 30:
        return "muy_alta"
    if value >= 20:
        return "clara"
    if value >= 15:
        return "moderada"
    return "fuera_de_favorable"


def target_type(element_hitzone: int) -> str:
    if element_hitzone >= 15:
        return "favorable"
    if element_hitzone >= 5:
        return "neutral"
    return "resistant"


def active_signature(active: list[dict[str, Any]]) -> list[list[int]]:
    return sorted([[int(row["treeId"]), int(row["threshold"])] for row in active])


def validate_inputs() -> dict[str, str]:
    hashes: dict[str, str] = {}
    for path, expected in EXPECTED_HASHES.items():
        actual = sha256_file(path)
        if actual != expected:
            raise RuntimeError(f"Hash no verificado para {path}: {actual}")
        hashes[repo_path(path)] = actual
    for path in (MODEL_V4, MODEL_V5, I05_PARAMETERS, I05_SPLIT, I04_PARAMETERS,
                 CURVES, MATRIX, I05_RESULTS, HITZONE_CSV, Path(__file__).resolve()):
        hashes[repo_path(path)] = sha256_file(path)
    return hashes


def load_context() -> dict[str, Any]:
    pairs_document = json.loads(STAGE_DATA.read_text(encoding="utf-8"))
    parameters = json.loads(I05_PARAMETERS.read_text(encoding="utf-8"))
    split = json.loads(I05_SPLIT.read_text(encoding="utf-8"))["split"]
    i04 = json.loads(I04_PARAMETERS.read_text(encoding="utf-8"))
    catalogs = dm.load_catalogs(cal.WEAPON_DB, cal.GEAR_DB)
    monster_ids = sorted((set(split["calibrationMonsterIds"]) | set(split["validationMonsterIds"])) - EXCLUDED_MONSTERS)
    i04_ids = set(i04["trainingProtocol"]["calibrationMonsterIds"]) | set(i04["trainingProtocol"]["validationMonsterIds"])
    if set(monster_ids) != i04_ids - EXCLUDED_MONSTERS:
        raise RuntimeError("La población I04/I05 no coincide tras excluir 72/105.")
    return {
        "pairs": pairs_document["pairs"], "parameters": parameters, "split": split,
        "catalogs": catalogs, "monsterIds": monster_ids,
        "calibrationIds": set(split["calibrationMonsterIds"]) - EXCLUDED_MONSTERS,
        "validationIds": set(split["validationMonsterIds"]) - EXCLUDED_MONSTERS,
    }


def make_packages(parameters: dict[str, Any]) -> dict[str, dict[str, Any]]:
    selected = copy.deepcopy(parameters["modelConfig"])
    baseline = copy.deepcopy(cal.BASELINE)
    conservative = copy.deepcopy(selected)
    aggressive = copy.deepcopy(selected)
    for values in conservative["byStageFamily"].values():
        values["rawFactor"] = round(max(0.70, float(values["rawFactor"]) - 0.10), 4)
        values["elementOffset"] = round(max(-0.30, float(values["elementOffset"]) - 0.10), 4)
    for values in aggressive["byStageFamily"].values():
        values["rawFactor"] = round(min(1.20, float(values["rawFactor"]) + 0.10), 4)
        values["elementOffset"] = round(min(0.40, float(values["elementOffset"]) + 0.10), 4)
    configs = {
        "V03_BASELINE": baseline,
        "BALANCE_A_CONSERVATIVE": conservative,
        "BALANCE_B_MODERATE": selected,
        "BALANCE_C_AGGRESSIVE": aggressive,
    }
    for config in configs.values():
        config["allowRawReferenceChanges"] = False
    return configs


def write_package_files(packages: dict[str, dict[str, Any]], model_hash: str,
                        data_hashes: dict[str, str], output_dir: Path | None = None) -> None:
    output_dir = output_dir or ROOT
    letters = {"BALANCE_A_CONSERVATIVE": "A", "BALANCE_B_MODERATE": "B", "BALANCE_C_AGGRESSIVE": "C"}
    descriptions = {
        "BALANCE_A_CONSERVATIVE": "I05 seleccionado con rawFactor -0.10 y elementOffset -0.10 por celda, acotados.",
        "BALANCE_B_MODERATE": "I05 seleccionado sin cambios; candidato moderado de continuidad.",
        "BALANCE_C_AGGRESSIVE": "I05 seleccionado con rawFactor +0.10 y elementOffset +0.10 por celda, acotados.",
    }
    for name, letter in letters.items():
        document = {
            "schemaVersion": 1, "package": name, "status": "experimental_not_approved",
            "derivedFrom": "iteration-05/PARAMETROS_ETAPA_FAMILIA.json",
            "derivation": descriptions[name],
            "modelSha256": model_hash, "dataSha256": data_hashes,
            "targetBands": TARGET_BANDS, "rawReferenceProtected": True,
            "modelConfig": packages[name],
            "approvalStatus": "not_approved_no_implementation",
        }
        write_json(output_dir / f"PARAMETROS_CANDIDATO_{letter}_I07.json", document)


def representative_zone(zones: list[dict[str, Any]], column: str, kind: str) -> dict[str, Any] | None:
    candidates = [zone for zone in zones if target_type(int(zone.get(column, 0) or 0)) == kind]
    if not candidates:
        return None
    if kind == "favorable":
        return max(candidates, key=lambda z: (int(z.get(column, 0) or 0), int(z["disparo"] or 0), -int(z["id_hitzona"])))
    if kind == "neutral":
        return min(candidates, key=lambda z: (abs(int(z.get(column, 0) or 0) - 10),
                                               -int(z["disparo"] or 0), int(z["id_hitzona"])))
    return min(candidates, key=lambda z: (int(z.get(column, 0) or 0), -int(z["disparo"] or 0), int(z["id_hitzona"])))


def eligible_zones(catalogs: dict[str, Any], monster_id: int) -> list[dict[str, Any]]:
    return sorted([
        zone for zone in catalogs["hitzones"]
        if int(zone["id_monstruo"]) == int(monster_id) and zone["estado_tabla"] == "A"
        and int(zone.get("nombre_resuelto", 0) or 0) == 1
        and not int(zone.get("es_slot_interno", 0) or 0)
        and int(zone.get("disparo", 0) or 0) >= 45
    ], key=lambda z: int(z["id_hitzona"]))


def request_for(build: dict[str, Any], monster_id: int, zone_id: int, charge: int,
                bow_level_id: int | None = None) -> dict[str, Any]:
    request = cal.base_request(build, monster_id, zone_id)
    if bow_level_id is not None:
        request["bowLevelId"] = int(bow_level_id)
    request["charge"] = int(charge)
    request["combo"] = "power"
    request["coating"] = "auto"
    request["shotsPerTest"] = 60
    return request


def empty_build(bow_id: int) -> dict[str, Any]:
    return {"bowId": int(bow_id), "pieces": [], "jewelPlacements": [], "activeSkills": [],
            "jewels": [], "talisman": None}


def build_is_legal(source: dict[str, Any], target_bow_id: int, catalogs: dict[str, Any],
                   monster_id: int, zone_id: int) -> bool:
    request = request_for(source, monster_id, zone_id, 3)
    request["bowLevelId"] = int(target_bow_id)
    state = dm._build_state(request, catalogs)
    return (len(state["jewels"]) == len(request["jewels"])
            and active_signature(state["activeSkills"]) == active_signature(source.get("activeSkills", [])))


def common_build(pair: dict[str, Any], catalogs: dict[str, Any]) -> tuple[dict[str, Any], str] | None:
    for source, target, label in (
        (pair["elementalBuild"], pair["rawWeaponId"], "elemental_practical_build_on_both_bows"),
        (pair["rawBuild"], pair["elementalWeaponId"], "raw_practical_build_on_both_bows"),
    ):
        if build_is_legal(source, target, catalogs, int(pair["monsterId"]), int(pair["hitzoneId"])):
            return source, label
    return None


def max_charge_for_build(build: dict[str, Any], bow_id: int, catalogs: dict[str, Any],
                         monster_id: int, zone_id: int) -> int:
    request = request_for(build, monster_id, zone_id, 3)
    request["bowLevelId"] = int(bow_id)
    state = dm._build_state(request, catalogs)
    return min(4, int(state["maxNaturalCharge"]) + (1 if state["effects"]["loadUp"] else 0))


def max_common_charge(elemental_build: dict[str, Any], raw_build: dict[str, Any],
                      catalogs: dict[str, Any], monster_id: int, zone_id: int) -> int:
    return min(max_charge_for_build(elemental_build, elemental_build["bowId"], catalogs, monster_id, zone_id),
               max_charge_for_build(raw_build, raw_build["bowId"], catalogs, monster_id, zone_id))


def scenario_row(pair_index: int, pair: dict[str, Any], category: str, monster_id: int,
                 zone: dict[str, Any], charge: int, elemental_build: dict[str, Any],
                 raw_build: dict[str, Any], common_label: str, partition: str) -> dict[str, Any]:
    column = cal.ELEMENT_COLUMN[pair["element"]]
    element_hitzone = int(zone.get(column, 0) or 0)
    pair_id = f"P{pair_index:02d}"
    return {
        "scenarioId": f"I07-{category}-{pair_id}-M{int(monster_id)}-Z{int(zone['id_hitzona'])}-C{charge}",
        "category": category, "categoryLabel": {
            "A": "arma_aislada_sin_habilidades", "B": "build_comun_vector_identico",
            "C": "builds_practicas_no_causal",
        }[category],
        "pairId": pair_id, "stage": pair["stage"], "family": pair["shotType"],
        "element": "Dragon" if pair["element"] == "Dragón" else pair["element"],
        "profile": pair["profile"].replace("Dragón", "Dragon"),
        "monsterId": int(monster_id), "monsterName": "",
        "hitzoneId": int(zone["id_hitzona"]), "part": zone["nombre_parte_es"],
        "shotHitzone": int(zone["disparo"] or 0), "elementHitzone": element_hitzone,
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
        "availabilityStatus": "available", "selectionRule": "I07_deterministic_representative_zone" if category == "A" else "all_eligible_saved_target_zones",
    }


def build_scenarios(context: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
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
        max_charge = max_common_charge(empty_elemental, empty_raw, catalogs, int(pair["monsterId"]), int(pair["hitzoneId"]))
        for monster_id in context["monsterIds"]:
            if monster_id not in monster_names:
                continue
            zones = eligible_zones(catalogs, monster_id)
            partition = "calibration" if monster_id in context["calibrationIds"] else "validation_exploratory"
            for kind in ("favorable", "neutral", "resistant"):
                zone = representative_zone(zones, column, kind)
                if zone is None:
                    unavailable.append({"pairId": pair_id, "stage": pair["stage"], "family": pair["shotType"],
                                        "profile": pair["profile"], "monsterId": monster_id, "targetType": kind,
                                        "availabilityStatus": f"no_{kind}_hitzone_shot_ge_45"})
                    continue
                for charge in range(1, max_charge + 1):
                    row = scenario_row(index, pair, "A", monster_id, zone, charge,
                                       empty_elemental, empty_raw, "not_applicable", partition)
                    row["monsterName"] = monster_names[monster_id]
                    rows.append(row)
        shared = common_build(pair, catalogs)
        if shared is None:
            unavailable.append({"pairId": pair_id, "stage": pair["stage"], "family": pair["shotType"],
                                "profile": pair["profile"], "monsterId": int(pair["monsterId"]),
                                "targetType": "all", "category": "B",
                                "availabilityStatus": "no_common_legal_full_vector_build"})
        saved_zones = eligible_zones(catalogs, int(pair["monsterId"]))
        partition = "calibration" if int(pair["monsterId"]) in context["calibrationIds"] else "validation_exploratory"
        common_max = 0
        if shared is not None:
            source, _ = shared
            common_max = min(
                max_charge_for_build(source, int(pair["elementalWeaponId"]), catalogs, int(pair["monsterId"]), int(pair["hitzoneId"])),
                max_charge_for_build(source, int(pair["rawWeaponId"]), catalogs, int(pair["monsterId"]), int(pair["hitzoneId"])),
            )
        practical_max = max_common_charge(pair["elementalBuild"], pair["rawBuild"], catalogs,
                                          int(pair["monsterId"]), int(pair["hitzoneId"]))
        for zone in saved_zones:
            if shared is not None:
                for charge in range(1, common_max + 1):
                    source, label = shared
                    row = scenario_row(index, pair, "B", int(pair["monsterId"]), zone, charge,
                                       source, source, label, partition)
                    row["monsterName"] = monster_names[int(pair["monsterId"])]
                    rows.append(row)
            for charge in range(1, practical_max + 1):
                row = scenario_row(index, pair, "C", int(pair["monsterId"]), zone, charge,
                                   pair["elementalBuild"], pair["rawBuild"], "not_applicable", partition)
                row["monsterName"] = monster_names[int(pair["monsterId"])]
                rows.append(row)
    active_cells = {(pair["stage"], pair["shotType"]) for pair in context["pairs"]}
    for stage in STAGES:
        for family in FAMILIES:
            if (stage, family) not in active_cells:
                unavailable.append({
                    "pairId": f"CELL_{stage}_{family}", "stage": stage, "family": family,
                    "profile": "all", "monsterId": "", "targetType": "all", "category": "A_B_C",
                    "availabilityStatus": "unavailable_no_elemental_bow_in_proxy",
                })
    rows.sort(key=lambda row: row["scenarioId"])
    unavailable.sort(key=lambda row: (row["pairId"], str(row["monsterId"]), row["targetType"], row.get("category", "")))
    return rows, unavailable


def damage_by_charge(result: dict[str, Any]) -> dict[str, dict[str, float]]:
    output = {str(charge): {"physical": 0.0, "element": 0.0, "total": 0.0} for charge in range(1, 5)}
    attacks = result["attacks"]
    if not attacks:
        return output
    capacity = int(result["coatingCapacity"])
    coating = result["coating"]
    for shot_index in range(int(result["shotsPerTest"])):
        attack = attacks[shot_index % len(attacks)]
        use_coating = coating != "none" and shot_index < capacity
        prefix = "" if use_coating else "uncoated"
        charge = str(attack["charge"])
        output[charge]["physical"] += float(attack[f"{prefix}Raw"] if prefix else attack["raw"])
        output[charge]["element"] += float(attack[f"{prefix}Element"] if prefix else attack["element"])
        output[charge]["total"] += float(attack[f"{prefix}Total"] if prefix else attack["total"])
    return {key: {name: round(value, 3) for name, value in values.items()} for key, values in output.items()}


def simulate_pair(scenario: dict[str, Any], elemental_build: dict[str, Any], raw_build: dict[str, Any],
                  config: dict[str, Any], catalogs: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    elemental_request = request_for(elemental_build, scenario["monsterId"], scenario["hitzoneId"], scenario["charge"],
                                    scenario["elementalWeaponLevelId"])
    raw_request = request_for(raw_build, scenario["monsterId"], scenario["hitzoneId"], scenario["charge"],
                              scenario["rawWeaponLevelId"])
    elemental = dm.simulate(elemental_request, catalogs, config)
    raw = dm.simulate(raw_request, catalogs, config)
    return elemental, raw


def result_row(scenario: dict[str, Any], package: str, config: dict[str, Any],
               elemental: dict[str, Any], raw: dict[str, Any], model_hash: str,
               data_hashes: dict[str, str]) -> dict[str, Any]:
    er = elemental["rebalance"]
    rr = raw["rebalance"]
    elemental_total = float(er["testDamage"])
    raw_total = float(rr["testDamage"])
    elemental_by_charge = damage_by_charge(er)
    raw_by_charge = damage_by_charge(rr)
    band = TARGET_BANDS.get(scenario["weaknessBand"])
    advantage = pct(elemental_total, raw_total)
    within_band = bool(band and band[0] <= float(advantage) <= band[1])
    excessive = bool(band and float(advantage) > band[1] + 5.0)
    row = dict(scenario)
    row.update({
        "package": package, "configSha256": canonical_hash(config), "modelSha256": model_hash,
        "elementalModelWeaponLevelId": elemental["model"].get("weaponLevelId"),
        "rawModelWeaponLevelId": raw["model"].get("weaponLevelId"),
        "inputDataSha256": data_hashes[repo_path(cal.WEAPON_DB)],
        "elementalPhysical60": er["testRaw"], "elementalElement60": er["testElement"],
        "elementalTotal60": elemental_total, "rawPhysical60": rr["testRaw"],
        "rawElement60": rr["testElement"], "rawTotal60": raw_total,
        "physicalDifference60": round(er["testRaw"] - rr["testRaw"], 3),
        "elementDifference60": round(er["testElement"] - rr["testElement"], 3),
        "physicalContributionPP": round((er["testRaw"] - rr["testRaw"]) / raw_total * 100.0, 4) if raw_total else None,
        "elementContributionPP": round((er["testElement"] - rr["testElement"]) / raw_total * 100.0, 4) if raw_total else None,
        "elementVsRawPct": advantage, "elementalWin": elemental_total > raw_total,
        "withinTargetBand": within_band if band else None, "excessiveAdvantage": excessive if band else None,
        "elementalCoating": er["coating"], "elementalCoatingCapacity": er["coatingCapacity"],
        "rawCoating": rr["coating"], "rawCoatingCapacity": rr["coatingCapacity"],
        "elementalWeaponRaw": er["weapon"]["raw"], "elementalWeaponElement": er["weapon"]["elementValue"],
        "rawWeaponRaw": rr["weapon"]["raw"], "rawWeaponElement": rr["weapon"]["elementValue"],
        "elementalAffinity": er["weapon"]["affinity"], "rawAffinity": rr["weapon"]["affinity"],
        "elementalActiveSkillSignature": active_signature(elemental["build"]["activeSkills"]),
        "rawActiveSkillSignature": active_signature(raw["build"]["activeSkills"]),
        "runtimeFullVectorEquivalent": active_signature(elemental["build"]["activeSkills"]) == active_signature(raw["build"]["activeSkills"]),
        "elementalDamageByCharge": elemental_by_charge, "rawDamageByCharge": raw_by_charge,
        "elementalAttackCharges": [attack["charge"] for attack in er["attacks"]],
        "rawAttackCharges": [attack["charge"] for attack in rr["attacks"]],
        "elementalWarnings": elemental["warnings"], "rawWarnings": raw["warnings"],
        "effectiveRawFactor": elemental["model"].get("effectiveRawFactor"),
        "effectiveElementOffset": elemental["model"].get("effectiveElementOffset"),
        "matchedScopes": elemental["model"].get("matchedScopes", []),
    })
    return row


def summary(values: list[float]) -> dict[str, Any]:
    if not values:
        return {"rows": 0, "wins": 0, "losses": 0, "winRatePct": None, "mean": None,
                "median": None, "p10": None, "min": None, "max": None}
    return {
        "rows": len(values), "wins": sum(value > 0 for value in values),
        "losses": sum(value <= 0 for value in values),
        "winRatePct": round(sum(value > 0 for value in values) / len(values) * 100.0, 4),
        "mean": round(mean(values), 4), "median": round(median(values), 4),
        "p10": round(float(percentile(values, 0.10)), 4), "min": round(min(values), 4), "max": round(max(values), 4),
    }


def grouped_rows(rows: list[dict[str, Any]], dimensions: tuple[str, ...]) -> list[dict[str, Any]]:
    groups: dict[tuple[Any, ...], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[tuple(row[key] for key in dimensions)].append(row)
    output = []
    for key, group in sorted(groups.items(), key=lambda item: tuple(str(value) for value in item[0])):
        values = [float(row["elementVsRawPct"]) for row in group]
        item = dict(zip(dimensions, key))
        item.update(summary(values))
        item["independentMonsterCount"] = len({row["monsterId"] for row in group})
        item["favorableLosses"] = sum(row["targetType"] == "favorable" and not row["elementalWin"] for row in group)
        item["excessiveAdvantages"] = sum(bool(row["excessiveAdvantage"]) for row in group)
        item["withinBandRatePct"] = round(sum(bool(row["withinTargetBand"]) for row in group) / len(group) * 100.0, 4)
        output.append(item)
    return output


def package_metrics(rows: list[dict[str, Any]], package: str, partition: str = "calibration") -> dict[str, Any]:
    selected = [row for row in rows if row["package"] == package and row["i05Partition"] == partition
                and row["category"] in {"A", "B"}]
    favorable = [row for row in selected if row["targetType"] == "favorable"]
    neutral = [row for row in selected if row["targetType"] == "neutral"]
    resistant = [row for row in selected if row["targetType"] == "resistant"]
    favorable_values = [float(row["elementVsRawPct"]) for row in favorable]
    profile_groups: dict[str, list[float]] = defaultdict(list)
    stage_groups: dict[str, list[float]] = defaultdict(list)
    monster_wins: dict[int, int] = defaultdict(int)
    for row in favorable:
        profile_groups[row["profile"]].append(float(row["elementVsRawPct"]))
        stage_groups[row["stage"]].append(float(row["elementVsRawPct"]))
        if row["elementalWin"]:
            monster_wins[int(row["monsterId"])] += 1
    profile_medians = [median(values) for values in profile_groups.values() if values]
    stage_medians = [median(values) for values in stage_groups.values() if values]
    loss_rate = sum(value <= 0 for value in favorable_values) / len(favorable_values) if favorable_values else 1.0
    excessive_rate = sum(bool(row["excessiveAdvantage"]) for row in favorable) / len(favorable) if favorable else 1.0
    below_band_rate = sum(float(row["elementVsRawPct"]) < TARGET_BANDS[row["weaknessBand"]][0]
                          for row in favorable) / len(favorable) if favorable else 1.0
    neutral_elemental_win_rate = sum(row["elementalWin"] for row in neutral) / len(neutral) if neutral else 0.0
    resistant_elemental_win_rate = sum(row["elementalWin"] for row in resistant) / len(resistant) if resistant else 0.0
    profile_spread = max(profile_medians) - min(profile_medians) if profile_medians else 100.0
    stage_spread = max(stage_medians) - min(stage_medians) if stage_medians else 100.0
    total_wins = sum(monster_wins.values())
    max_monster_share = max(monster_wins.values()) / total_wins if total_wins else 1.0
    score = (40.0 * loss_rate + 25.0 * excessive_rate + 15.0 * below_band_rate
             + 10.0 * neutral_elemental_win_rate + 10.0 * resistant_elemental_win_rate
             + 0.20 * profile_spread + 0.10 * stage_spread
             + 10.0 * max(0.0, max_monster_share - 0.25))
    gates = {
        "favorableLossRateLe5Pct": loss_rate <= 0.05,
        "favorableExcessiveRateLe5Pct": excessive_rate <= 0.05,
        "neutralRawWinRateGe50Pct": (1.0 - neutral_elemental_win_rate) >= 0.50 if neutral else False,
        "resistantRawWinRateGe50Pct": (1.0 - resistant_elemental_win_rate) >= 0.50 if resistant else False,
        "profileMedianSpreadLe20PP": profile_spread <= 20.0,
        "stageMedianSpreadLe20PP": stage_spread <= 20.0,
        "maxMonsterWinShareLe25Pct": max_monster_share <= 0.25,
        "all15ProfilesPresent": len(profile_groups) == 15,
        "all10ActiveCellsPresent": len({(row["stage"], row["family"]) for row in selected}) == 10,
    }
    return {
        "package": package, "partition": partition, "objectiveScoreLowerBetter": round(score, 4),
        "favorableLossRatePct": round(loss_rate * 100.0, 4),
        "favorableExcessiveRatePct": round(excessive_rate * 100.0, 4),
        "favorableBelowBandRatePct": round(below_band_rate * 100.0, 4),
        "neutralElementalWinRatePct": round(neutral_elemental_win_rate * 100.0, 4),
        "resistantElementalWinRatePct": round(resistant_elemental_win_rate * 100.0, 4),
        "profileMedianSpreadPP": round(profile_spread, 4), "stageMedianSpreadPP": round(stage_spread, 4),
        "maxMonsterWinSharePct": round(max_monster_share * 100.0, 4),
        "meetsSimulationGates": all(gates.values()), "failedGates": [key for key, value in gates.items() if not value],
        "gates": gates,
        "favorable": summary(favorable_values),
        "neutral": summary([float(row["elementVsRawPct"]) for row in neutral]),
        "resistant": summary([float(row["elementVsRawPct"]) for row in resistant]),
    }


def sensitivity_variants(base: dict[str, Any]) -> dict[str, dict[str, Any]]:
    variants: dict[str, dict[str, Any]] = {}
    for name, changes in (
        ("rawFactor_minus_0.10", {"rawFactorDelta": -0.10}),
        ("rawFactor_plus_0.10", {"rawFactorDelta": 0.10}),
        ("elementOffset_minus_0.10", {"elementOffsetDelta": -0.10}),
        ("elementOffset_plus_0.10", {"elementOffsetDelta": 0.10}),
        ("powerShotElement_1.00", {"powerShotElement": 1.00}),
        ("powerShotElement_1.20", {"powerShotElement": 1.20}),
        ("shotUpElement_1.00", {"shotUpElement": 1.00}),
        ("shotUpElement_1.10", {"shotUpElement": 1.10}),
        ("powerShotRawMultiplier_1.10", {"powerShotRawMultiplier": 1.10}),
        ("elementFactorMultiplier_0.95", {"elementFactorMultiplier": 0.95}),
        ("elementFactorMultiplier_1.05", {"elementFactorMultiplier": 1.05}),
        ("coatingCapacity_10", {"elementCoatingCapacity": 10}),
        ("coatingCapacity_30", {"elementCoatingCapacity": 30}),
        ("coatingStrength_1.00", {"elementCoating1Multiplier": 1.00, "elementCoating2Multiplier": 1.00}),
        ("noElementCoatings", {"elementCoatingEnabled": False}),
    ):
        config = copy.deepcopy(base)
        if name.startswith("rawFactor_") or name.startswith("elementOffset_"):
            for values in config["byStageFamily"].values():
                if name.startswith("rawFactor_"):
                    values["rawFactor"] = round(max(0.60, float(values["rawFactor"]) + changes["rawFactorDelta"]), 4)
                else:
                    values["elementOffset"] = round(max(-0.40, float(values["elementOffset"]) + changes["elementOffsetDelta"]), 4)
        else:
            config.update(changes)
        variants[name] = config
    for charge in range(1, 5):
        for component in ("chargeRawMultipliers", "chargeElementMultipliers"):
            config = copy.deepcopy(base)
            config.setdefault(component, {})[str(charge)] = 1.10
            variants[f"{component}_C{charge}_plus_10pct"] = config
    return variants
