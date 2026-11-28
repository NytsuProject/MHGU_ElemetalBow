from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import json
import math
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean, median
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parents[3]
AUDIT = PROJECT / "analysis" / "v03-audit"
I02 = AUDIT / "iteration-02"
I03 = AUDIT / "iteration-03"
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(I02))

import damage_model_v5 as dm
from build_optimizer import PARTS, SHOT_ROUTE

WEAPON_DB = Path("C:/Users/Mariana/Documents/SIMULADORELEMENTAL/DB/mhgu_elemental_bow.sqlite")
GEAR_DB = Path("C:/Users/Mariana/Documents/SIMULADORELEMENTAL/DB/mhgu_armaduras_joyas.sqlite")
STAGE_DATA = I03 / "results" / "builds_progresion_v3.json"
MATRIX = ROOT / "MATRIZ_60_PERFILES.csv"
SPLIT = ROOT / "results" / "SPLIT_I05.json"
DEFAULT_CHECKPOINTS = ROOT / "checkpoints" / "calibration_stage_family_v2"
FINAL_PARAMETERS = ROOT / "PARAMETROS_ETAPA_FAMILIA.json"
FINAL_GRID = ROOT / "results" / "BUSQUEDA_ETAPA_FAMILIA_I05.csv"
FINAL_RESULTS = ROOT / "results" / "RESULTADOS_CALIBRACION_I05.csv"
FAMILIES = ("Rapid", "Spread", "Pierce")
STAGES = ("Bajo_rango_proxy", "Alto_rango_proxy", "G_regular_proxy", "Desviante_rareza_11")
CELL_ORDER = (
    ("Bajo_rango_proxy", "Rapid"),
    ("G_regular_proxy", "Rapid"),
    ("G_regular_proxy", "Spread"),
    ("Desviante_rareza_11", "Pierce"),
    ("Bajo_rango_proxy", "Spread"),
    ("Bajo_rango_proxy", "Pierce"),
    ("Alto_rango_proxy", "Rapid"),
    ("Desviante_rareza_11", "Rapid"),
    ("Alto_rango_proxy", "Spread"),
    ("Alto_rango_proxy", "Pierce"),
)
UNAVAILABLE_CELLS = {
    ("G_regular_proxy", "Pierce"): "sin_arco_elemental_en_proxy",
    ("Desviante_rareza_11", "Spread"): "sin_arco_elemental_en_proxy",
}
ELEMENT_COLUMN = {"Fuego": "fuego", "Agua": "agua", "Hielo": "hielo",
                  "Trueno": "trueno", "Dragon": "dragon", "Dragón": "dragon"}
TARGET_BANDS = {"moderada": (5.0, 12.0), "clara": (10.0, 20.0), "muy_alta": (15.0, 25.0)}
RAW_FACTORS = (0.70, 0.80, 0.90, 1.00, 1.10)
ELEMENT_OFFSETS = (-0.30, -0.20, -0.10, 0.00, 0.10, 0.20, 0.30)
FAMILY_START = {"Rapid": 1.00, "Spread": 1.00, "Pierce": 0.90}
BASELINE = {
    "rawFactor": 0.70, "elementOffset": 0.00,
    "powerShotElement": 1.10, "shotUpElement": 1.05,
    "retypeC4": True, "elementCoatingCapacity": 20,
    "elementCoating1Multiplier": 1.35, "elementCoating2Multiplier": 1.50,
    "allowRawReferenceChanges": False,
}
EXPECTED_HASHES = {
    WEAPON_DB: "533fc6dc97007f9a66f8099108c9c23630fedd979269b46fe4f5ffdfa6afd868",
    GEAR_DB: "522384fe5beeb3ee0142c3d691981373141935d9bf20a63a0122c2e7d6265dac",
    STAGE_DATA: "6774b23ff70b179e08cd35be61223004988f950d5d0abf5fd985b31b3a1fb756",
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_hash(value: Any) -> str:
    payload = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def relative_path(path: Path) -> str:
    return path.resolve().relative_to(PROJECT.resolve()).as_posix()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"No hay filas para escribir en {path}")
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_json(path: Path, document: dict[str, Any]) -> None:
    path.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def pct(a: float, b: float) -> float | None:
    return round((a / b - 1.0) * 100.0, 4) if b else None


