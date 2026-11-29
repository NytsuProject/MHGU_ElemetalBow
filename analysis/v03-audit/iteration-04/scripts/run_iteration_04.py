from __future__ import annotations

import csv
import hashlib
import json
import random
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean, median
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
ITERATION = SCRIPT_DIR.parent
PROJECT = ITERATION.parents[2]
V03 = PROJECT / "analysis" / "v03-audit" / "iteration-03"
AUDIT_ROOT = ITERATION.parent
sys.path.insert(0, str(SCRIPT_DIR))
sys.path.insert(0, str(AUDIT_ROOT / "iteration-02"))
sys.path.insert(0, str(AUDIT_ROOT / "iteration-02" / "scripts"))

import damage_model_v4 as dm
import build_optimizer as bo
from match_build_slot_budgets_v2 import role_match
from simulation_helpers_v4 import GEN_MATCHUPS, base_request, route_ids, zone_overrides

WEAPON_DB = PROJECT / "DB" / "mhgu_elemental_bow.sqlite"
GEAR_DB = PROJECT / "DB" / "mhgu_armaduras_joyas.sqlite"
CSV_V03 = V03 / "results" / "comparaciones_paquetes_v3.csv"
PAIRS_V02 = V03 / "results" / "equal_slot_builds_v2.json"
STAGES_V03 = V03 / "results" / "builds_progresion_v3.json"
OUT = ITERATION / "results"
DOCS = ITERATION / "docs"
CHECKPOINTS = ITERATION / "checkpoints"
FINAL_OUTPUTS = (
    OUT / "RESULTADOS_PAQUETES_EFG.csv",
    OUT / "BUSQUEDA_PARAMETROS_I04.csv",
    OUT / "ABLACIONES_I04.csv",
    OUT / "PARAMETROS_PAQUETES_EFG.json",
)
EXPECTED_INPUT_SHA256 = {
    "DB/mhgu_elemental_bow.sqlite": "533fc6dc97007f9a66f8099108c9c23630fedd979269b46fe4f5ffdfa6afd868",
    "DB/mhgu_armaduras_joyas.sqlite": "522384fe5beeb3ee0142c3d691981373141935d9bf20a63a0122c2e7d6265dac",
    "analysis/v03-audit/iteration-03/results/comparaciones_paquetes_v3.csv": "5b18698800174798798813abb0534396cf47485b4b7db74007162b236d82a2d2",
    "analysis/v03-audit/iteration-03/results/equal_slot_builds_v2.json": "acb7b15b4ada578d1f8b630954d08145e89b352cd7f0a17b0a4935d34e53a127",
    "analysis/v03-audit/iteration-03/results/builds_progresion_v3.json": "6774b23ff70b179e08cd35be61223004988f950d5d0abf5fd985b31b3a1fb756",
}

ELEMENT_COLUMN = {"Fuego": "fuego", "Agua": "agua", "Hielo": "hielo",
                  "Trueno": "trueno", "Dragon": "dragon", "Dragón": "dragon"}
FAMILY_NAMES = ("Rapid", "Spread", "Pierce")
STAGE_KEYS = ("Bajo_rango_proxy", "Alto_rango_proxy", "G_regular_proxy", "Desviante_rareza_11")
TARGET_BANDS = {"moderada": (5.0, 12.0), "clara": (10.0, 20.0), "muy_alta": (15.0, 25.0)}

