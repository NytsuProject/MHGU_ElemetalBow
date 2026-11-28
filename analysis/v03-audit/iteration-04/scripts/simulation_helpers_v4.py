from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT.parent / "iteration-02"))

import damage_model_v4 as dm
from build_optimizer import PARTS, SHOT_ROUTE


GEN_MATCHUPS = [
    ("Khezu", 65, 240), ("Glavenus", 96, 635), ("Rajang", 113, 877),
    ("Seltas", 40, 12), ("Rathian", 67, 266),
]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def base_request(build: dict, monster_id: int, zone_id: int) -> dict:
    armor = {part_name: piece["id"] for (db_part, part_name) in PARTS
             for piece in build["pieces"] if piece["slot"] == db_part}
    return {
        "bowLevelId": int(build["bowId"]), "armorIds": armor,
        "jewels": build["jewelPlacements"], "monsterId": int(monster_id),
        "defaultHitzoneId": int(zone_id), "state": "A", "charge": 3,
        "combo": "power", "coating": "auto", "distanceMultiplier": 1.5,
        "questMultiplier": 1.0, "shotsPerTest": 60,
    }


def _preferred_zone(zone_rows: list[dict], token: str, fallback: int) -> int:
    found = next((row for row in zone_rows
                  if token in row["nombre_parte_es"].lower()), None)
    return int(found["id_hitzona"]) if found else int(fallback)


def route_ids(catalogs: dict, monster: int, shot: str, default: int) -> list[int]:
    zones = [row for row in catalogs["hitzones"]
             if int(row["id_monstruo"]) == int(monster) and row["estado_tabla"] == "A"]
    return [_preferred_zone(zones, token, default) for token in SHOT_ROUTE[shot]]


def zone_overrides(request: dict, catalogs: dict,
                   config: dm.VariantConfig | dict[str, Any]) -> dict[str, list[int]]:
    state = dm._build_state(request, catalogs)
    max_charge = min(4, state["maxNaturalCharge"] + (1 if state["effects"]["loadUp"] else 0))
    routes = {}
    for variant in ("original", "rebalance"):
        weapon = dm._variant_weapon(state["bow"], variant, config)
        sequence = dm._sequence(weapon, 3, max_charge, "power", variant, config)
        for index, attack in enumerate(sequence):
            path = route_ids(catalogs, int(request["monsterId"]),
                             attack["shotType"], int(request["defaultHitzoneId"]))
            routes[f"{variant}:{index}"] = [path[i % len(path)] for i in range(len(attack["mvs"]))]
    return routes


def _variant_summary(variant: dict) -> dict:
    attacks = []
    for attack in variant["attacks"]:
        attacks.append({
            "label": attack["label"], "shotType": attack["shotType"],
            "shotLevel": attack["shotLevel"], "charge": attack["charge"],
            "motionValues": attack["mvs"], "raw": attack["raw"],
            "element": attack["element"], "total": attack["total"],
            "uncoatedRaw": attack["uncoatedRaw"],
            "uncoatedElement": attack["uncoatedElement"],
            "uncoatedTotal": attack["uncoatedTotal"],
            "hitzones": [hit["hitzoneId"] for hit in attack["hits"]],
        })
    return {
        "weapon": variant["weapon"], "chargeCap": variant["maxCharge"],
        "coating": variant["coating"], "coatingLabel": variant["coatingLabel"],
        "coatingAvailable": variant["coatingAvailable"],
        "coatingCapacityUnits": variant["coatingCapacity"],
        "sequenceRaw": variant["comboRaw"], "sequenceElement": variant["comboElement"],
        "sequenceTotal": variant["comboDamage"], "testRaw": variant["testRaw"],
        "testElement": variant["testElement"], "testTotal": variant["testDamage"],
        "actions": attacks,
    }