def percentile(values: list[float], quantile: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * quantile
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def weakness_band(value: float) -> str:
    if value >= 30:
        return "muy_alta"
    if value >= 20:
        return "clara"
    if value >= 15:
        return "moderada"
    return "fuera_de_favorable"


def split_for_monster(monster_id: int, split_document: dict[str, Any]) -> str:
    if monster_id in split_document["split"]["calibrationMonsterIds"]:
        return "calibration"
    if monster_id in split_document["split"]["validationMonsterIds"]:
        return "validation"
    return "excluded"


def base_request(build: dict[str, Any], monster_id: int, zone_id: int) -> dict[str, Any]:
    armor = {part_name: piece["id"] for (db_part, part_name) in PARTS
             for piece in build["pieces"] if piece["slot"] == db_part}
    return {
        "bowLevelId": int(build["bowId"]), "armorIds": armor,
        "jewels": build["jewelPlacements"], "monsterId": int(monster_id),
        "defaultHitzoneId": int(zone_id), "state": "A", "charge": 3,
        "combo": "power", "coating": "auto", "distanceMultiplier": 1.5,
        "questMultiplier": 1.0, "shotsPerTest": 60,
    }


def preferred_zone(zone_rows: list[dict[str, Any]], token: str, fallback: int) -> int:
    found = next((row for row in zone_rows if token in str(row["nombre_parte_es"]).casefold()), None)
    return int(found["id_hitzona"]) if found else int(fallback)


def route_ids(catalogs: dict[str, Any], monster_id: int, shot: str, fallback: int) -> list[int]:
    zones = [row for row in catalogs["hitzones"] if int(row["id_monstruo"]) == int(monster_id)
             and row["estado_tabla"] == "A"]
    return [preferred_zone(zones, token, fallback) for token in SHOT_ROUTE[shot]]


def zone_overrides(request: dict[str, Any], catalogs: dict[str, Any],
                   config: dict[str, Any]) -> dict[str, list[int]]:
    state = dm._build_state(request, catalogs)
    max_charge = min(4, state["maxNaturalCharge"] + (1 if state["effects"]["loadUp"] else 0))
    routes: dict[str, list[int]] = {}
    for variant in ("original", "rebalance"):
        weapon = dm._variant_weapon(state["bow"], variant, config)
        sequence = dm.base._sequence(weapon, 3, max_charge, "power", variant, config)
        for index, attack in enumerate(sequence):
            path = route_ids(catalogs, int(request["monsterId"]), attack["shotType"],
                             int(request["defaultHitzoneId"]))
            routes[f"{variant}:{index}"] = [path[i % len(path)] for i in range(len(attack["mvs"]))]
    return routes


def simulate_build(build: dict[str, Any], catalogs: dict[str, Any], monster_id: int,
                   zone_id: int, config: dict[str, Any], distributed: bool,
                   override_cache: dict[tuple[Any, ...], dict[str, list[int]]]) -> dict[str, Any]:
    request = base_request(build, monster_id, zone_id)
    build_hash = canonical_hash(build)
    if distributed:
        key = (build_hash, int(monster_id), int(zone_id), canonical_hash(config))
        if key not in override_cache:
            override_cache[key] = zone_overrides(request, catalogs, config)
        request["zoneOverrides"] = override_cache[key]
    return dm.simulate(request, catalogs, config)["rebalance"]


def route_summary(result: dict[str, Any]) -> dict[str, Any]:
    hits = [hit for attack in result["attacks"] for hit in attack["hits"]]
    if not hits:
        return {"weightedElementHitzone": 0.0, "weightedShotHitzone": 0.0,
                "favorableImpactShare": 0.0, "hitDistribution": []}
    total_weight = sum(max(1, int(hit["motionValue"])) for hit in hits)
    elem = sum(int(hit["elementHitzone"]) * max(1, int(hit["motionValue"])) for hit in hits) / total_weight
    shot = sum(int(hit["shotHitzone"]) * max(1, int(hit["motionValue"])) for hit in hits) / total_weight
    favorable = sum(1 for hit in hits if int(hit["elementHitzone"]) >= 15 and int(hit["shotHitzone"]) >= 45)
    distribution: dict[tuple[int, str, int, int], dict[str, int]] = defaultdict(
        lambda: {"impacts": 0, "motionValueWeight": 0})
    for hit in hits:
        key = (int(hit["hitzoneId"]), str(hit["part"]), int(hit["elementHitzone"]),
               int(hit["shotHitzone"]))
        distribution[key]["impacts"] += 1
        distribution[key]["motionValueWeight"] += max(1, int(hit["motionValue"]))
    rows = [{"hitzoneId": key[0], "part": key[1], "elementHitzone": key[2],
             "shotHitzone": key[3], **value} for key, value in distribution.items()]
    return {"weightedElementHitzone": round(elem, 3), "weightedShotHitzone": round(shot, 3),
            "favorableImpactShare": round(favorable / len(hits), 4), "hitDistribution": rows}


def comparison_row(pair: dict[str, Any], scenario: str, package: str, config: dict[str, Any],
                   catalogs: dict[str, Any], split_document: dict[str, Any],
                   override_cache: dict[tuple[Any, ...], dict[str, list[int]]],
                   raw_cache: dict[tuple[Any, ...], dict[str, Any]]) -> dict[str, Any]:
    distributed = scenario == "stage_route"
    monster_id = int(pair["monsterId"])
    zone_id = int(pair["hitzoneId"])
    elemental = simulate_build(pair["elementalBuild"], catalogs, monster_id, zone_id,
                               config, distributed, override_cache)
    raw_key = (canonical_hash(pair["rawBuild"]), monster_id, zone_id, scenario, canonical_hash(config))
    if raw_key not in raw_cache:
        raw_cache[raw_key] = simulate_build(pair["rawBuild"], catalogs, monster_id, zone_id,
                                            config, distributed, override_cache)
    raw = raw_cache[raw_key]
    elemental_route = route_summary(elemental) if distributed else None
    raw_route = route_summary(raw) if distributed else None
    if distributed:
        element_hz = elemental_route["weightedElementHitzone"]
        shot_hz = elemental_route["weightedShotHitzone"]
        band = (weakness_band(element_hz) if elemental_route["favorableImpactShare"] >= 0.5
                and shot_hz >= 45 else "ruta_no_favorable")
    else:
        zone = next(row for row in catalogs["hitzones"] if int(row["id_hitzona"]) == zone_id)
        element_hz = int(zone.get(ELEMENT_COLUMN[pair["element"]], 0) or 0)
        shot_hz = int(zone["disparo"] or 0)
        band = weakness_band(element_hz) if element_hz >= 15 and shot_hz >= 45 else "neutral_resistente"
        elemental_route = {"weightedElementHitzone": None, "weightedShotHitzone": None,
                           "favorableImpactShare": None,
                           "hitDistribution": [{"hitzoneId": zone_id, "part": pair["part"],
                                                "elementHitzone": element_hz, "shotHitzone": shot_hz,
                                                "impacts": None, "motionValueWeight": None}]}
    elemental_total = float(elemental["testDamage"])
    raw_total = float(raw["testDamage"])
    return {
        "package": package, "scenario": scenario, "split": split_for_monster(monster_id, split_document),
        "stage": pair["stage"], "stageFamily": f"{pair['stage']}/{pair['shotType']}",
        "profile": pair["profile"], "family": pair["shotType"], "element": pair["element"],
        "monsterId": monster_id, "monster": pair["monster"], "hitzoneId": zone_id, "part": pair["part"],
        "elementHitzoneWeighted": element_hz, "shotHitzoneWeighted": shot_hz,
        "rawElementHitzoneWeighted": raw_route["weightedElementHitzone"] if raw_route else None,
        "rawShotHitzoneWeighted": raw_route["weightedShotHitzone"] if raw_route else None,
        "favorableImpactShare": elemental_route["favorableImpactShare"],
        "rawFavorableImpactShare": raw_route["favorableImpactShare"] if raw_route else None,
        "weaknessBand": band,
        "elementalWeaponLevelId": int(pair["elementalWeaponId"]),
        "rawWeaponLevelId": int(pair["rawWeaponId"]),
        "elementalPhysical60": elemental["testRaw"], "elementalDamage60": elemental["testElement"],
        "elementalTotal60": elemental_total, "elementalCoating": elemental["coating"],
        "elementalCoatingCapacity": elemental["coatingCapacity"],
        "rawPhysical60": raw["testRaw"], "rawElementDamage60": raw["testElement"],
        "rawTotal60": raw_total, "rawCoating": raw["coating"], "rawCoatingCapacity": raw["coatingCapacity"],
        "elementVsRawPct": pct(elemental_total, raw_total), "elementWins": elemental_total > raw_total,
        "equivalenceStatus": "not_equivalent", "equivalentRoleCount": int(pair["equivalentRoleCount"]),
        "roleCount": 7, "sameJewelSlotsSpent": pair["sharedJewelSlotSpend"],
        "charge": 3, "shotsPerTest": 60,
        "elementalSequenceJson": json.dumps([
            {"charge": attack["charge"], "shotType": attack["shotType"],
             "shotLevel": attack["shotLevel"], "impacts": len(attack["mvs"])}
            for attack in elemental["attacks"]], ensure_ascii=False, separators=(",", ":")),
        "rawSequenceJson": json.dumps([
            {"charge": attack["charge"], "shotType": attack["shotType"],
             "shotLevel": attack["shotLevel"], "impacts": len(attack["mvs"])}
            for attack in raw["attacks"]], ensure_ascii=False, separators=(",", ":")),
        "routeHitDistributionJson": json.dumps(elemental_route["hitDistribution"],
                                               ensure_ascii=False, separators=(",", ":")),
        "effectiveRawFactor": config.get("byStageFamily", {}).get(
            f"{pair['stage']}/{pair['shotType']}", {}).get("rawFactor", config.get("rawFactor")),
        "effectiveElementOffset": config.get("byStageFamily", {}).get(
            f"{pair['stage']}/{pair['shotType']}", {}).get("elementOffset", config.get("elementOffset")),
    }


def metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    usable = [row for row in rows if row["weaknessBand"] in TARGET_BANDS
              and row["elementVsRawPct"] is not None]
    values = [float(row["elementVsRawPct"]) for row in usable]
    by_band: dict[str, list[float]] = defaultdict(list)
    by_profile: dict[str, list[float]] = defaultdict(list)
    for row in usable:
        value = float(row["elementVsRawPct"])
        by_band[row["weaknessBand"]].append(value)
        by_profile[row["profile"]].append(value)
    band_metrics = {}
    medians_in_range = True
    for band, group in sorted(by_band.items()):
        low, high = TARGET_BANDS[band]
        band_median = median(group)
        medians_in_range = medians_in_range and low <= band_median <= high
        band_metrics[band] = {"n": len(group), "medianPct": round(band_median, 4),
                              "meanPct": round(mean(group), 4), "minimumPct": round(min(group), 4),
                              "maximumPct": round(max(group), 4), "targetLow": low, "targetHigh": high,
                              "medianInRange": low <= band_median <= high}
    p10 = percentile(values, 0.10) if values else None
    losses = sum(value <= 0 for value in values)
    return {
        "totalRows": len(rows), "favorableRows": len(usable),
        "excludedNonFavorableRows": len(rows) - len(usable),
        "wins": sum(value > 0 for value in values), "losses": losses,
        "meanPct": round(mean(values), 4) if values else None,
        "medianPct": round(median(values), 4) if values else None,
        "p10Pct": round(p10, 4) if p10 is not None else None,
        "minimumPct": round(min(values), 4) if values else None,
        "maximumPct": round(max(values), 4) if values else None,
        "band": band_metrics,
        "profileMedians": {profile: round(median(group), 4)
                           for profile, group in sorted(by_profile.items())},
        "bandMediansInRange": medians_in_range,
        "p10Nonnegative": p10 is not None and p10 >= 0,
        "meetsCoreCriteria": bool(values) and losses == 0 and p10 >= 0 and medians_in_range,
    }


def objective(rows: list[dict[str, Any]]) -> float:
    usable = [row for row in rows if row["weaknessBand"] in TARGET_BANDS
              and row["elementVsRawPct"] is not None]
    if not usable:
        return float("inf")
    values = [float(row["elementVsRawPct"]) for row in usable]
    score = sum(value <= 0 for value in values) * 12.0
    score += sum(max(0.0, -value) for value in values) * 0.60
    score += sum(max(0.0, value - (TARGET_BANDS[row["weaknessBand"]][1] + 10.0)) * 0.35
                 for row, value in zip(usable, values))
    by_band: dict[str, list[float]] = defaultdict(list)
    by_profile: dict[str, list[float]] = defaultdict(list)
    for row, value in zip(usable, values):
        by_band[row["weaknessBand"]].append(value)
        by_profile[row["profile"]].append(value)
    for band, group in by_band.items():
        low, high = TARGET_BANDS[band]
        avg = mean(group)
        score += max(0.0, low - avg) * 0.90 + max(0.0, avg - high) * 0.80
        med = median(group)
        score += max(0.0, low - med) * 1.50 + max(0.0, med - high) * 1.50
    for group in by_profile.values():
        avg = mean(group)
        score += max(0.0, -avg) * 2.0 + max(0.0, avg - 35.0) * 0.60
    score += max(0.0, -min(values)) * 1.50
    score += max(0.0, -percentile(values, 0.10)) * 2.0
    return score / len(values)


def cell_key(stage: str, family: str) -> str:
    return f"{stage}__{family}"


def load_pairs(split_document: dict[str, Any]) -> dict[tuple[str, str], list[dict[str, Any]]]:
    document = json.loads(STAGE_DATA.read_text(encoding="utf-8"))
    calibration = set(split_document["split"]["calibrationMonsterIds"])
    cells: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for pair in document["pairs"]:
        if int(pair["monsterId"]) not in calibration:
            continue
        if pair.get("equivalenceStatus", "not_equivalent") != "not_equivalent":
            raise RuntimeError("La calibración I05 espera únicamente parejas no equivalentes documentadas.")
        cells[(pair["stage"], pair["shotType"])].append(pair)
    return cells


def verify_inputs() -> dict[str, str]:
    hashes = {}
    for path, expected in EXPECTED_HASHES.items():
        actual = sha256_file(path)
        if actual != expected:
            raise RuntimeError(f"Hash no verificado para {relative_path(path)}: {actual}")
        hashes[relative_path(path)] = actual
    for path in (STAGE_DATA, MATRIX, SPLIT, ROOT / "scripts" / "damage_model_v5.py",
                 Path(__file__).resolve()):
        hashes[relative_path(path)] = sha256_file(path)
    return hashes


def evaluate_pairs(pairs: list[dict[str, Any]], package: str, config: dict[str, Any],
                   catalogs: dict[str, Any], split_document: dict[str, Any],
                   override_cache: dict[tuple[Any, ...], dict[str, list[int]]],
                   raw_cache: dict[tuple[Any, ...], dict[str, Any]]) -> list[dict[str, Any]]:
    rows = []
    for pair in pairs:
        for scenario in ("stage_fixed", "stage_route"):
            rows.append(comparison_row(pair, scenario, package, config, catalogs,
                                       split_document, override_cache, raw_cache))
    return rows


def run() -> None:
    parser = argparse.ArgumentParser(description="Calibra las celdas etapa × familia de Iteración 05.")
    parser.add_argument("--checkpoint-dir", type=Path, default=DEFAULT_CHECKPOINTS)
    args = parser.parse_args()
    if FINAL_PARAMETERS.exists() or FINAL_GRID.exists() or FINAL_RESULTS.exists():
        raise RuntimeError("Los resultados finales de calibración ya existen; no se sobrescribirán.")
    input_hashes = verify_inputs()
    split_document = json.loads(SPLIT.read_text(encoding="utf-8"))
    if split_document["status"] != "predeclared_before_i05_calibration":
        raise RuntimeError("El split I05 no está predeclarado correctamente.")
    cells = load_pairs(split_document)
    expected_cells = set(CELL_ORDER)
    if set(cells) != expected_cells:
        raise RuntimeError(f"Cobertura de calibración inesperada: {sorted(set(cells))}")
    args.checkpoint_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = args.checkpoint_dir / "RUN_MANIFEST.json"
    if manifest_path.exists():
        run_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    else:
        run_manifest = {
            "schemaVersion": 1, "status": "running", "startedAtUtc": datetime.now(timezone.utc).isoformat(),
            "inputHashes": input_hashes, "splitSha256": sha256_file(SPLIT),
            "method": "independent exhaustive grid per stage/family cell; deterministic tie-break",
            "seed": "not_applicable_deterministic_exhaustive_grid",
            "rawFactors": list(RAW_FACTORS), "elementOffsets": list(ELEMENT_OFFSETS),
            "cellOrder": [f"{stage}/{family}" for stage, family in CELL_ORDER],
            "completedCells": [],
        }
        write_json(manifest_path, run_manifest)
    catalogs = dm.load_catalogs(WEAPON_DB, GEAR_DB)
    override_cache: dict[tuple[Any, ...], dict[str, list[int]]] = {}
    raw_cache: dict[tuple[Any, ...], dict[str, Any]] = {}
    all_grid: list[dict[str, Any]] = []
    selected_results: list[dict[str, Any]] = []
    selected_cells: dict[str, dict[str, Any]] = {}
    for stage, family in CELL_ORDER:
        key = cell_key(stage, family)
        grid_path = args.checkpoint_dir / f"{key}_grid.csv"
        selected_path = args.checkpoint_dir / f"{key}_selected.json"
        pairs = cells[(stage, family)]
        if selected_path.exists() and grid_path.exists():
            selected_document = json.loads(selected_path.read_text(encoding="utf-8"))
            grid_rows = read_csv(grid_path)
            selected_rows = read_csv(args.checkpoint_dir / f"{key}_selected_rows.csv")
            print(f"Reanudando {stage}/{family}", flush=True)
        else:
            candidates = []
            for raw_factor in RAW_FACTORS:
                for element_offset in ELEMENT_OFFSETS:
                    config = copy.deepcopy(BASELINE)
                    config["byStageFamily"] = {f"{stage}/{family}": {
                        "rawFactor": raw_factor, "elementOffset": element_offset,
                    }}
                    rows = evaluate_pairs(pairs, "candidate_grid", config, catalogs,
                                          split_document, override_cache, raw_cache)
                    score = objective(rows)
                    summary = metrics(rows)
                    candidates.append((score, raw_factor, element_offset, rows, summary))
            candidates.sort(key=lambda item: (
                item[0], abs(item[1] - FAMILY_START[family]), abs(item[2]), item[1], item[2]))
            best_score, best_raw, best_offset, best_rows, best_summary = candidates[0]
            if best_summary["meetsCoreCriteria"]:
                status = "calibrated_experimental_not_approved"
                selection_note = ("Best grid candidate meets core criteria on calibration rows only; "
                                  "not approved or validated in Recomp.")
            elif best_summary["losses"] > 0 or not best_summary["p10Nonnegative"]:
                status = "best_candidate_fails_acceptance"
                selection_note = ("Best grid candidate retains favorable losses or negative p10; "
                                  "it is not acceptable.")
            else:
                status = "partial_candidate_not_approved"
                selection_note = ("Best grid candidate has no losses and nonnegative p10, but one or "
                                  "more band medians are outside their targets.")
            best_rows = [{**row, "package": "I05_selected"} for row in best_rows]
            grid_rows = []
            for score, raw_factor, element_offset, _, summary in candidates:
                grid_rows.append({
                    "stage": stage, "family": family, "rawFactor": raw_factor,
                    "elementOffset": element_offset, "objectiveScore": round(score, 6),
                    "favorableRows": summary["favorableRows"], "wins": summary["wins"],
                    "losses": summary["losses"], "meanPct": summary["meanPct"],
                    "medianPct": summary["medianPct"], "p10Pct": summary["p10Pct"],
                    "minimumPct": summary["minimumPct"], "maximumPct": summary["maximumPct"],
                    "bandMediansInRange": summary["bandMediansInRange"],
                    "meetsCoreCriteria": summary["meetsCoreCriteria"],
                    "selected": raw_factor == best_raw and element_offset == best_offset,
                })
            selected_config = copy.deepcopy(BASELINE)
            selected_config["byStageFamily"] = {f"{stage}/{family}": {
                "rawFactor": best_raw, "elementOffset": best_offset,
            }}
            selected_document = {
                "schemaVersion": 1, "stage": stage, "family": family,
                "status": status,
                "parameters": {"rawFactor": best_raw, "elementOffset": best_offset},
                "objectiveScore": round(best_score, 6), "metrics": best_summary,
                "atSearchBoundary": (best_raw in (RAW_FACTORS[0], RAW_FACTORS[-1])
                                     or best_offset in (ELEMENT_OFFSETS[0], ELEMENT_OFFSETS[-1])),
                "selectionNote": selection_note,
                "calibrationPairCount": len(pairs),
                "calibrationMonsterIds": sorted({int(pair["monsterId"]) for pair in pairs}),
                "profiles": sorted({pair["profile"] for pair in pairs}),
                "equivalenceStatus": "all_not_equivalent",
                "config": selected_config,
            }
            write_csv(grid_path, grid_rows)
            write_csv(args.checkpoint_dir / f"{key}_selected_rows.csv", best_rows)
            write_json(selected_path, selected_document)
            print(f"{stage}/{family}: rawFactor={best_raw}, elementOffset={best_offset}, "
                  f"score={best_score:.4f}, losses={best_summary['losses']}", flush=True)
        all_grid.extend({**row, "selected": str(row.get("selected", False)).lower()}
                        for row in grid_rows)
        selected_results.extend({**row, "package": "I05_selected"}
                                for row in read_csv(args.checkpoint_dir / f"{key}_selected_rows.csv"))
        selected_cells[f"{stage}/{family}"] = selected_document
        if key not in run_manifest["completedCells"]:
            run_manifest["completedCells"].append(key)
        run_manifest["lastUpdatedAtUtc"] = datetime.now(timezone.utc).isoformat()
        write_json(manifest_path, run_manifest)

    for (stage, family), reason in UNAVAILABLE_CELLS.items():
        key = cell_key(stage, family)
        document = {
            "schemaVersion": 1, "stage": stage, "family": family,
            "status": "unavailable_no_elemental_bow_in_proxy", "absenceReason": reason,
            "parameters": None, "metrics": None, "calibrationPairCount": 0,
            "note": "No se inventan parámetros ni se toma prestada otra etapa.",
        }
        write_json(args.checkpoint_dir / f"{key}_unavailable.json", document)
        selected_cells[f"{stage}/{family}"] = document

    baseline_rows = []
    for stage, family in CELL_ORDER:
        baseline_rows.extend(evaluate_pairs(cells[(stage, family)], "v03_baseline", BASELINE,
                                            catalogs, split_document, override_cache, raw_cache))
    selected_results.extend(baseline_rows)

    model_config = copy.deepcopy(BASELINE)
    model_config["byStageFamily"] = {
        f"{stage}/{family}": selected_cells[f"{stage}/{family}"]["parameters"]
        for stage, family in CELL_ORDER
    }
    cell_status_counts = {
        status: sum(document["status"] == status for document in selected_cells.values())
        for status in sorted({document["status"] for document in selected_cells.values()})
    }
    parameters_document = {
        "schemaVersion": 1,
        "status": "experimental_candidates_not_approved",
        "generatedAtUtc": datetime.now(timezone.utc).isoformat(),
        "model": "damage_model_v5.py with independent byStageFamily overrides",
        "baselineReference": "v0.3 constants retained; no E/F/G package approved or repeated",
        "approvalStatus": "not_approved_no_implementation",
        "cellStatusCounts": cell_status_counts,
        "trainingProtocol": {
            "splitFile": "results/SPLIT_I05.json", "splitSha256": sha256_file(SPLIT),
            "calibrationMonsterIds": split_document["split"]["calibrationMonsterIds"],
            "validationMonsterIds": split_document["split"]["validationMonsterIds"],
            "parametersFitOn": "calibration monsters only; I05 validation rows not used for selection",
            "method": "independent exhaustive grid per stage/family cell",
            "seed": "not_applicable_deterministic_exhaustive_grid",
            "rawFactorsExplored": list(RAW_FACTORS), "elementOffsetsExplored": list(ELEMENT_OFFSETS),
            "familyTieBreakStartingPoints": FAMILY_START,
            "tieBreak": "objective, distance to family starting rawFactor, absolute elementOffset, rawFactor, elementOffset",
            "scenarios": ["stage_fixed", "stage_route"],
            "favorableFilter": "target bands only; route_no_favorable excluded from objective",
            "searchBoundaryPolicy": "boundary selections are flagged; the grid is not expanded in this run",
            "buildEquivalence": "all 23 calibration progression pairs are not_equivalent; results are conditional estimates",
            "validationLimitation": "no genuinely unseen favorable validation monster exists",
        },
        "targetBands": TARGET_BANDS,
        "modelConfig": model_config,
        "cells": [selected_cells[f"{stage}/{family}"] for stage in STAGES for family in FAMILIES],
        "inputHashes": input_hashes,
        "limitations": [
            "Two of twelve cells have no elemental bow in the rarity proxy and are not calibrated.",
            "All progression build pairs are not_equivalent; aggregate cell tuning is not proof of weapon-only causality.",
            "I05 validation is monster-level but uses historically observed monsters.",
            "No Recomp mechanic or recipe/unlock is confirmed by this calibration.",
        ],
    }
    write_csv(FINAL_GRID, all_grid)
    write_csv(FINAL_RESULTS, selected_results)
    write_json(FINAL_PARAMETERS, parameters_document)
    run_manifest["status"] = "completed"
    run_manifest["completedAtUtc"] = datetime.now(timezone.utc).isoformat()
    run_manifest["cellStatusCounts"] = cell_status_counts
    run_manifest["outputHashes"] = {relative_path(path): sha256_file(path)
                                    for path in (FINAL_PARAMETERS, FINAL_GRID, FINAL_RESULTS)}
    write_json(manifest_path, run_manifest)
    print(f"Calibración completada: {cell_status_counts}", flush=True)


if __name__ == "__main__":
    run()
