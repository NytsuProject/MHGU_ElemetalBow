from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import damage_model_v2 as dm
from generate_results_v2 import GEN_MATCHUPS, simulate_profile


BASE = {"rawFactor": 0.70, "elementOffset": 0.0,
        "powerShotElement": 1.10, "shotUpElement": 1.05,
        "retypeC4": True}
CONFIGS = [
    {"name": "base_v03", **BASE},
    {"name": "raw_factor_065", **{**BASE, "rawFactor": 0.65}},
    {"name": "raw_factor_075", **{**BASE, "rawFactor": 0.75}},
    {"name": "element_bands_minus_010", **{**BASE, "elementOffset": -0.10}},
    {"name": "element_bands_plus_010", **{**BASE, "elementOffset": 0.10}},
    {"name": "power_shot_element_100", **{**BASE, "powerShotElement": 1.00}},
    {"name": "power_shot_element_110", **{**BASE, "powerShotElement": 1.10}},
    {"name": "shot_up_element_100", **{**BASE, "shotUpElement": 1.00}},
    {"name": "shot_up_element_105", **{**BASE, "shotUpElement": 1.05}},
    {"name": "fourth_charge_retype_off", **{**BASE, "retypeC4": False}},
    {"name": "fourth_charge_retype_on", **{**BASE, "retypeC4": True}},
]


def calculate_pair_matchup(pair: dict, catalogs: dict, monster_id: int,
                           zone_id: int, config: dict[str, Any],
                           monster_name: str) -> dict:
    cfg = dm._variant_config(config)
    elemental = simulate_profile(pair["elemental"], catalogs, monster_id, zone_id,
                                 True, cfg)
    physical = simulate_profile(pair["physical"], catalogs, monster_id, zone_id,
                                True, cfg)
    e, r = elemental["v03"], physical["v03"]
    pct = round((e["testTotal"] / r["testTotal"] - 1) * 100, 2) if r["testTotal"] else None
    raw_pct = round((e["testRaw"] / r["testRaw"] - 1) * 100, 2) if r["testRaw"] else None
    elem_component_pct = round((e["testElement"] / r["testElement"] - 1) * 100, 2) if r["testElement"] else None
    return {
        "profile": pair["profile"], "mode": pair["comparisonMode"],
        "monster": monster_name, "monsterId": monster_id, "zoneId": zone_id,
        "configuration": config,
        "sameConfigurationAppliedToBoth": True,
        "elemental": {"rawDamage60": e["testRaw"], "elementDamage60": e["testElement"],
                      "totalDamage60": e["testTotal"], "coating": e["coating"],
                      "coatingCapacity": e["coatingCapacityUnits"],
                      "charge3": {"shotType": e["actions"][0]["shotType"],
                                  "shotLevel": e["actions"][0]["shotLevel"]},
                      "charge4": _c4_record(e)},
        "physical": {"rawDamage60": r["testRaw"], "elementDamage60": r["testElement"],
                     "totalDamage60": r["testTotal"], "coating": r["coating"],
                     "coatingCapacity": r["coatingCapacityUnits"],
                     "charge3": {"shotType": r["actions"][0]["shotType"],
                                 "shotLevel": r["actions"][0]["shotLevel"]},
                     "charge4": _c4_record(r)},
        "elementalVsPhysicalPct": pct,
        "rawComponentPct": raw_pct,
        "elementComponentPct": elem_component_pct,
        "scenarioConditions": {"charge": 3, "combo": "charged release + Power Shot",
                               "missionMultiplier": 1.0, "distanceMultiplier": 1.5,
                               "actions": 60, "coatingConsumption": "one per release"},
    }


def _c4_record(variant: dict) -> dict:
    row = next((attack for attack in variant["actions"] if attack["charge"] == 4), None)
    return ({"shotType": row["shotType"], "shotLevel": row["shotLevel"],
             "motionValues": row["motionValues"]} if row else {"present": False})