def simulate_profile(build: dict, catalogs: dict, monster_id: int, zone_id: int,
                     distributed: bool, config: dm.VariantConfig | dict[str, Any] | None = None) -> dict:
    request = base_request(build, monster_id, zone_id)
    selected_config = config or dm.V03_CONFIG
    if distributed:
        request["zoneOverrides"] = zone_overrides(request, catalogs, selected_config)
    result = dm.simulate(request, catalogs, selected_config)
    return {
        "buildLabel": build["label"], "monsterId": monster_id, "zoneId": zone_id,
        "scenario": "distributed_anatomical_route" if distributed else "all_impacts_same_zone",
        "routeInterpretation": "configurable anatomical exposure; not an observed in-game trajectory" if distributed else "all impacts use one selected hitzone; upper-bound exposure",
        "requestConditions": {"state": "A", "charge": 3, "combo": "charged release plus Power Shot",
                              "distanceMultiplier": 1.5, "questMultiplier": 1.0,
                              "testActions": 60, "coatingConsumption": "one per bow release baseline"},
        "buildActualSkills": result["build"]["activeSkills"],
        "buildSkillPoints": result["build"]["skillPoints"],
        "original": _variant_summary(result["original"]),
        "v03": _variant_summary(result["rebalance"]),
        "originalVsV03": {"sequenceDelta": result["delta"]["combo"],
                           "sequenceDeltaPct": result["delta"]["percent"],
                           "actions60Delta": result["delta"]["test"],
                           "actions60DeltaPct": result["delta"]["testPercent"]},
        "warnings": result["warnings"],
    }


def _pair_comparison(elemental: dict, physical: dict) -> dict:
    def pct(a: float, b: float) -> float | None:
        return round((a / b - 1) * 100, 2) if b else None
    return {
        "original": {
            "sequenceDeltaPct": pct(elemental["original"]["sequenceTotal"], physical["original"]["sequenceTotal"]),
            "actions60DeltaPct": pct(elemental["original"]["testTotal"], physical["original"]["testTotal"]),
            "elementalDamage": elemental["original"]["testElement"],
            "physicalDamage": physical["original"]["testRaw"],
            "totalDamageElementalBuild": elemental["original"]["testTotal"],
            "totalDamageRawBuild": physical["original"]["testTotal"],
        },
        "v03": {
            "sequenceDeltaPct": pct(elemental["v03"]["sequenceTotal"], physical["v03"]["sequenceTotal"]),
            "actions60DeltaPct": pct(elemental["v03"]["testTotal"], physical["v03"]["testTotal"]),
            "elementalDamage": elemental["v03"]["testElement"],
            "physicalDamageElementalBuild": elemental["v03"]["testRaw"],
            "physicalDamageRawBuild": physical["v03"]["testRaw"],
            "totalDamageElementalBuild": elemental["v03"]["testTotal"],
            "totalDamageRawBuild": physical["v03"]["testTotal"],
            "coatingElemental": {"type": elemental["v03"]["coating"],
                                 "capacity": elemental["v03"]["coatingCapacityUnits"]},
            "coatingRaw": {"type": physical["v03"]["coating"],
                           "capacity": physical["v03"]["coatingCapacityUnits"]},
        },
    }


def build_reference(build: dict) -> dict:
    return {
        "label": build["label"], "bowId": build["bowId"], "bow": build["bow"],
        "targetSkillEvaluation": build["targetSkillEvaluation"],
        "fulfilled": build["fulfilled"], "coverage": build["coverage"],
        "pieces": build["pieces"], "jewels": build["jewels"],
        "availableSlots": build["availableSlots"], "usedSlots": build["usedSlots"],
        "unusedSlots": build["unusedSlots"], "effects": build["effects"],
    }