V03_BASELINE = {
    "rawFactor": 0.70, "elementOffset": 0.0,
    "powerShotElement": 1.10, "shotUpElement": 1.05,
    "retypeC4": True, "elementCoatingCapacity": 20,
    "elementCoating1Multiplier": 1.35, "elementCoating2Multiplier": 1.50,
}
I03_INTEGRAL = {
    "rawFactor": 0.80, "elementOffset": 0.20,
    "powerShotElement": 1.15, "shotUpElement": 1.10,
    "retypeC4": True, "elementCoatingCapacity": 50,
    "elementCoating1Multiplier": 1.45, "elementCoating2Multiplier": 1.60,
}
COMMON_E = {
    "rawFactor": 0.80, "elementOffset": 0.0,
    "powerShotElement": 1.10, "shotUpElement": 1.05,
    "retypeC4": True, "elementCoatingCapacity": 20,
    "elementCoating1Multiplier": 1.35, "elementCoating2Multiplier": 1.50,
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    fields = list(dict.fromkeys(key for row in rows for key in row))
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def write_json(path: Path, document: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(document, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def validate_inputs() -> None:
    for relative, expected in EXPECTED_INPUT_SHA256.items():
        path = PROJECT / relative
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected:
            raise RuntimeError(f"Hash de entrada no verificado: {relative}: {actual} != {expected}")


def ensure_final_outputs_absent() -> None:
    existing = [path for path in FINAL_OUTPUTS if path.exists()]
    if existing:
        names = ", ".join(str(path) for path in existing)
        raise FileExistsError(f"No se sobrescribirán resultados finales existentes: {names}")


def new_checkpoint_dir() -> Path:
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = CHECKPOINTS / run_id
    path.mkdir(parents=True, exist_ok=False)
    write_json(path / "RUN_MANIFEST.json", {
        "runId": run_id,
        "startedAtUtc": datetime.now(timezone.utc).isoformat(),
        "inputs": EXPECTED_INPUT_SHA256,
        "status": "running",
    })
    return path


def checkpoint(path: Path, name: str, document: dict[str, Any]) -> None:
    write_json(path / f"{name}.json", document)


def pct(a: float, b: float) -> float | None:
    return round((a / b - 1.0) * 100.0, 4) if b else None


def weakness_band(value: float) -> str:
    if value >= 30:
        return "muy_alta"
    if value >= 20:
        return "clara"
    if value >= 15:
        return "moderada"
    return "fuera_de_favorable"


def split_for_monster(monster_id: int) -> str:
    # One deterministic group assignment per monster; all its hitzones stay together.
    digest = hashlib.sha256(f"MHGU-I04-holdout-v1:{monster_id}".encode()).hexdigest()
    return "validation" if int(digest[:8], 16) % 5 == 0 else "calibration"


def target_for_profile(profile: str) -> tuple[int, int]:
    definition = next(row for row in bo.ELEMENTAL_PROFILES
                      if f"{row[0]}/{row[1]}" == profile)
    return int(definition[3]), int(definition[4])


def valid_fallback_zone(catalogs: dict[str, Any], monster_id: int) -> int:
    visible = [z for z in catalogs["hitzones"] if int(z["id_monstruo"]) == monster_id
               and z["estado_tabla"] == "A" and not z["es_slot_interno"]]
    head = next((z for z in visible if "cabeza" in str(z["nombre_parte_es"]).lower()), None)
    chosen = head or max(visible, key=lambda z: int(z["disparo"] or 0), default=None)
    if not chosen:
        raise ValueError(f"Sin zona visible para el monstruo {monster_id}")
    return int(chosen["id_hitzona"])


def build_request(build: dict[str, Any], catalogs: dict[str, Any], monster_id: int,
                  zone_id: int, config: dict[str, Any], distributed: bool,
                  coating: str = "auto", charge: int = 3) -> dict[str, Any]:
    request = base_request(build, monster_id, zone_id)
    request["coating"] = coating
    request["charge"] = charge
    if distributed:
        # The fallback must belong to this monster; I03 reused the selected target ID.
        request["defaultHitzoneId"] = valid_fallback_zone(catalogs, monster_id)
        request["zoneOverrides"] = zone_overrides(request, catalogs, config)
    return request


def simulate_build(build: dict[str, Any], catalogs: dict[str, Any], monster_id: int,
                   zone_id: int, config: dict[str, Any], distributed: bool = False,
                   coating: str = "auto", charge: int = 3) -> dict[str, Any]:
    request = build_request(build, catalogs, monster_id, zone_id, config, distributed, coating, charge)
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
    dist = defaultdict(lambda: {"impacts": 0, "motionValueWeight": 0})
    for hit in hits:
        key = (int(hit["hitzoneId"]), str(hit["part"]), int(hit["elementHitzone"]), int(hit["shotHitzone"]))
        dist[key]["impacts"] += 1
        dist[key]["motionValueWeight"] += max(1, int(hit["motionValue"]))
    distribution = [{"hitzoneId": key[0], "part": key[1], "elementHitzone": key[2],
                     "shotHitzone": key[3], **value} for key, value in dist.items()]
    return {"weightedElementHitzone": round(elem, 3), "weightedShotHitzone": round(shot, 3),
            "favorableImpactShare": round(favorable / len(hits), 4),
            "hitDistribution": distribution}


def make_comparison(profile: str, family: str, element: str, build_e: dict[str, Any],
                    build_r: dict[str, Any], catalogs: dict[str, Any], monster_id: int,
                    monster_name: str, zone_id: int, part: str, config_name: str,
                    config: dict[str, Any], scenario: str, stage: str = "G_builds",
                    equivalence: str = "not_equivalent", same_slots: bool | None = None,
                    coating: str = "auto", charge: int = 3, build_mode: str = "B",
                    equivalent_role_count: int | None = None,
                    role_count: int = 7) -> dict[str, Any]:
    distributed = scenario in {"target_route", "stage_route", "matchup_route"}
    e = simulate_build(build_e, catalogs, monster_id, zone_id, config, distributed, coating, charge)
    r = simulate_build(build_r, catalogs, monster_id, zone_id, config, distributed, coating, charge)
    result_route = route_summary(e) if distributed else {
        "weightedElementHitzone": None, "weightedShotHitzone": None,
        "favorableImpactShare": None,
        "hitDistribution": [{"hitzoneId": zone_id, "part": part,
                             "elementHitzone": None, "shotHitzone": None,
                             "impacts": None, "motionValueWeight": None}],
    }
    raw_route = route_summary(r) if distributed else result_route
    if distributed:
        ehz = result_route["weightedElementHitzone"]
        shz = result_route["weightedShotHitzone"]
        band = weakness_band(ehz) if result_route["favorableImpactShare"] >= 0.5 and shz >= 45 else "ruta_no_favorable"
    else:
        zone = next((z for z in catalogs["hitzones"] if int(z["id_hitzona"]) == zone_id), {})
        ehz = int(zone.get(ELEMENT_COLUMN.get(element, ""), 0) or 0)
        shz = int(zone.get("disparo", 0) or 0)
        band = weakness_band(ehz) if ehz >= 15 and shz >= 45 else "neutral_resistente"
        result_route["hitDistribution"][0].update({"elementHitzone": ehz, "shotHitzone": shz})
    et = float(e["testDamage"])
    rt = float(r["testDamage"])
    row = {
        "package": config_name, "scenario": scenario, "buildMode": build_mode, "stage": stage,
        "profile": profile, "family": family, "element": element,
        "monsterId": monster_id, "monster": monster_name,
        "hitzoneId": zone_id, "part": part,
        "elementHitzoneWeighted": ehz, "shotHitzoneWeighted": shz,
        "rawElementHitzoneWeighted": raw_route["weightedElementHitzone"],
        "rawShotHitzoneWeighted": raw_route["weightedShotHitzone"],
        "rawFavorableImpactShare": raw_route["favorableImpactShare"],
        "favorableImpactShare": result_route["favorableImpactShare"],
        "weaknessBand": band, "split": split_for_monster(monster_id),
        "elementalPhysical60": e["testRaw"], "elementalDamage60": e["testElement"],
        "elementalTotal60": et, "elementalCoating": e["coating"],
        "elementalCoatingCapacity": e["coatingCapacity"],
        "elementalCoatingActiveReleases": min(int(e["shotsPerTest"]), int(e["coatingCapacity"])),
        "rawPhysical60": r["testRaw"], "rawElementDamage60": r["testElement"],
        "rawTotal60": rt, "rawCoating": r["coating"], "rawCoatingCapacity": r["coatingCapacity"],
        "rawCoatingActiveReleases": min(int(r["shotsPerTest"]), int(r["coatingCapacity"])),
        "elementVsRawPct": pct(et, rt), "elementWins": et > rt,
        "equivalenceStatus": equivalence,
        "sameJewelSlotsSpent": bool(same_slots) if same_slots is not None else None,
        "equivalentRoleCount": equivalent_role_count, "roleCount": role_count,
        "charge": charge,
        "elementalSequenceJson": json.dumps([
            {"charge": attack["charge"], "shotType": attack["shotType"],
             "shotLevel": attack["shotLevel"], "impacts": len(attack["mvs"])}
            for attack in e["attacks"]], ensure_ascii=False, separators=(",", ":")),
        "rawSequenceJson": json.dumps([
            {"charge": attack["charge"], "shotType": attack["shotType"],
             "shotLevel": attack["shotLevel"], "impacts": len(attack["mvs"])}
            for attack in r["attacks"]], ensure_ascii=False, separators=(",", ":")),
        "shotsPerTest": e["shotsPerTest"], "routeHitDistributionJson": json.dumps(
            result_route["hitDistribution"], ensure_ascii=False, separators=(",", ":")),
    }
    return row


def percentile(values: list[float], quantile: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * quantile
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    usable = [r for r in rows if r.get("elementVsRawPct") is not None]
    values = [float(r["elementVsRawPct"]) for r in usable]
    by_profile: dict[str, list[float]] = defaultdict(list)
    by_family: dict[str, list[float]] = defaultdict(list)
    by_element: dict[str, list[float]] = defaultdict(list)
    by_stage: dict[str, list[float]] = defaultdict(list)
    by_band: dict[str, list[float]] = defaultdict(list)
    for row in usable:
        value = float(row["elementVsRawPct"])
        profile = str(row.get("profile", "unknown"))
        family, _, element = profile.partition("/")
        by_profile[profile].append(value)
        by_family[str(row.get("family", family))].append(value)
        by_element[str(row.get("element", element))].append(value)
        by_stage[str(row.get("stage", "unspecified"))].append(value)
        by_band[str(row.get("weaknessBand", "unspecified"))].append(value)

    def block(groups: dict[str, list[float]]) -> dict[str, Any]:
        return {
            key: {
                "n": len(group),
                "wins": sum(value > 0 for value in group),
                "losses": sum(value <= 0 for value in group),
                "meanPct": round(mean(group), 4),
                "medianPct": round(median(group), 4),
                "p10Pct": round(percentile(group, 0.10), 4),
                "p90Pct": round(percentile(group, 0.90), 4),
                "worstPct": round(min(group), 4),
                "bestPct": round(max(group), 4),
            }
            for key, group in sorted(groups.items()) if group
        }

    worst = min(usable, key=lambda row: float(row["elementVsRawPct"])) if usable else None
    best = max(usable, key=lambda row: float(row["elementVsRawPct"])) if usable else None
    identity_keys = ("profile", "monster", "hitzoneId", "part", "elementVsRawPct")
    physical_contribution = [
        (float(row["elementalPhysical60"]) - float(row["rawPhysical60"])) / float(row["rawTotal60"]) * 100
        for row in usable
        if {"elementalPhysical60", "rawPhysical60", "rawTotal60"} <= row.keys()
        and float(row["rawTotal60"])
    ]
    element_contribution = [
        (float(row["elementalDamage60"]) - float(row["rawElementDamage60"])) / float(row["rawTotal60"]) * 100
        for row in usable
        if {"elementalDamage60", "rawElementDamage60", "rawTotal60"} <= row.keys()
        and float(row["rawTotal60"])
    ]
    elemental_element_share = [
        float(row["elementalDamage60"]) / float(row["elementalTotal60"]) * 100
        for row in usable
        if {"elementalDamage60", "elementalTotal60"} <= row.keys()
        and float(row["elementalTotal60"])
    ]
    return {
        "n": len(usable),
        "wins": sum(value > 0 for value in values),
        "losses": sum(value <= 0 for value in values),
        "meanPct": round(mean(values), 4) if values else None,
        "medianPct": round(median(values), 4) if values else None,
        "p10Pct": round(percentile(values, 0.10), 4) if values else None,
        "p90Pct": round(percentile(values, 0.90), 4) if values else None,
        "minimumPct": min(values) if values else None,
        "maximumPct": max(values) if values else None,
        "physicalContributionPP": round(mean(physical_contribution), 4) if physical_contribution else None,
        "elementContributionPP": round(mean(element_contribution), 4) if element_contribution else None,
        "elementalElementSharePct": round(mean(elemental_element_share), 4) if elemental_element_share else None,
        "profile": block(by_profile),
        "family": block(by_family),
        "element": block(by_element),
        "stage": block(by_stage),
        "weaknessBand": block(by_band),
        "worst": {key: worst.get(key) for key in identity_keys} if worst else None,
        "best": {key: best.get(key) for key in identity_keys} if best else None,
        "favorableLosses": sum(
            1 for row in usable
            if row.get("weaknessBand") in TARGET_BANDS and not row.get("elementWins", False)
        ),
        "overTargetRows": sum(
            1 for row in usable
            if row.get("weaknessBand") in TARGET_BANDS
            and float(row["elementVsRawPct"]) > TARGET_BANDS[row["weaknessBand"]][1] + 10
        ),
        "neutralElementWins": sum(
            1 for row in usable
            if row.get("weaknessBand") == "neutral_resistente" and row.get("elementWins", False)
        ),
    }


def ensure_unique_comparisons(rows: list[dict[str, Any]]) -> None:
    fields = ("package", "scenario", "buildMode", "stage", "profile",
              "monsterId", "hitzoneId", "charge", "sensitivityVariant")
    seen: dict[tuple[Any, ...], int] = {}
    for index, row in enumerate(rows):
        identity = tuple(row.get(field) for field in fields)
        if identity in seen:
            raise ValueError(
                f"Comparación duplicada en filas {seen[identity]} y {index}: {identity}")
        seen[identity] = index


def calibration_score(rows: list[dict[str, Any]]) -> float:
    usable = [r for r in rows if r.get("weaknessBand") in TARGET_BANDS and r.get("elementVsRawPct") is not None]
    if not usable:
        return float("inf")
    losses = sum(float(r["elementVsRawPct"]) <= 0 for r in usable)
    score = losses * 12.0
    by_profile_band: dict[tuple[str, str], list[float]] = defaultdict(list)
    by_profile: dict[str, list[float]] = defaultdict(list)
    for row in usable:
        value = float(row["elementVsRawPct"])
        by_profile_band[(row["profile"], row["weaknessBand"])].append(value)
        by_profile[row["profile"]].append(value)
        low, high = TARGET_BANDS[row["weaknessBand"]]
        score += max(0.0, -value) * 0.6
        score += max(0.0, value - (high + 10)) * 0.35
    for (profile, band), values in by_profile_band.items():
        low, high = TARGET_BANDS[band]
        avg = mean(values)
        score += max(0.0, low - avg) * 0.9 + max(0.0, avg - high) * 0.8
    for values in by_profile.values():
        avg = mean(values)
        score += max(0.0, -avg) * 2.0 + max(0.0, avg - 35.0) * 0.6
    score += max(0.0, -min(float(r["elementVsRawPct"]) for r in usable)) * 1.5
    return score / len(usable)


def sample_training_rows(fav_rows: list[dict[str, str]], limit_per_profile: int = 6,
                         catalogs: dict[str, Any] | None = None) -> list[dict[str, str]]:
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in fav_rows:
        if split_for_monster(int(row["monsterId"])) == "calibration":
            grouped[row["profile"]].append(row)
    selected = []
    for profile, values in sorted(grouped.items()):
        values = sorted(values, key=lambda r: hashlib.sha256(
            f"I04-sample:{profile}:{r['monsterId']}:{r['hitzoneId']}".encode()).hexdigest())
        selected.extend({**row, "trainingScenario": "favorable_hitzone"}
                        for row in values[:limit_per_profile])
        if catalogs is not None:
            monster_id, zone_id = target_for_profile(profile)
            if split_for_monster(monster_id) != "calibration":
                continue
            monster = next(m for m in catalogs["monsters"] if int(m["id_monstruo"]) == monster_id)
            zone = next(z for z in catalogs["hitzones"] if int(z["id_hitzona"]) == zone_id)
            element_hitzone = int(zone.get(ELEMENT_COLUMN.get(profile.split("/")[1], ""), 0) or 0)
            selected.append({
                "profile": profile, "monsterId": str(monster_id), "monster": monster["nombre_es"],
                "hitzoneId": str(zone_id), "part": zone["nombre_parte_es"],
                "elementHitzone": str(element_hitzone), "shotHitzone": str(zone["disparo"]),
                "weaknessBand": weakness_band(element_hitzone) if element_hitzone >= 15 and int(zone["disparo"]) >= 45 else "neutral_resistente",
                "trainingScenario": "target_fixed",
            })
            selected.append({
                "profile": profile, "monsterId": str(monster_id), "monster": monster["nombre_es"],
                "hitzoneId": str(zone_id), "part": zone["nombre_parte_es"],
                "elementHitzone": str(element_hitzone), "shotHitzone": str(zone["disparo"]),
                "weaknessBand": "route_pending", "trainingScenario": "target_route",
            })
    return selected


def train_family_parameters(catalogs: dict[str, Any], profile_pairs: dict[str, dict[str, Any]],
                            training_rows: list[dict[str, str]],
                            checkpoint_dir: Path | None = None) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    grid_rows = []
    family_choice: dict[str, dict[str, float]] = {}
    rf_values = (0.70, 0.80, 0.90, 1.00)
    eo_values = (-0.20, -0.10, 0.00, 0.10, 0.20, 0.30)
    for family in FAMILY_NAMES:
        family_rows = [r for r in training_rows if r["profile"].startswith(family + "/")]
        family_grid = []
        trial_metrics = []
        for raw_factor in rf_values:
            for elem_offset in eo_values:
                cfg = {**COMMON_E, "byFamily": {family: {
                    "rawFactor": raw_factor, "elementOffset": elem_offset,
                }}}
                result_rows = []
                for item in family_rows:
                    profile = item["profile"]
                    pair = profile_pairs[profile]
                    result_rows.append(make_comparison(
                        profile, family, profile.split("/")[1], pair["elemental"], pair["physical"],
                        catalogs, int(item["monsterId"]), item["monster"], int(item["hitzoneId"]),
                        item["part"], "family_tuning", cfg, item["trainingScenario"], "G_builds",
                        pair["equivalenceStatus"], bool(pair["sameUsedSlotBudget"]),
                        equivalent_role_count=int(pair["equivalentRoleCount"]),
                        role_count=int(pair["roleCount"])))
                score = calibration_score(result_rows)
                summary = metrics(result_rows)
                row = {"search": "family", "family": family, "rawFactor": raw_factor,
                    "elementOffset": elem_offset, "objectiveScore": round(score, 5), **{
                    "n": summary["n"], "wins": summary["wins"], "losses": summary["losses"],
                    "meanPct": summary["meanPct"], "minimumPct": summary["minimumPct"],
                    "maximumPct": summary["maximumPct"],
                    "profileMeansJson": json.dumps({k: v["meanPct"] for k, v in summary["profile"].items()},
                                                     separators=(",", ":")),
                }}
                family_grid.append(row)
                trial_metrics.append((score, raw_factor, elem_offset))
        _, raw_factor, elem_offset = min(trial_metrics)
        family_choice[family] = {"rawFactor": raw_factor, "elementOffset": elem_offset}
        grid_rows.extend(family_grid)
        if checkpoint_dir is not None:
            write_csv(checkpoint_dir / f"E_{family}_grid.csv", family_grid)
            checkpoint(checkpoint_dir, f"E_{family}", {
                "status": "family_selected", "family": family,
                "selected": family_choice[family], "gridRows": len(family_grid),
            })
        print(f"E {family}: rawFactor={raw_factor}, elementOffset={elem_offset}", flush=True)
    config = {**COMMON_E, "byFamily": family_choice}
    return config, grid_rows


def make_stage_pairs(data: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for pair in data["pairs"]:
        match = role_match(pair["elementalBuild"], pair["rawBuild"])
        rows.append({"stage": pair["stage"], "profile": pair["profile"],
                     "family": pair["shotType"], "element": pair["element"],
                     "monsterId": int(pair["monsterId"]), "monster": pair["monster"],
                     "zoneId": int(pair["hitzoneId"]), "part": pair["part"],
                     "elementHitzone": int(pair["elementHitzone"]),
                     "shotHitzone": int(pair["shotHitzone"]),
                     "elemental": pair["elementalBuild"], "raw": pair["rawBuild"],
                     "equivalence": "equivalent" if match["equivalent"] else "not_equivalent",
                     "equivalentRoleCount": match["equivalentRoles"],
                     "roleCount": match["roleCount"],
                     "sameSlots": pair["elementalBuild"]["usedSlots"] == pair["rawBuild"]["usedSlots"]})
    return rows


def tune_stage_parameters(catalogs: dict[str, Any], stage_pairs: list[dict[str, Any]],
                          base_config: dict[str, Any], use_deltas: bool,
                          checkpoint_dir: Path | None = None) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    grid_rows = []
    stage_settings = {}
    train = [p for p in stage_pairs if split_for_monster(p["monsterId"]) == "calibration"]
    prefix = "G" if use_deltas else "F"
    for stage in STAGE_KEYS:
        stage_rows = [p for p in train if p["stage"] == stage]
        if not stage_rows:
            stage_settings[stage] = {"rawFactorDelta": 0.0, "elementOffsetDelta": 0.0} if use_deltas else {
                "rawFactor": base_config.get("rawFactor", 0.8),
                "elementOffset": base_config.get("elementOffset", 0.0)}
            continue
        grid_start = len(grid_rows)
        candidates = []
        for rf in ((-0.10, -0.05, 0.0, 0.05, 0.10) if use_deltas else (0.70, 0.80, 0.90, 1.00)):
            for eo in ((-0.20, -0.10, 0.0, 0.10, 0.20) if use_deltas else (-0.20, -0.10, 0.0, 0.10, 0.20, 0.30)):
                stage_cfg = json.loads(json.dumps(base_config))
                if use_deltas:
                    stage_cfg.setdefault("byStage", {})[stage] = {
                        "rawFactorDelta": rf, "elementOffsetDelta": eo}
                else:
                    stage_cfg.setdefault("byStage", {})[stage] = {"rawFactor": rf, "elementOffset": eo}
                rows = []
                for item in stage_rows:
                    for scenario in ("stage_fixed", "stage_route"):
                        rows.append(make_comparison(
                            item["profile"], item["family"], item["element"],
                            item["elemental"], item["raw"], catalogs, item["monsterId"], item["monster"],
                            item["zoneId"], item["part"], "stage_tuning", stage_cfg, scenario,
                            item["stage"], item["equivalence"], item["sameSlots"],
                            equivalent_role_count=item["equivalentRoleCount"],
                            role_count=item["roleCount"]))
                score = calibration_score(rows)
                candidates.append((score, rf, eo, rows))
                summary = metrics(rows)
                grid_rows.append({"search": "stage_delta" if use_deltas else "stage_only",
                    "stage": stage, "rawFactorOrDelta": rf, "elementOffsetOrDelta": eo,
                    "objectiveScore": round(score, 5), "n": summary["n"],
                    "wins": summary["wins"], "losses": summary["losses"],
                    "meanPct": summary["meanPct"], "minimumPct": summary["minimumPct"],
                    "maximumPct": summary["maximumPct"]})
        _, rf, eo, _ = min(candidates, key=lambda x: x[0])
        stage_settings[stage] = ({"rawFactorDelta": rf, "elementOffsetDelta": eo}
                                 if use_deltas else {"rawFactor": rf, "elementOffset": eo})
        if checkpoint_dir is not None:
            stage_grid = grid_rows[grid_start:]
            write_csv(checkpoint_dir / f"{prefix}_{stage}_grid.csv", stage_grid)
            checkpoint(checkpoint_dir, f"{prefix}_{stage}", {
                "status": "stage_selected", "stage": stage,
                "selected": stage_settings[stage], "gridRows": len(stage_grid),
            })
        print(f"{prefix} {stage}: {stage_settings[stage]}", flush=True)
    result = json.loads(json.dumps(base_config))
    result["byStage"] = stage_settings
    return result, grid_rows


def tune_profile_exceptions(catalogs: dict[str, Any], profile_pairs: dict[str, dict[str, Any]],
                            training_rows: list[dict[str, str]], base_config: dict[str, Any],
                            checkpoint_dir: Path | None = None
                            ) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    grid_rows = []
    profile_delta = {}
    for profile, pair in sorted(profile_pairs.items()):
        values = [r for r in training_rows if r["profile"] == profile]
        if not values:
            profile_delta[profile] = {"elementOffsetDelta": 0.0}
            continue
        trials = []
        profile_grid = []
        for delta in (-0.20, -0.10, 0.0, 0.10, 0.20):
            cfg = json.loads(json.dumps(base_config))
            cfg.setdefault("byProfile", {})[profile] = {"elementOffsetDelta": delta}
            rows = []
            for item in values:
                rows.append(make_comparison(
                    profile, profile.split("/")[0], profile.split("/")[1],
                    pair["elemental"], pair["physical"], catalogs, int(item["monsterId"]),
                    item["monster"], int(item["hitzoneId"]), item["part"], "profile_tuning", cfg,
                    item["trainingScenario"], "G_builds", pair["equivalenceStatus"],
                    bool(pair["sameUsedSlotBudget"]),
                    equivalent_role_count=int(pair["equivalentRoleCount"]),
                    role_count=int(pair["roleCount"])))
            score = calibration_score(rows)
            trials.append((score, delta))
            summary = metrics(rows)
            profile_grid.append({"search": "profile_exception", "profile": profile,
                "elementOffsetDelta": delta, "objectiveScore": round(score, 5),
                "n": summary["n"], "wins": summary["wins"], "losses": summary["losses"],
                "meanPct": summary["meanPct"], "minimumPct": summary["minimumPct"],
                "maximumPct": summary["maximumPct"]})
        _, best_delta = min(trials)
        profile_delta[profile] = {"elementOffsetDelta": best_delta}
        grid_rows.extend(profile_grid)
        if checkpoint_dir is not None:
            safe_profile = profile.replace("/", "_")
            write_csv(checkpoint_dir / f"G_profile_{safe_profile}_grid.csv", profile_grid)
            checkpoint(checkpoint_dir, f"G_profile_{safe_profile}", {
                "status": "profile_selected", "profile": profile,
                "selected": profile_delta[profile], "gridRows": len(profile_grid),
            })
    result = json.loads(json.dumps(base_config))
    result["byProfile"] = profile_delta
    return result, grid_rows


def all_catalog_hitzones(v03_rows: list[dict[str, str]], scenario: str) -> list[dict[str, str]]:
    rows = [r for r in v03_rows if r["package"] == "integral" and r["buildMode"] == "B"
            and r["scenario"] == scenario]
    return rows


def ablation_configs() -> dict[str, dict[str, Any]]:
    return {
        "abl_I03_integral": dict(I03_INTEGRAL),
        "abl_rawFactor_0.70": {**I03_INTEGRAL, "rawFactor": 0.70},
        "abl_elementOffset_0.00": {**I03_INTEGRAL, "elementOffset": 0.00},
        "abl_powerShotElement_1.00": {**I03_INTEGRAL, "powerShotElement": 1.00},
        "abl_shotUpElement_1.00": {**I03_INTEGRAL, "shotUpElement": 1.00},
        "abl_C4_original": {**I03_INTEGRAL, "retypeC4": False},
        "abl_capacity_20": {**I03_INTEGRAL, "elementCoatingCapacity": 20},
        "abl_coatingStrength_v03": {**I03_INTEGRAL,
            "elementCoating1Multiplier": 1.35, "elementCoating2Multiplier": 1.50},
        "abl_noElementCoatings": {**I03_INTEGRAL, "elementCoatingEnabled": False},
    }


def grouped_metrics(rows: list[dict[str, Any]], key: str) -> dict[str, Any]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[str(row.get(key, "unknown"))].append(row)
    return {name: metrics(values) for name, values in sorted(groups.items())}


def build_max_charge(build: dict[str, Any], catalogs: dict[str, Any],
                     monster_id: int, zone_id: int) -> int:
    state = dm._build_state(base_request(build, monster_id, zone_id), catalogs)
    return min(4, int(state["maxNaturalCharge"]) + (1 if state["effects"]["loadUp"] else 0))


def shot_variant_configs(config: dict[str, Any]) -> tuple[tuple[str, dict[str, Any], int], ...]:
    return (
        ("C1", dict(config), 1),
        ("C2", dict(config), 2),
        ("C3", dict(config), 3),
        ("C4", dict(config), 4),
        ("C3_plus1", {**config, "chargeLevelDeltas": {"3": 1}}, 3),
        ("C3_minus1", {**config, "chargeLevelDeltas": {"3": -1}}, 3),
        ("C4_unretyped", {**config, "retypeC4": False}, 3),
    )


def collect_shot_sensitivities(catalogs: dict[str, Any],
                               profile_pairs: dict[str, dict[str, Any]],
                               packages: dict[str, dict[str, Any]],
                               checkpoint_dir: Path | None = None
                               ) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    shot_rows: list[dict[str, Any]] = []
    unavailable_rows: list[dict[str, Any]] = []
    for package_name, package_config in packages.items():
        for variant, config, charge in shot_variant_configs(package_config):
            package_shot_rows = []
            for profile, pair in sorted(profile_pairs.items()):
                monster_id, zone_id = target_for_profile(profile)
                monster_name = next((m["nombre_es"] for m in catalogs["monsters"]
                                     if int(m["id_monstruo"]) == monster_id), str(monster_id))
                zone = next(z for z in catalogs["hitzones"] if int(z["id_hitzona"]) == zone_id)
                elemental_max = build_max_charge(pair["elemental"], catalogs, monster_id, zone_id)
                raw_max = build_max_charge(pair["physical"], catalogs, monster_id, zone_id)
                if charge > min(elemental_max, raw_max):
                    unavailable_rows.append({
                        "package": package_name, "sensitivityVariant": variant,
                        "profile": profile, "charge": charge,
                        "elementalMaxCharge": elemental_max, "rawMaxCharge": raw_max,
                        "reason": "requested_charge_unavailable_in_at_least_one_build",
                    })
                    continue
                for scenario in ("target_fixed", "target_route"):
                    row = make_comparison(
                        profile, pair["shotType"], pair["element"], pair["elemental"], pair["physical"],
                        catalogs, monster_id, monster_name, zone_id, zone["nombre_parte_es"],
                        package_name, config, scenario, "G_builds",
                        pair["equivalenceStatus"], bool(pair["sameUsedSlotBudget"]), charge=charge,
                        equivalent_role_count=int(pair["equivalentRoleCount"]),
                        role_count=int(pair["roleCount"]))
                    row["sensitivityVariant"] = variant
                    package_shot_rows.append(row)
            shot_rows.extend(package_shot_rows)
            if checkpoint_dir is not None:
                write_csv(checkpoint_dir / f"SHOT_{package_name}_{variant}.csv", package_shot_rows)
    return shot_rows, unavailable_rows


def main() -> None:
    ensure_final_outputs_absent()
    validate_inputs()
    OUT.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)
    checkpoint_dir = new_checkpoint_dir()
    run_started_at = json.loads((checkpoint_dir / "RUN_MANIFEST.json").read_text(encoding="utf-8"))["startedAtUtc"]
    print(f"Checkpoints: {checkpoint_dir}", flush=True)
    catalogs = dm.load_catalogs(WEAPON_DB, GEAR_DB)
    csv_rows = read_csv(CSV_V03)
    pairs_data = json.loads(PAIRS_V02.read_text(encoding="utf-8"))
    stage_data = json.loads(STAGES_V03.read_text(encoding="utf-8"))
    pair_sets = {mode: {pair["profile"]: pair for pair in pairs_data[mode]["pairs"]}
                 for mode in ("modeA", "modeB")}
    profile_pairs = pair_sets["modeB"]
    v03_fav = all_catalog_hitzones(csv_rows, "C_catalogo_hitzones")
    v03_neutral = all_catalog_hitzones(csv_rows, "C_neutral_resistente")
    if len(v03_fav) != 762 or len(v03_neutral) != 900:
        raise RuntimeError(f"CSV base no coincide con referencia confirmada: {len(v03_fav)} favorables / {len(v03_neutral)} neutrales")
    train_sample = sample_training_rows(v03_fav, 6, catalogs)
    e_config, family_grid = train_family_parameters(
        catalogs, profile_pairs, train_sample, checkpoint_dir)
    checkpoint(checkpoint_dir, "E_CONFIG", {"status": "selected", "config": e_config})
    stage_pairs = make_stage_pairs(stage_data)
    f_config, stage_grid_f = tune_stage_parameters(
        catalogs, stage_pairs, {**COMMON_E}, use_deltas=False, checkpoint_dir=checkpoint_dir)
    checkpoint(checkpoint_dir, "F_CONFIG", {"status": "selected", "config": f_config})
    g_stage_config, stage_grid_g = tune_stage_parameters(
        catalogs, stage_pairs, e_config, use_deltas=True, checkpoint_dir=checkpoint_dir)
    checkpoint(checkpoint_dir, "G_STAGE_CONFIG", {"status": "selected", "config": g_stage_config})
    g_config, profile_grid = tune_profile_exceptions(
        catalogs, profile_pairs, train_sample, g_stage_config, checkpoint_dir)
    checkpoint(checkpoint_dir, "G_CONFIG", {"status": "selected", "config": g_config})

    packages = {
        "v03_baseline": dict(V03_BASELINE),
        "I03_integral": dict(I03_INTEGRAL),
        "E_equilibrio_familia": e_config,
        "F_equilibrio_progresion": f_config,
        "G_integracion": g_config,
    }
    final_rows: list[dict[str, Any]] = []
    package_summaries: dict[str, Any] = {}
    calibration_summaries: dict[str, Any] = {}
    validation_summaries: dict[str, Any] = {}
    profile_scenario_rows: list[dict[str, Any]] = []
    stage_result_rows: list[dict[str, Any]] = []

    for package_name, config in packages.items():
        print(f"Evaluando {package_name}: catalogo favorable/neutro", flush=True)
        catalog_rows = []
        for source in v03_fav + v03_neutral:
            pair = profile_pairs[source["profile"]]
            scenario = "favorable_hitzone" if source["scenario"] == "C_catalogo_hitzones" else "neutral_resistant_hitzone"
            row = make_comparison(source["profile"], source["profile"].split("/")[0],
                source["profile"].split("/")[1], pair["elemental"], pair["physical"], catalogs,
                int(source["monsterId"]), source["monster"], int(source["hitzoneId"]), source["part"],
                package_name, config, scenario, "G_builds", pair["equivalenceStatus"],
                bool(pair["sameUsedSlotBudget"]), build_mode="B",
                equivalent_role_count=int(pair["equivalentRoleCount"]),
                role_count=int(pair["roleCount"]))
            row["sourceElementHitzone"] = int(source["elementHitzone"])
            row["sourceShotHitzone"] = int(source["shotHitzone"])
            row["sourceWeaknessBand"] = source["weaknessBand"]
            catalog_rows.append(row)
        write_csv(checkpoint_dir / f"PACKAGE_{package_name}_catalog.csv", catalog_rows)
        favorable_rows = [row for row in catalog_rows if row["scenario"] == "favorable_hitzone"]
        neutral_rows = [row for row in catalog_rows if row["scenario"] == "neutral_resistant_hitzone"]
        package_summaries[package_name] = {"favorable": metrics(favorable_rows),
                                          "neutral": metrics(neutral_rows)}
        calibration_summaries[package_name] = {
            "favorable": metrics([row for row in favorable_rows if row["split"] == "calibration"]),
            "neutral": metrics([row for row in neutral_rows if row["split"] == "calibration"]),
        }
        validation_summaries[package_name] = {
            "favorable": metrics([row for row in favorable_rows if row["split"] == "validation"]),
            "neutral": metrics([row for row in neutral_rows if row["split"] == "validation"]),
        }
        final_rows.extend(catalog_rows)

        package_profile_rows = []
        for mode_key, mode_label in (("modeA", "A"), ("modeB", "B")):
            for profile, pair in sorted(pair_sets[mode_key].items()):
                monster_id, zone_id = target_for_profile(profile)
                monster_name = next((m["nombre_es"] for m in catalogs["monsters"]
                                     if int(m["id_monstruo"]) == monster_id), str(monster_id))
                zone = next(z for z in catalogs["hitzones"] if int(z["id_hitzona"]) == zone_id)
                for scenario in ("target_fixed", "target_route"):
                    package_profile_rows.append(make_comparison(
                        profile, pair["shotType"], pair["element"], pair["elemental"], pair["physical"],
                        catalogs, monster_id, monster_name, zone_id, zone["nombre_parte_es"],
                        package_name, config, scenario, "G_builds", pair["equivalenceStatus"],
                        bool(pair["sameUsedSlotBudget"]), build_mode=mode_label,
                        equivalent_role_count=int(pair["equivalentRoleCount"]),
                        role_count=int(pair["roleCount"])))
                for matchup_name, matchup_monster, matchup_zone in GEN_MATCHUPS:
                    matchup_zone_row = next(z for z in catalogs["hitzones"]
                                            if int(z["id_hitzona"]) == matchup_zone)
                    package_profile_rows.append(make_comparison(
                        profile, pair["shotType"], pair["element"], pair["elemental"], pair["physical"],
                        catalogs, matchup_monster, matchup_name, matchup_zone,
                        matchup_zone_row["nombre_parte_es"], package_name, config, "matchup_route",
                        "G_builds", pair["equivalenceStatus"], bool(pair["sameUsedSlotBudget"]),
                        build_mode=mode_label,
                        equivalent_role_count=int(pair["equivalentRoleCount"]),
                        role_count=int(pair["roleCount"])))
        write_csv(checkpoint_dir / f"PACKAGE_{package_name}_profiles.csv", package_profile_rows)
        profile_scenario_rows.extend(package_profile_rows)
        final_rows.extend(package_profile_rows)

        package_stage_rows = []
        for item in stage_pairs:
            for scenario in ("stage_fixed", "stage_route"):
                row = make_comparison(
                    item["profile"], item["family"], item["element"], item["elemental"], item["raw"],
                    catalogs, item["monsterId"], item["monster"], item["zoneId"], item["part"],
                    package_name, config, scenario, item["stage"], item["equivalence"], item["sameSlots"],
                    equivalent_role_count=item["equivalentRoleCount"], role_count=item["roleCount"])
                row["sourceElementHitzone"] = item["elementHitzone"]
                row["sourceShotHitzone"] = item["shotHitzone"]
                package_stage_rows.append(row)
        write_csv(checkpoint_dir / f"PACKAGE_{package_name}_progression.csv", package_stage_rows)
        stage_result_rows.extend(package_stage_rows)
        final_rows.extend(package_stage_rows)
        print(f"Checkpoint de paquete guardado: {package_name}", flush=True)

    ablation_rows = []
    ablation_source = sample_training_rows(v03_fav, 4, catalogs)
    for package_name, config in ablation_configs().items():
        package_ablation_rows = []
        for source in ablation_source:
            pair = profile_pairs[source["profile"]]
            row = make_comparison(source["profile"], source["profile"].split("/")[0],
                source["profile"].split("/")[1], pair["elemental"], pair["physical"], catalogs,
                int(source["monsterId"]), source["monster"], int(source["hitzoneId"]), source["part"],
                package_name, config, source["trainingScenario"], "G_builds",
                pair["equivalenceStatus"], bool(pair["sameUsedSlotBudget"]),
                equivalent_role_count=int(pair["equivalentRoleCount"]),
                role_count=int(pair["roleCount"]))
            row["sourceElementHitzone"] = int(source["elementHitzone"])
            row["sourceShotHitzone"] = int(source["shotHitzone"])
            row["sourceWeaknessBand"] = source["weaknessBand"]
            package_ablation_rows.append(row)
        ablation_rows.extend(package_ablation_rows)
        write_csv(checkpoint_dir / f"ABLATION_{package_name}.csv", package_ablation_rows)
    final_rows.extend(ablation_rows)

    shot_rows, unavailable_shot_rows = collect_shot_sensitivities(
        catalogs, profile_pairs, packages, checkpoint_dir)
    final_rows.extend(shot_rows)
    ensure_unique_comparisons(final_rows)

    target_summary = {}
    target_fixed_summary = {}
    matchup_summary = {}
    progression_summaries = {}
    shot_level_summaries = {}
    profile_scenario_summaries = {}
    for package_name in packages:
        profile_rows = [row for row in profile_scenario_rows if row["package"] == package_name]
        target_summary[package_name] = metrics([
            row for row in profile_rows if row["scenario"] == "target_route" and row["buildMode"] == "B"])
        target_fixed_summary[package_name] = metrics([
            row for row in profile_rows if row["scenario"] == "target_fixed" and row["buildMode"] == "B"])
        matchup_summary[package_name] = metrics([
            row for row in profile_rows if row["scenario"] == "matchup_route" and row["buildMode"] == "B"])
        profile_scenario_summaries[package_name] = {
            scenario: {mode: metrics([row for row in profile_rows
                                      if row["scenario"] == scenario and row["buildMode"] == mode])
                       for mode in ("A", "B")}
            for scenario in ("target_fixed", "target_route", "matchup_route")
        }
        package_stage_rows = [row for row in stage_result_rows if row["package"] == package_name]
        progression_summaries[package_name] = {
            scenario: metrics([row for row in package_stage_rows if row["scenario"] == scenario])
            for scenario in ("stage_fixed", "stage_route")
        }
        shot_level_summaries[package_name] = {
            variant: {scenario: metrics([row for row in shot_rows
                                        if row["package"] == package_name
                                        and row["sensitivityVariant"] == variant
                                        and row["scenario"] == scenario])
                      for scenario in ("target_fixed", "target_route")}
            for variant, _, _ in shot_variant_configs(packages[package_name])
        }
    calibration_table = family_grid + stage_grid_f + stage_grid_g + profile_grid
    result_path = OUT / "RESULTADOS_PAQUETES_EFG.csv"
    search_path = OUT / "BUSQUEDA_PARAMETROS_I04.csv"
    ablation_path = OUT / "ABLACIONES_I04.csv"
    write_csv(result_path, final_rows)
    write_csv(search_path, calibration_table)
    write_csv(ablation_path, ablation_rows + shot_rows)

    row_counts: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for row in final_rows:
        row_counts[row["package"]][row["scenario"]] += 1
    all_monsters = {int(m["id_monstruo"]) for m in catalogs["monsters"]}
    calib_ids = sorted(i for i in all_monsters if split_for_monster(i) == "calibration")
    val_ids = sorted(i for i in all_monsters if split_for_monster(i) == "validation")
    output_hashes = {
        path.name: hashlib.sha256(path.read_bytes()).hexdigest()
        for path in (result_path, search_path, ablation_path)
    }
    config_document = {
        "status": "experimental_candidates_not_approved",
        "model": "damage_model_v4.py: I03 mechanic baseline plus scoped family/stage/element/profile overrides",
        "baselineReference": "I03 integral and v0.3 baseline retained unchanged for comparison",
        "trainingProtocol": {
            "split": "SHA-256 deterministic monster-level holdout; all hitzones for one monster stay in one partition",
            "calibrationMonsterIds": calib_ids, "validationMonsterIds": val_ids,
            "candidateSearchRows": len(train_sample),
            "candidateSearchProfiles": sorted({row["profile"] for row in train_sample}),
            "validationRowsInI03FavorableCsv": sum(
                1 for row in v03_fav if split_for_monster(int(row["monsterId"])) == "validation"),
            "parametersFitOn": "calibration split only; validation rows were withheld from grid ranking",
            "sampleRule": "up to six deterministic catalog hitzones per profile plus fixed/route target rows when the target monster is in calibration",
            "metrics": "Raw losses prioritized, then per-profile/per-weakness-band distance to design interval and large excess penalties",
        },
        "packages": packages,
        "selectedFamilyGridValues": e_config.get("byFamily", {}),
        "selectedStageOnlyValuesF": f_config.get("byStage", {}),
        "selectedStageDeltasG": g_stage_config.get("byStage", {}),
        "selectedProfileExceptionsG": g_config.get("byProfile", {}),
        "packageSummaries": package_summaries,
        "calibrationSummaries": calibration_summaries,
        "validationSummaries": validation_summaries,
        "targetRouteSummaries": target_summary,
        "targetFixedSummaries": target_fixed_summary,
        "matchupRouteSummaries": matchup_summary,
        "profileScenarioSummaries": profile_scenario_summaries,
        "progressionSummaries": progression_summaries,
        "shotLevelSummaries": shot_level_summaries,
        "unavailableShotSensitivity": unavailable_shot_rows,
        "searchRows": calibration_table,
        "ablationSummaries": {
            name: {scenario: metrics([row for row in ablation_rows
                                      if row["package"] == name and row["scenario"] == scenario])
                   for scenario in sorted({row["scenario"] for row in ablation_rows})}
            for name in sorted({row["package"] for row in ablation_rows})
        },
        "limitations": [
            "C favorable/neutral tests preserve the I03 one-hitzone-per-row screen; they are not anatomical trajectories.",
            "Route tests retain I03 configured anatomy tokens; they are repeatable exposure assumptions, not observed aim or hit rate.",
            "The stage set contains 29 rarity-window pairs (14 low, 5 high, 6 regular G, 4 Deviant); missing pairs are unavailable observations, not wins/losses.",
            "Same used jewel slots do not imply equivalent skills; rows preserve equivalenceStatus, equivalentRoleCount and sameJewelSlotsSpent.",
            "Weapon rarity windows approximate progression. The bow DB has no craft recipe/unlock table; weapon fabricability is not certified.",
            "No talisman table; saved stage build optimization is bounded and the present work reuses those builds rather than proving a legal/global optimum.",
            "60 releases are not DPS; stamina, cadence, real trajectories, misses, openings, monster HP and Recomp runtime are not measured.",
            "Element offsets are additive adjustments to the v0.3 final-element bands, not independent replacement multipliers.",
            "The source model's bow formulas/coating assumptions and proposed elemental Power Shot/Shot Up bonuses still require Recomp validation.",
        ],
        "inputs": {
            str(CSV_V03.relative_to(PROJECT)): hashlib.sha256(CSV_V03.read_bytes()).hexdigest(),
            str(PAIRS_V02.relative_to(PROJECT)): hashlib.sha256(PAIRS_V02.read_bytes()).hexdigest(),
            str(STAGES_V03.relative_to(PROJECT)): hashlib.sha256(STAGES_V03.read_bytes()).hexdigest(),
            str(WEAPON_DB.relative_to(PROJECT)): hashlib.sha256(WEAPON_DB.read_bytes()).hexdigest(),
            str(GEAR_DB.relative_to(PROJECT)): hashlib.sha256(GEAR_DB.read_bytes()).hexdigest(),
        },
        "checkpointDirectory": str(checkpoint_dir.relative_to(PROJECT)),
        "outputRows": len(final_rows),
        "rowCountsByPackageScenario": {name: dict(counts) for name, counts in sorted(row_counts.items())},
        "outputSha256": output_hashes,
        "finishedAtUtc": datetime.now(timezone.utc).isoformat(),
    }
    write_json(OUT / "PARAMETROS_PAQUETES_EFG.json", config_document)
    checkpoint(checkpoint_dir, "RUN_MANIFEST", {
        "runId": checkpoint_dir.name,
        "startedAtUtc": run_started_at,
        "finishedAtUtc": config_document["finishedAtUtc"],
        "status": "completed",
        "inputs": EXPECTED_INPUT_SHA256,
        "outputRows": len(final_rows),
        "outputSha256": output_hashes,
    })
    print(f"Saved {len(final_rows)} detailed rows; {len(calibration_table)} search rows", flush=True)
    for name in packages:
        print(name, "fav", package_summaries[name]["favorable"]["n"],
              package_summaries[name]["favorable"]["wins"], package_summaries[name]["favorable"]["meanPct"],
              "worst", package_summaries[name]["favorable"]["minimumPct"],
              "neutral wins", package_summaries[name]["neutral"]["wins"], flush=True)
    for stage in STAGE_KEYS:
        print("F", stage, f_config["byStage"][stage], "G delta", g_stage_config["byStage"][stage], flush=True)
    for family in FAMILY_NAMES:
        print("E", family, e_config["byFamily"][family], flush=True)
    for profile, value in sorted(g_config.get("byProfile", {}).items()):
        if value["elementOffsetDelta"]:
            print("G profile exception", profile, value, flush=True)


if __name__ == "__main__":
    main()
