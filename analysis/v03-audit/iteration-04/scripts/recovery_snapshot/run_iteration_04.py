from __future__ import annotations

import csv
import hashlib
import json
import random
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
ITERATION = SCRIPT_DIR.parent
PROJECT = ITERATION.parents[2]
V03 = PROJECT / "analysis" / "v03-audit" / "iteration-03"
AUDIT_ROOT = ITERATION.parent
sys.path.insert(0, str(SCRIPT_DIR))
sys.path.insert(0, str(AUDIT_ROOT / "iteration-02"))

import damage_model_v4 as dm
from simulation_helpers_v4 import base_request, route_ids, zone_overrides

WEAPON_DB = PROJECT / "DB" / "mhgu_elemental_bow.sqlite"
GEAR_DB = PROJECT / "DB" / "mhgu_armaduras_joyas.sqlite"
CSV_V03 = V03 / "results" / "comparaciones_paquetes_v3.csv"
PAIRS_V02 = V03 / "results" / "equal_slot_builds_v2.json"
STAGES_V03 = V03 / "results" / "builds_progresion_v3.json"
OUT = ITERATION / "results"
DOCS = ITERATION / "docs"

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
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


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
                  coating: str = "auto") -> dict[str, Any]:
    request = base_request(build, monster_id, zone_id)
    request["coating"] = coating
    if distributed:
        # The fallback must belong to this monster; I03 reused the selected target ID.
        request["defaultHitzoneId"] = valid_fallback_zone(catalogs, monster_id)
        request["zoneOverrides"] = zone_overrides(request, catalogs, config)
    return request


def simulate_build(build: dict[str, Any], catalogs: dict[str, Any], monster_id: int,
                   zone_id: int, config: dict[str, Any], distributed: bool = False,
                   coating: str = "auto") -> dict[str, Any]:
    request = build_request(build, catalogs, monster_id, zone_id, config, distributed, coating)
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
                    coating: str = "auto") -> dict[str, Any]:
    distributed = scenario in {"target_route", "stage_route"}
    e = simulate_build(build_e, catalogs, monster_id, zone_id, config, distributed, coating)
    r = simulate_build(build_r, catalogs, monster_id, zone_id, config, distributed, coating)
    result_route = route_summary(e) if distributed else {
        "weightedElementHitzone": None, "weightedShotHitzone": None,
        "favorableImpactShare": None,
        "hitDistribution": [{"hitzoneId": zone_id, "part": part,
                             "elementHitzone": None, "shotHitzone": None,
                             "impacts": None, "motionValueWeight": None}],
    }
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
        "package": config_name, "scenario": scenario, "stage": stage,
        "profile": profile, "family": family, "element": element,
        "monsterId": monster_id, "monster": monster_name,
        "hitzoneId": zone_id, "part": part,
        "elementHitzoneWeighted": ehz, "shotHitzoneWeighted": shz,
        "favorableImpactShare": result_route["favorableImpactShare"],
        "weaknessBand": band, "split": split_for_monster(monster_id),
        "elementalPhysical60": e["testRaw"], "elementalDamage60": e["testElement"],
        "elementalTotal60": et, "elementalCoating": e["coating"],
        "elementalCoatingCapacity": e["coatingCapacity"],
        "rawPhysical60": r["testRaw"], "rawElementDamage60": r["testElement"],
        "rawTotal60": rt, "rawCoating": r["coating"], "rawCoatingCapacity": r["coatingCapacity"],
        "elementVsRawPct": pct(et, rt), "elementWins": et > rt,
        "equivalenceStatus": equivalence, "sameJewelSlotsSpent": same_slots,
        "shotsPerTest": e["shotsPerTest"], "routeHitDistributionJson": json.dumps(
            result_route["hitDistribution"], ensure_ascii=False, separators=(",", ":")),
    }
    return row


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
        by_profile[row["profile"]].append(value)
        by_family[row["family"]].append(value)
        by_element[row["element"]].append(value)
        by_stage[row["stage"]].append(value)
        by_band[row["weaknessBand"]].append(value)
    def block(values: dict[str, list[float]]) -> dict[str, Any]:
        return {key: {"n": len(v), "wins": sum(x > 0 for x in v),
                      "losses": sum(x <= 0 for x in v), "meanPct": round(mean(v), 4),
                      "worstPct": round(min(v), 4), "bestPct": round(max(v), 4)}
                for key, v in sorted(values.items()) if v}
    worst = min(usable, key=lambda r: float(r["elementVsRawPct"])) if usable else None
    best = max(usable, key=lambda r: float(r["elementVsRawPct"])) if usable else None
    return {
        "n": len(usable), "wins": sum(x > 0 for x in values), "losses": sum(x <= 0 for x in values),
        "meanPct": round(mean(values), 4) if values else None,
        "minimumPct": min(values) if values else None, "maximumPct": max(values) if values else None,
        "profile": block(by_profile), "family": block(by_family), "element": block(by_element),
        "stage": block(by_stage), "weaknessBand": block(by_band),
        "worst": {k: worst[k] for k in ("profile", "monster", "hitzoneId", "part", "elementVsRawPct")}
                 if worst else None,
        "best": {k: best[k] for k in ("profile", "monster", "hitzoneId", "part", "elementVsRawPct")}
                if best else None,
        "favorableLosses": sum(1 for r in usable if r["weaknessBand"] in TARGET_BANDS and not r["elementWins"]),
        "overTargetRows": sum(1 for r in usable if r["weaknessBand"] in TARGET_BANDS
                              and float(r["elementVsRawPct"]) > TARGET_BANDS[r["weaknessBand"]][1] + 10),
        "neutralElementWins": sum(1 for r in usable if r["weaknessBand"] == "neutral_resistente" and r["elementWins"]),
    }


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