def generate(pair_data: dict, catalogs: dict) -> tuple[dict, dict]:
    full_pairs = []
    summaries = []
    modes = [("A", pair_data["modeA"]["pairs"]), ("B", pair_data["modeB"]["pairs"])]
    for mode_name, pairs in modes:
        mode_pairs = []
        for pair_index, pair in enumerate(pairs, start=1):
            print(f"Mode {mode_name}: {pair_index}/{len(pairs)} {pair['profile']}", flush=True)
            elemental_build, physical_build = pair["elemental"], pair["physical"]
            monster, zone = int(elemental_build["bowId"] and pair["elemental"].get("monsterId", 0) or 0), 0
            # The selected profile matchup is fixed in the build manifest and recovered from its profile label.
            profile_entry = next(p for p in pair_data["modeA"]["pairs"] if p["profile"] == pair["profile"])
            element_name = profile_entry["element"]
            # Weapon/profile matchup IDs mirror the verified v0.3 selection.
            matchup = next(row for row in __import__("build_optimizer").ELEMENTAL_PROFILES
                           if row[0] == pair["shotType"] and row[1] == element_name)
            _, _, _, monster, zone = matchup
            scenario_a = {
                "elemental": simulate_profile(elemental_build, catalogs, monster, zone, False),
                "physical": simulate_profile(physical_build, catalogs, monster, zone, False),
            }
            scenario_a["comparison"] = _pair_comparison(scenario_a["elemental"], scenario_a["physical"])
            scenario_b = {
                "elemental": simulate_profile(elemental_build, catalogs, monster, zone, True),
                "physical": simulate_profile(physical_build, catalogs, monster, zone, True),
            }
            scenario_b["comparison"] = _pair_comparison(scenario_b["elemental"], scenario_b["physical"])
            scenario_c = []
            for name, mid, zid in GEN_MATCHUPS:
                e = simulate_profile(elemental_build, catalogs, mid, zid, True)
                r = simulate_profile(physical_build, catalogs, mid, zid, True)
                scenario_c.append({"monster": name, "monsterId": mid, "zoneId": zid,
                                   "elemental": e, "physical": r,
                                   "comparison": _pair_comparison(e, r)})
            wins = sum(row["comparison"]["v03"]["actions60DeltaPct"] > 0
                       for row in scenario_c)
            mean = round(sum(row["comparison"]["v03"]["actions60DeltaPct"]
                             for row in scenario_c) / len(scenario_c), 2)
            result_pair = {
                "profile": pair["profile"], "mode": mode_name,
                "comparisonMode": pair["comparisonMode"],
                "equivalenceStatus": pair["equivalenceStatus"],
                "targetComparison": pair["targetComparison"],
                "sharedSlotBudget": pair["sharedSlotBudget"],
                "jewelSlotsUsedElemental": pair["jewelSlotsUsedElemental"],
                "jewelSlotsUsedPhysical": pair["jewelSlotsUsedPhysical"],
                "availableSlotsElemental": pair["elementalAvailableSlots"],
                "availableSlotsPhysical": pair["physicalAvailableSlots"],
                "capacityDifference": pair["availableCapacityDifferenceElementalMinusPhysical"],
                "elementalBuild": build_reference(elemental_build),
                "physicalBuild": build_reference(physical_build),
                "scenarioA": scenario_a, "scenarioB": scenario_b, "scenarioC": scenario_c,
            }
            mode_pairs.append(result_pair)
            summaries.append({
                "profile": pair["profile"], "mode": mode_name,
                "equivalenceStatus": pair["equivalenceStatus"],
                "scenarioA60Pct": scenario_a["comparison"]["v03"]["actions60DeltaPct"],
                "scenarioB60Pct": scenario_b["comparison"]["v03"]["actions60DeltaPct"],
                "scenarioC60Wins": wins, "scenarioC60Of5": len(scenario_c),
                "scenarioCMean60Pct": mean,
            })
        full_pairs.append({"mode": mode_name, "pairs": mode_pairs})

    heavy = pair_data["rawHeavy"]["candidate"]
    heavy_a = simulate_profile(heavy, catalogs, 128, 1059, False)
    heavy_b = simulate_profile(heavy, catalogs, 128, 1059, True)
    heavy_c = [{"monster": name, "monsterId": mid, "zoneId": zid,
                "result": simulate_profile(heavy, catalogs, mid, zid, True)}
               for name, mid, zid in GEN_MATCHUPS]
    full = {
        "status": "simulated_estimates_not_recomp_runtime_measurements",
        "formulaVersion": "v0.3 constants with audit component model and explicit config",
        "variantConfig": {"rawFactor": 0.70, "elementBands": "unchanged v0.3",
                          "powerShotElement": 1.10, "shotUpElement": 1.05,
                          "retypeC4": True},
        "buildModes": {"A": "objectives equivalent by role and exact requested tier; pair marked not_equivalent if any role fails",
                       "B": "best found legal loadouts in retained frontiers, same used jewel-slot cost per pair; not claimed skill-equivalent"},
        "conditions": {"charge": 3, "combo": "one charged release plus one Power Shot release",
                       "questMultiplier": 1.0, "distanceMultiplier": 1.5,
                       "testActions": 60, "actionDefinition": "individual bow release; Power Shot is one release",
                       "state": "A", "coatingMode": "automatic model choice; one unit consumed per release baseline"},
        "scenarioDefinitions": {
            "A": "all impacts assigned to one fixed matchup hitzone; upper-bound exposure",
            "B": "configurable anatomical route across selected zones on the same monster; not measured trajectory",
            "C": "five fixed generalist monster/zone matchups using the configurable route; same matchups for both builds",
        },
        "pairsByMode": full_pairs,
        "rawHeavy": {"build": build_reference(heavy), "scenarioA": heavy_a,
                      "scenarioB": heavy_b, "scenarioC": heavy_c},
        "summary": summaries,
    }
    return full, {"summary": summaries,
                  "buildModeCounts": {mode: len(rows) for mode, rows in modes},
                  "rawHeavyScenarios": {"A": 1, "B": 1, "C": len(GEN_MATCHUPS)},
                  "matchupCount": sum(len(rows) * (2 + len(GEN_MATCHUPS)) for _, rows in modes)}