def _aggregate(rows: list[dict], base_rows: list[dict] | None = None) -> dict:
    by_profile: dict[str, list[dict]] = {}
    for row in rows:
        by_profile.setdefault(row["profile"], []).append(row)
    profile_means = {name: round(sum(x["elementalVsPhysicalPct"] for x in values
                                     if x["elementalVsPhysicalPct"] is not None)
                                 / max(1, sum(x["elementalVsPhysicalPct"] is not None for x in values)), 2)
                     for name, values in by_profile.items()}
    deltas = []
    if base_rows is not None:
        base = {(x["profile"], x["monster"], x["mode"]): x["elementalVsPhysicalPct"] for x in base_rows}
        for row in rows:
            key = (row["profile"], row["monster"], row["mode"])
            before = base.get(key)
            after = row["elementalVsPhysicalPct"]
            if before is not None and after is not None:
                deltas.append(after - before)
    values = [row["elementalVsPhysicalPct"] for row in rows
              if row["elementalVsPhysicalPct"] is not None]
    wins = sum(x > 0 for x in values)
    losses = sum(x < 0 for x in values)
    ties = sum(x == 0 for x in values)
    return {
        "comparisonCount": len(rows), "validPctCount": len(values),
        "wins": wins, "losses": losses, "ties": ties,
        "profilesWithPositiveMean": sum(x > 0 for x in profile_means.values()),
        "profileCount": len(profile_means), "profileMeans": profile_means,
        "meanAcrossMatchupsPct": round(sum(values) / max(1, len(values)), 2),
        "meanChangeFromBasePercentagePoints": round(sum(deltas) / len(deltas), 2) if deltas else 0.0,
        "matchupsChangedFromBase": sum(abs(x) > 1e-9 for x in deltas),
    }