def sample_training_rows(fav_rows: list[dict[str, str]], limit_per_profile: int = 8) -> list[dict[str, str]]:
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in fav_rows:
        if split_for_monster(int(row["monsterId"])) == "calibration":
            grouped[row["profile"]].append(row)
    selected = []
    for profile, values in sorted(grouped.items()):
        values = sorted(values, key=lambda r: hashlib.sha256(
            f"I04-sample:{profile}:{r['monsterId']}:{r['hitzoneId']}".encode()).hexdigest())
        selected.extend(values[:limit_per_profile])
    return selected


def train_family_parameters(catalogs: dict[str, Any], profile_pairs: dict[str, dict[str, Any]],
                            training_rows: list[dict[str, str]]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    grid_rows = []
    family_choice: dict[str, dict[str, float]] = {}
    raw_cache: dict[tuple[str, int, int], dict[str, Any]] = {}
    raw_config = {**COMMON_E}
    for item in training_rows:
        profile = item["profile"]
        pair = profile_pairs[profile]
        key = (profile, int(item["monsterId"]), int(item["hitzoneId"]))
        if key not in raw_cache:
            raw_cache[key] = simulate_build(pair["physical"], catalogs, key[1], key[2], raw_config)
    rf_values = (0.70, 0.80, 0.90, 1.00)
    eo_values = (-0.20, -0.10, 0.00, 0.10, 0.20, 0.30)
    for family in FAMILY_NAMES:
        family_rows = [r for r in training_rows if r["profile"].startswith(family + "/")]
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
                    zone_id = int(item["hitzoneId"])
                    e = simulate_build(pair["elemental"], catalogs, int(item["monsterId"]), zone_id, cfg)
                    r = raw_cache[(profile, int(item["monsterId"]), zone_id)]
                    pct_value = pct(float(e["testDamage"]), float(r["testDamage"]))
                    result_rows.append({"profile": profile, "family": family,
                        "weaknessBand": item["weaknessBand"], "elementVsRawPct": pct_value,
                        "elementWins": pct_value is not None and pct_value > 0})
                score = calibration_score(result_rows)
                summary = metrics(result_rows)
                row = {"search": "family", "family": family, "rawFactor": raw_factor,
                    "elementOffset": elem_offset, "objectiveScore": round(score, 5), **{
                    "n": summary["n"], "wins": summary["wins"], "losses": summary["losses"],
                    "meanPct": summary["meanPct"], "minimumPct": summary["minimumPct"],
                    "maximumPct": summary["maximumPct"],
                    "profileMeansJson": json.dumps({k:v["meanPct"] for k,v in summary["profile"].items()},
                                                     separators=(",", ":")),
                }}
                grid_rows.append(row)
                trial_metrics.append((score, raw_factor, elem_offset))
        _, raw_factor, elem_offset = min(trial_metrics)
        family_choice[family] = {"rawFactor": raw_factor, "elementOffset": elem_offset}
    config = {**COMMON_E, "byFamily": family_choice}
    return config, grid_rows


def make_stage_pairs(data: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for pair in data["pairs"]:
        rows.append({"stage": pair["stage"], "profile": pair["profile"],
                     "family": pair["shotType"], "element": pair["element"],
                     "monsterId": int(pair["monsterId"]), "monster": pair["monster"],
                     "zoneId": int(pair["hitzoneId"]), "part": pair["part"],
                     "elementHitzone": int(pair["elementHitzone"]),
                     "shotHitzone": int(pair["shotHitzone"]),
                     "elemental": pair["elementalBuild"], "raw": pair["rawBuild"],
                     "equivalence": "not_equivalent", "sameSlots": pair["sharedJewelSlotSpend"]})
    return rows


def tune_stage_parameters(catalogs: dict[str, Any], stage_pairs: list[dict[str, Any]],
                          base_config: dict[str, Any], use_deltas: bool) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    grid_rows = []
    stage_settings = {}
    train = [p for p in stage_pairs if split_for_monster(p["monsterId"]) == "calibration"]
    for stage in STAGE_KEYS:
        stage_rows = [p for p in train if p["stage"] == stage]
        if not stage_rows:
            stage_settings[stage] = {"rawFactorDelta": 0.0, "elementOffsetDelta": 0.0} if use_deltas else {
                "rawFactor": base_config.get("rawFactor", 0.8),
                "elementOffset": base_config.get("elementOffset", 0.0)}
            continue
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
                    comp = make_comparison(item["profile"], item["family"], item["element"],
                        item["elemental"], item["raw"], catalogs, item["monsterId"], item["monster"],
                        item["zoneId"], item["part"], "stage_tuning", stage_cfg, "stage_route",
                        item["stage"], item["equivalence"], item["sameSlots"])
                    rows.append(comp)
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
    result = json.loads(json.dumps(base_config))
    result["byStage"] = stage_settings
    return result, grid_rows


def tune_profile_exceptions(catalogs: dict[str, Any], profile_pairs: dict[str, dict[str, Any]],
                            training_rows: list[dict[str, str]], base_config: dict[str, Any]
                            ) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    grid_rows = []
    profile_delta = {}
    for profile, pair in sorted(profile_pairs.items()):
        values = [r for r in training_rows if r["profile"] == profile]
        if not values:
            profile_delta[profile] = {"elementOffsetDelta": 0.0}
            continue
        trials = []
        for delta in (-0.20, -0.10, 0.0, 0.10, 0.20):
            cfg = json.loads(json.dumps(base_config))
            cfg.setdefault("byProfile", {})[profile] = {"elementOffsetDelta": delta}
            rows = []
            raw_config = {**COMMON_E}
            for item in values:
                zone_id, monster_id = int(item["hitzoneId"]), int(item["monsterId"])
                e = simulate_build(pair["elemental"], catalogs, monster_id, zone_id, cfg)
                r = simulate_build(pair["physical"], catalogs, monster_id, zone_id, raw_config)
                value = pct(float(e["testDamage"]), float(r["testDamage"]))
                rows.append({"profile": profile, "family": profile.split("/")[0],
                    "weaknessBand": item["weaknessBand"], "elementVsRawPct": value,
                    "elementWins": value is not None and value > 0})
            score = calibration_score(rows)
            trials.append((score, delta))
            summary = metrics(rows)
            grid_rows.append({"search": "profile_exception", "profile": profile,
                "elementOffsetDelta": delta, "objectiveScore": round(score, 5),
                "n": summary["n"], "wins": summary["wins"], "losses": summary["losses"],
                "meanPct": summary["meanPct"], "minimumPct": summary["minimumPct"],
                "maximumPct": summary["maximumPct"]})
        _, best_delta = min(trials)
        profile_delta[profile] = {"elementOffsetDelta": best_delta}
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
        "abl_noCoatings": dict(I03_INTEGRAL),
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)
    catalogs = dm.load_catalogs(WEAPON_DB, GEAR_DB)
    csv_rows = read_csv(CSV_V03)
    pairs_data = json.loads(PAIRS_V02.read_text(encoding="utf-8"))
    stage_data = json.loads(STAGES_V03.read_text(encoding="utf-8"))
    profile_pairs = {p["profile"]: p for p in pairs_data["modeB"]["pairs"]}
    v03_fav = all_catalog_hitzones(csv_rows, "C_catalogo_hitzones")
    v03_neutral = all_catalog_hitzones(csv_rows, "C_neutral_resistente")
    if len(v03_fav) != 762 or len(v03_neutral) != 900:
        raise RuntimeError(f"CSV base no coincide con referencia confirmada: {len(v03_fav)} favorables / {len(v03_neutral)} neutrales")
    train_sample = sample_training_rows(v03_fav, 8)
    e_config, family_grid = train_family_parameters(catalogs, profile_pairs, train_sample)
    stage_pairs = make_stage_pairs(stage_data)
    f_config, stage_grid_f = tune_stage_parameters(catalogs, stage_pairs,
        {**COMMON_E}, use_deltas=False)
    g_stage_config, stage_grid_g = tune_stage_parameters(catalogs, stage_pairs,
        e_config, use_deltas=True)
    g_config, profile_grid = tune_profile_exceptions(catalogs, profile_pairs, train_sample, g_stage_config)

    packages = {
        "v03_baseline": dict(V03_BASELINE),
        "I03_integral": dict(I03_INTEGRAL),
        "E_equilibrio_familia": e_config,
        "F_equilibrio_progresion": f_config,
        "G_integracion": g_config,
    }
    final_rows: list[dict[str, Any]] = []
    package_summaries: dict[str, Any] = {}

    # Full catalog sweep: source CSV rows provide the canonical 762 and 900 matched zones.
    for package_name, config in packages.items():
        print(f"Evaluando {package_name}: catalogo favorable/neutro", flush=True)
        package_rows = []
        for source in v03_fav + v03_neutral:
            pair = profile_pairs[source["profile"]]
            scenario = "favorable_hitzone" if source["scenario"] == "C_catalogo_hitzones" else "neutral_resistant_hitzone"
            row = make_comparison(source["profile"], source["profile"].split("/")[0],
                source["profile"].split("/")[1], pair["elemental"], pair["physical"], catalogs,
                int(source["monsterId"]), source["monster"], int(source["hitzoneId"]), source["part"],
                package_name, config, scenario, "G_builds", pair["equivalenceStatus"],
                bool(pair["sameUsedSlotBudget"]))
            row["sourceElementHitzone"] = int(source["elementHitzone"])
            row["sourceShotHitzone"] = int(source["shotHitzone"])
            row["sourceWeaknessBand"] = source["weaknessBand"]
            package_rows.append(row)
        final_rows.extend(package_rows)
        package_summaries[package_name] = {"favorable": metrics([r for r in package_rows if r["scenario"] == "favorable_hitzone"]),
                                          "neutral": metrics([r for r in package_rows if r["scenario"] == "neutral_resistant_hitzone"])}

    # Preserve the 15 named target route scenarios for direct comparison with I03.
    for package_name, config in packages.items():
        for profile, pair in sorted(profile_pairs.items()):
            target = pair["targetComparison"]
            monster_id, zone_id = int(target["monsterId"]), int(target["hitzoneId"])
            monster_name = next((m["nombre_es"] for m in catalogs["monsters"] if int(m["id_monstruo"]) == monster_id), str(monster_id))
            zone = next(z for z in catalogs["hitzones"] if int(z["id_hitzona"]) == zone_id)
            row = make_comparison(profile, pair["shotType"], pair["element"], pair["elemental"], pair["physical"],
                catalogs, monster_id, monster_name, zone_id, zone["nombre_parte_es"], package_name,
                config, "target_route", "G_builds", pair["equivalenceStatus"], bool(pair["sameUsedSlotBudget"]))
            final_rows.append(row)

    # Re-evaluate all 29 saved stage build pairs under E/F/G and both I03 reference packages.
    stage_package_names = ("v03_baseline", "I03_integral", "E_equilibrio_familia",
                           "F_equilibrio_progresion", "G_integracion")
    for item in stage_pairs:
        for package_name in stage_package_names:
            row = make_comparison(item["profile"], item["family"], item["element"], item["elemental"],
                item["raw"], catalogs, item["monsterId"], item["monster"], item["zoneId"], item["part"],
                package_name, packages[package_name], "stage_route", item["stage"], item["equivalence"],
                item["sameSlots"])
            row["sourceElementHitzone"] = item["elementHitzone"]
            row["sourceShotHitzone"] = item["shotHitzone"]
            final_rows.append(row)

    # One-factor ablations on a deterministic training sample; no parameter is selected from holdout.
    ablation_rows = []
    ablation_source = sample_training_rows(v03_fav, 4)
    for package_name, config in ablation_configs().items():
        for source in ablation_source:
            pair = profile_pairs[source["profile"]]
            coat = "none" if package_name == "abl_noCoatings" else "auto"
            row = make_comparison(source["profile"], source["profile"].split("/")[0],
                source["profile"].split("/")[1], pair["elemental"], pair["physical"], catalogs,
                int(source["monsterId"]), source["monster"], int(source["hitzoneId"]), source["part"],
                package_name, config, "ablation_favorable_sample", "G_builds",
                pair["equivalenceStatus"], bool(pair["sameUsedSlotBudget"]), coat)
            row["sourceElementHitzone"] = int(source["elementHitzone"])
            row["sourceShotHitzone"] = int(source["shotHitzone"])
            row["sourceWeaknessBand"] = source["weaknessBand"]
            ablation_rows.append(row)
    final_rows.extend(ablation_rows)

    # Add one C3 level sensitivity and individual C1/C2/C4 observations on the 15 fixed targets.
    shot_rows = []
    shot_variants = {
        "abl_C3_plus1": {**I03_INTEGRAL, "chargeLevelDeltas": {"3": 1}},
        "abl_C3_minus1": {**I03_INTEGRAL, "chargeLevelDeltas": {"3": -1}},
        "abl_C4_unretyped": {**I03_INTEGRAL, "retypeC4": False},
    }
    for package_name, config in shot_variants.items():
        for profile, pair in sorted(profile_pairs.items()):
            target = pair["targetComparison"]
            monster_id, zone_id = int(target["monsterId"]), int(target["hitzoneId"])
            monster_name = next((m["nombre_es"] for m in catalogs["monsters"] if int(m["id_monstruo"]) == monster_id), str(monster_id))
            zone = next(z for z in catalogs["hitzones"] if int(z["id_hitzona"]) == zone_id)
            row = make_comparison(profile, pair["shotType"], pair["element"], pair["elemental"], pair["physical"],
                catalogs, monster_id, monster_name, zone_id, zone["nombre_parte_es"], package_name,
                config, "shot_level_sensitivity", "G_builds", pair["equivalenceStatus"],
                bool(pair["sameUsedSlotBudget"]))
            shot_rows.append(row)
    final_rows.extend(shot_rows)

    # Add full-route and stage summaries into reproducibility manifest.
    target_summary = {}
    stage_summary = {}
    for package_name in packages:
        target_summary[package_name] = metrics([r for r in final_rows if r["package"] == package_name and r["scenario"] == "target_route"])
        stage_summary[package_name] = metrics([r for r in final_rows if r["package"] == package_name and r["scenario"] == "stage_route"])
    calibration_table = family_grid + stage_grid_f + stage_grid_g + profile_grid
    write_csv(OUT / "RESULTADOS_PAQUETES_EFG.csv", final_rows)
    write_csv(OUT / "BUSQUEDA_PARAMETROS_I04.csv", calibration_table)
    write_csv(OUT / "ABLACIONES_I04.csv", ablation_rows + shot_rows)

    split_manifest = defaultdict(set)
    for row in v03_fav + v03_neutral:
        split_manifest[split_for_monster(int(row["monsterId"]))].add(int(row["monsterId"]))
    all_monsters = {int(m["id_monstruo"]) for m in catalogs["monsters"]}
    calib_ids = sorted(i for i in all_monsters if split_for_monster(i) == "calibration")
    val_ids = sorted(i for i in all_monsters if split_for_monster(i) == "validation")
    config_document = {
        "status": "experimental_candidates_not_approved",
        "model": "damage_model_v4.py: I03 mechanic baseline plus scoped family/stage/element/profile overrides",
        "baselineReference": "I03 integral and v0.3 baseline retained unchanged for comparison",
        "trainingProtocol": {
            "split": "SHA-256 deterministic monster-level holdout; all hitzones for one monster stay in one partition",
            "calibrationMonsterIds": calib_ids, "validationMonsterIds": val_ids,
            "candidateSearchRows": len(train_sample), "candidateSearchProfiles": sorted({r['profile'] for r in train_sample}),
            "validationRowsInI03FavorableCsv": sum(1 for r in v03_fav if split_for_monster(int(r['monsterId'])) == 'validation'),
            "parametersFitOn": "calibration split only; validation rows were withheld from grid ranking",
            "sampleRule": "at most 8 deterministic hitzones per profile from calibration monsters for search; final candidate metrics resimulate full 762/900 rows",
            "metrics": "Raw losses prioritized, then per-profile/per-weakness-band distance to design interval and large excess penalties",
        },
        "packages": packages,
        "selectedFamilyGridValues": e_config.get("byFamily", {}),
        "selectedStageOnlyValuesF": f_config.get("byStage", {}),
        "selectedStageDeltasG": g_stage_config.get("byStage", {}),
        "selectedProfileExceptionsG": g_config.get("byProfile", {}),
        "calibrationSummaries": package_summaries,
        "targetRouteSummaries": target_summary,
        "progressionSummaries": stage_summary,
        "searchRows": calibration_table,
        "ablationSummaries": {name: metrics([r for r in ablation_rows if r['package'] == name])
                              for name in sorted({r['package'] for r in ablation_rows})},
        "limitations": [
            "C favorable/neutral tests preserve the I03 one-hitzone-per-row screen; they are not anatomical trajectories.",
            "Route tests retain I03 configured anatomy tokens; they are repeatable exposure assumptions, not observed aim or hit rate.",
            "The stage set contains 29 rarity-window pairs (14 low, 5 high, 6 regular G, 4 Deviant); missing pairs are unavailable observations, not wins/losses.",
            "Same used jewel slots do not imply equivalent skills; rows preserve equivalenceStatus and sameJewelSlotsSpent.",
            "Weapon rarity windows approximate progression. The bow DB has no craft recipe/unlock table; weapon fabricability is not certified.",
            "No talisman table; saved stage build optimization is bounded and the present work reuses those builds rather than proving a legal/global optimum.",
            "60 releases are not DPS; stamina, cadence, real trajectories, misses, openings, monster HP and Recomp runtime are not measured.",
            "The source model's bow formulas/coating assumptions and proposed elemental Power Shot/Shot Up bonuses still require Recomp validation.",
        ],
        "inputs": {
            str(CSV_V03.relative_to(PROJECT)): hashlib.sha256(CSV_V03.read_bytes()).hexdigest(),
            str(PAIRS_V02.relative_to(PROJECT)): hashlib.sha256(PAIRS_V02.read_bytes()).hexdigest(),
            str(STAGES_V03.relative_to(PROJECT)): hashlib.sha256(STAGES_V03.read_bytes()).hexdigest(),
            str(WEAPON_DB.relative_to(PROJECT)): hashlib.sha256(WEAPON_DB.read_bytes()).hexdigest(),
            str(GEAR_DB.relative_to(PROJECT)): hashlib.sha256(GEAR_DB.read_bytes()).hexdigest(),
        },
        "outputRows": len(final_rows),
    }
    (OUT / "PARAMETROS_PAQUETES_EFG.json").write_text(json.dumps(config_document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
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