def baseline_build_changes(real_data: dict, pair_data: dict, old_real_path: Path,
                           gear_db: Path) -> dict:
    old = json.loads(old_real_path.read_text(encoding="utf-8"))
    old_by = {row["label"]: row for row in old["profiles"]}
    conn = dm._connect(gear_db)
    tiers = {}
    try:
        for row in conn.execute("select id_arbol,puntos_requeridos,nombre_es,nombre_en from habilidades_activadas"):
            if int(row["puntos_requeridos"]) > 0:
                tiers.setdefault(int(row["id_arbol"]), []).append({
                    "threshold": int(row["puntos_requeridos"]),
                    "name": row["nombre_es"], "nameEn": row["nombre_en"],
                })
    finally:
        conn.close()
    for values in tiers.values():
        values.sort(key=lambda x: x["threshold"])
    changed = []
    lower_tier = []
    for profile in real_data["profiles"]:
        build = profile["bestFoundLegalCandidate"]
        before = old_by.get(profile["label"])
        if before is None:
            continue
        old_ids = tuple(piece["id"] for piece in before["pieces"])
        new_ids = tuple(piece["id"] for piece in build["pieces"])
        old_placements = sorted((int(x.get("jewelId", x.get("id_joya", 0))), x.get("equipment"))
                                for x in before.get("jewelPlacements", before.get("jewels", [])))
        new_placements = sorted((int(x["jewelId"]), x["equipment"]) for x in build["jewelPlacements"])
        if old_ids != new_ids or old_placements != new_placements:
            changed.append({"profile": profile["label"], "oldArmorIds": old_ids,
                            "newArmorIds": new_ids, "oldJewels": old_placements,
                            "newJewels": new_placements})
        points = {int(k): int(v) for k, v in before.get("skillPoints", {}).items()}
        for tree, target in before.get("targets", {}).items():
            if before.get("targetSkillsActive", {}).get(str(tree)):
                actual = max((skill for skill in tiers.get(int(tree), [])
                              if points.get(int(tree), 0) >= skill["threshold"]),
                             key=lambda x: x["threshold"], default=None)
                if actual and int(actual["threshold"]) < int(target):
                    lower_tier.append({"profile": profile["label"], "treeId": int(tree),
                                       "targetPoints": int(target), "actualPoints": points.get(int(tree), 0),
                                       "actualThreshold": int(actual["threshold"]),
                                       "actualSkillName": actual["name"]})
    mode_a_equiv = sum(pair["equivalenceStatus"] == "equivalent" for pair in pair_data["modeA"]["pairs"])
    mode_b_equiv = sum(pair["equivalenceStatus"] == "equivalent" for pair in pair_data["modeB"]["pairs"])
    return {"oldActiveTreeBooleanFalsePositivesRecomputed": lower_tier,
            "oldLowerTierObjectiveCount": len(lower_tier),
            "bestFoundBuildsChangedFromIteration01": changed,
            "bestFoundBuildsChangedCount": len(changed),
            "bestFoundBuildCountCompared": len(real_data["profiles"]),
            "modeAEquivalentPairCount": mode_a_equiv,
            "modeAPairCount": len(pair_data["modeA"]["pairs"]),
            "modeBEquivalentPairCount": mode_b_equiv,
            "modeBPairCount": len(pair_data["modeB"]["pairs"])}