def run_sensitivity(pair_data: dict, catalogs: dict) -> dict:
    modes = [("A", pair_data["modeA"]["pairs"]), ("B", pair_data["modeB"]["pairs"])]
    all_results = []
    baseline: dict[str, list[dict]] = {"A": [], "B": []}
    aggregate_by_config = []
    for config_index, config in enumerate(CONFIGS, start=1):
        print(f"Configuration {config_index}/{len(CONFIGS)}: {config['name']}", flush=True)
        rows_by_mode = {"A": [], "B": []}
        for mode, pairs in modes:
            for pair in pairs:
                for monster_name, monster_id, zone_id in GEN_MATCHUPS:
                    row = calculate_pair_matchup(pair, catalogs, monster_id,
                                                  zone_id, config, monster_name)
                    row["buildMode"] = mode
                    rows_by_mode[mode].append(row)
        for mode in ("A", "B"):
            previous = baseline[mode] if config["name"] != "base_v03" else None
            aggregate = _aggregate(rows_by_mode[mode], previous)
            aggregate_by_config.append({"config": config, "buildMode": mode, **aggregate})
            if config["name"] == "base_v03":
                baseline[mode] = rows_by_mode[mode]
            all_results.extend(rows_by_mode[mode])
    indexed = {(row["buildMode"], row["profile"], row["monsterId"],
                row["zoneId"], row["configuration"]["name"]): row
               for row in all_results}
    asymmetry_rows = []
    for mode, pairs in modes:
        for pair in pairs:
            for monster_name, monster_id, zone_id in GEN_MATCHUPS:
                off = indexed[(mode, pair["profile"], monster_id, zone_id,
                               "fourth_charge_retype_off")]
                base = indexed[(mode, pair["profile"], monster_id, zone_id, "base_v03")]
                base_raw = base["physical"]["totalDamage60"]
                elemental_off = off["elemental"]["totalDamage60"]
                old_asymmetric = round((elemental_off / base_raw - 1) * 100, 2) if base_raw else None
                symmetric = off["elementalVsPhysicalPct"]
                row = {
                    "profile": pair["profile"], "buildMode": mode,
                    "monster": monster_name, "monsterId": monster_id, "zoneId": zone_id,
                    "elementalDamageWithRetypeOff": elemental_off,
                    "rawDamageWithRetypeOnFromBase": base_raw,
                    "rawDamageWithRetypeOff": off["physical"]["totalDamage60"],
                    "legacyAsymmetricPercent": old_asymmetric,
                    "symmetricPercent": symmetric,
                    "symmetryCorrectionPercentagePoints": round(symmetric - old_asymmetric, 2)
                    if symmetric is not None and old_asymmetric is not None else None,
                }
                asymmetry_rows.append(row)
                off.setdefault("asymmetryAudit", {})["legacyAsymmetricPercent"] = old_asymmetric
                off["asymmetryAudit"]["correctionPercentagePoints"] = row["symmetryCorrectionPercentagePoints"]
    asymmetry_summary = []
    for mode in ("A", "B"):
        rows = [x for x in asymmetry_rows if x["buildMode"] == mode]
        old_values = [x["legacyAsymmetricPercent"] for x in rows
                      if x["legacyAsymmetricPercent"] is not None]
        new_values = [x["symmetricPercent"] for x in rows if x["symmetricPercent"] is not None]
        corrections = [x["symmetryCorrectionPercentagePoints"] for x in rows
                       if x["symmetryCorrectionPercentagePoints"] is not None]
        asymmetry_summary.append({
            "buildMode": mode, "matchupCount": len(rows),
            "legacyAsymmetricMeanPct": round(sum(old_values)/len(old_values), 2) if old_values else None,
            "symmetricMeanPct": round(sum(new_values)/len(new_values), 2) if new_values else None,
            "meanSymmetryCorrectionPercentagePoints": round(sum(corrections)/len(corrections), 2) if corrections else None,
            "changedMatchups": sum(abs(x) > 1e-9 for x in corrections),
        })
    return {
        "status": "symmetric_one_factor_sensitivity_not_v04_recommendation",
        "method": "Every row recalculates both builds from their saved legal loadouts, using one explicit configuration object and the same five matchups; no global monkey-patching.",
        "configurations": CONFIGS,
        "testedFactors": {
            "rawFactor": [0.65, 0.70, 0.75],
            "elementBands": ["v0.3", "v0.3 - 0.10", "v0.3 + 0.10"],
            "powerShotElement": [1.00, 1.10],
            "shotUpElement": [1.00, 1.05],
            "fourthChargeRetype": [False, True],
        },
        "proposalStatus": {
            "powerShotElement": "proposed project factor, not confirmed original MHGU skill/mechanic",
            "shotUpElement": "proposed project factor, not confirmed original MHGU skill/mechanic",
        },
        "buildModes": {"A": "objective-equivalent target tiers; some pairs may be marked non-equivalent",
                       "B": "best found legal builds; target skills need not match"},
        "aggregateResults": aggregate_by_config,
        "fourthChargeAsymmetryAudit": {
            "purpose": "reconstruct the old comparison on the corrected builds, using elemental C4-retype-off damage against raw C4-retype-on baseline, then compare to the symmetric off/off result",
            "results": asymmetry_summary,
            "matchups": asymmetry_rows,
        },
        "comparisons": all_results,
        "comparisonCount": len(all_results),
        "comparisonsPerConfigurationPerBuildMode": 75,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Symmetric v0.3 one-factor sensitivity sweep.")
    parser.add_argument("--weapon-db", type=Path, required=True)
    parser.add_argument("--gear-db", type=Path, required=True)
    parser.add_argument("--pairs", type=Path, default=ROOT / "audit_v03_v2" / "equal_slot_builds_v2.json")
    parser.add_argument("--output", type=Path, default=ROOT / "audit_v03_v2" / "sensitivity_v2.json")
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(f"Refusing to overwrite {args.output}")
    catalogs = dm.load_catalogs(args.weapon_db, args.gear_db)
    pairs = json.loads(args.pairs.read_text(encoding="utf-8"))
    result = run_sensitivity(pairs, catalogs)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n",
                           encoding="utf-8")
    for row in result["aggregateResults"]:
        print(row["config"]["name"], row["buildMode"],
              "mean", row["meanAcrossMatchupsPct"], "wins/losses/ties",
              row["wins"], row["losses"], row["ties"],
              "changed vs base", row["matchupsChangedFromBase"])
    print(f"Wrote {args.output}; {result['comparisonCount']} recalculated pair-matchups.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