def main() -> int:
    parser = argparse.ArgumentParser(description="Regenerate scenarios A/B/C for both build modalities.")
    parser.add_argument("--weapon-db", type=Path, required=True)
    parser.add_argument("--gear-db", type=Path, required=True)
    parser.add_argument("--pairs", type=Path, default=ROOT / "audit_v03_v2" / "equal_slot_builds_v2.json")
    parser.add_argument("--real-builds", type=Path, default=ROOT / "audit_v03_v2" / "real_builds_v2.json")
    parser.add_argument("--baseline-real-builds", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=ROOT / "audit_v03_v2" / "sim_results_v2.json.gz")
    parser.add_argument("--index", type=Path, default=ROOT / "audit_v03_v2" / "sim_results_v2_index.json")
    parser.add_argument("--baseline-summary", type=Path, default=ROOT / "audit_v03_v2" / "baseline_comparison_v2.json")
    args = parser.parse_args()
    for path in (args.output, args.index, args.baseline_summary):
        if path.exists():
            raise FileExistsError(f"Refusing to overwrite {path}")
    catalogs = dm.load_catalogs(args.weapon_db, args.gear_db)
    pair_data = json.loads(args.pairs.read_text(encoding="utf-8"))
    real_data = json.loads(args.real_builds.read_text(encoding="utf-8"))
    full, index = generate(pair_data, catalogs)
    compressed = gzip.compress(json.dumps(full, ensure_ascii=False, separators=(",", ":")).encode("utf-8"),
                               compresslevel=9, mtime=0)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(compressed)
    index.update({"sourceFile": args.output.name,
                  "sourceSha256": sha256_bytes(compressed),
                  "uncompressedSha256": sha256_bytes(gzip.decompress(compressed)),
                  "scenarioDefinitions": full["scenarioDefinitions"],
                  "summary": full["summary"]})
    args.index.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    baseline = baseline_build_changes(real_data, pair_data, args.baseline_real_builds,
                                      args.gear_db)
    args.baseline_summary.write_text(json.dumps(baseline, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {args.output} ({len(full['summary'])} paired summaries) and {args.index}")
    print(f"Best-found armor/jewel loadouts changed vs iteration 01: {baseline['bestFoundBuildsChangedCount']}/19")
    print(f"False lower-tier completions in old boolean metric: {baseline['oldLowerTierObjectiveCount']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
