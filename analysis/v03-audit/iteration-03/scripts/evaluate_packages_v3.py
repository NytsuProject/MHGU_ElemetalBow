from __future__ import annotations

import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
ITERATION = SCRIPT_DIR.parent
PROJECT = ITERATION.parents[2]
AUDIT_ROOT = ITERATION.parent
sys.path.insert(0, str(SCRIPT_DIR))
sys.path.insert(0, str(AUDIT_ROOT / "iteration-02"))

import damage_model_v3 as dm
import build_optimizer as bo
from simulation_helpers_v3 import simulate_profile

WEAPON_DB = PROJECT / "DB" / "mhgu_elemental_bow.sqlite"
GEAR_DB = PROJECT / "DB" / "mhgu_armaduras_joyas.sqlite"
PAIR_FILE = ITERATION / "results" / "equal_slot_builds_v2.json"
OUT = ITERATION / "results"

PACKAGES: list[dict[str, Any]] = [
    {
        "name": "v03_baseline",
        "label": "Baseline v0.3",
        "rawFactor": 0.70, "elementOffset": 0.00,
        "powerShotElement": 1.10, "shotUpElement": 1.05,
        "elementCoatingCapacity": 20,
        "elementCoating1Multiplier": 1.35, "elementCoating2Multiplier": 1.50,
        "retypeC4": True,
    },
    {
        "name": "conservador",
        "label": "Conservador",
        "rawFactor": 0.75, "elementOffset": 0.10,
        "powerShotElement": 1.10, "shotUpElement": 1.05,
        "elementCoatingCapacity": 20,
        "elementCoating1Multiplier": 1.35, "elementCoating2Multiplier": 1.50,
        "retypeC4": True,
    },
    {
        "name": "especializacion_elemental",
        "label": "Especialización elemental",
        "rawFactor": 0.75, "elementOffset": 0.20,
        "powerShotElement": 1.15, "shotUpElement": 1.10,
        "elementCoatingCapacity": 20,
        "elementCoating1Multiplier": 1.35, "elementCoating2Multiplier": 1.50,
        "retypeC4": True,
    },
    {
        "name": "recubrimientos_eficiencia",
        "label": "Recubrimientos y eficiencia",
        "rawFactor": 0.70, "elementOffset": 0.10,
        "powerShotElement": 1.10, "shotUpElement": 1.05,
        "elementCoatingCapacity": 50,
        "elementCoating1Multiplier": 1.35, "elementCoating2Multiplier": 1.50,
        "retypeC4": True,
    },
    {
        "name": "integral",
        "label": "Rebalance integral",
        "rawFactor": 0.80, "elementOffset": 0.20,
        "powerShotElement": 1.15, "shotUpElement": 1.10,
        "elementCoatingCapacity": 50,
        "elementCoating1Multiplier": 1.45, "elementCoating2Multiplier": 1.60,
        "retypeC4": True,
    },
]

ELEMENT_COLUMN = {"Fuego": "fuego", "Agua": "agua", "Hielo": "hielo",
                  "Trueno": "trueno", "Dragon": "dragon"}


def pct(a: float, b: float) -> float | None:
    return round((a / b - 1.0) * 100.0, 3) if b else None


def record_damage(profile: str, mode: str, scenario: str, package: dict[str, Any],
                  monster_id: int, monster: str, zone_id: int, part: str,
                  elem_hz: int, shot_hz: int, elemental: dict, raw: dict) -> dict:
    e = elemental["v03"]
    r = raw["v03"]
    delta = pct(e["testTotal"], r["testTotal"])
    return {
        "package": package["name"], "profile": profile, "buildMode": mode,
        "scenario": scenario, "monsterId": monster_id, "monster": monster,
        "hitzoneId": zone_id, "part": part, "elementHitzone": elem_hz,
        "shotHitzone": shot_hz, "weaknessBand": weakness_band(elem_hz),
        "elementRaw60": round(e["testRaw"], 3),
        "elementDamage60": round(e["testElement"], 3),
        "elementTotal60": round(e["testTotal"], 3),
        "elementCoating": e["coating"], "elementCoatingCapacity": e["coatingCapacityUnits"],
        "rawDamage60": round(r["testRaw"], 3),
        "rawElementDamage60": round(r["testElement"], 3),
        "rawTotal60": round(r["testTotal"], 3),
        "rawCoating": r["coating"], "rawCoatingCapacity": r["coatingCapacityUnits"],
        "elementVsRawPct": delta,
        "elementWins": bool(delta is not None and delta > 0),
    }


def weakness_band(value: int) -> str:
    if value >= 30:
        return "muy_alta"
    if value >= 20:
        return "clara"
    if value >= 15:
        return "moderada"
    return "fuera_de_favorable"


def favorable_hitzones(catalogs: dict) -> list[dict]:
    monsters = {int(m["id_monstruo"]): m for m in catalogs["monsters"]}
    result = []
    for zone in catalogs["hitzones"]:
        if zone["estado_tabla"] != "A" or not zone["nombre_resuelto"] or zone["es_slot_interno"]:
            continue
        monster = monsters.get(int(zone["id_monstruo"]))
        if not monster:
            continue
        shot_hz = int(zone["disparo"] or 0)
        if shot_hz < 45:
            continue
        for element, column in ELEMENT_COLUMN.items():
            element_hz = int(zone[column] or 0)
            if element_hz < 15:
                continue
            result.append({
                "monsterId": int(zone["id_monstruo"]), "monster": monster["nombre_es"],
                "zoneId": int(zone["id_hitzona"]), "part": zone["nombre_parte_es"],
                "element": element, "elementHitzone": element_hz,
                "shotHitzone": shot_hz, "weaknessBand": weakness_band(element_hz),
            })
    return result


def neutral_hitzones(catalogs: dict) -> list[dict]:
    monsters = {int(m["id_monstruo"]): m for m in catalogs["monsters"]}
    result = []
    for zone in catalogs["hitzones"]:
        if zone["estado_tabla"] != "A" or not zone["nombre_resuelto"] or zone["es_slot_interno"]:
            continue
        monster = monsters.get(int(zone["id_monstruo"]))
        if not monster or int(zone["disparo"] or 0) < 45:
            continue
        for element, column in ELEMENT_COLUMN.items():
            element_hz = int(zone[column] or 0)
            if element_hz <= 5:
                result.append({
                    "monsterId": int(zone["id_monstruo"]), "monster": monster["nombre_es"],
                    "zoneId": int(zone["id_hitzona"]), "part": zone["nombre_parte_es"],
                    "element": element, "elementHitzone": element_hz,
                    "shotHitzone": int(zone["disparo"] or 0), "weaknessBand": "neutral_resistente",
                })
    return result


def selected_target(profile: str) -> tuple[int, int]:
    definition = next(x for x in bo.ELEMENTAL_PROFILES if f"{x[0]}/{x[1]}" == profile)
    return int(definition[3]), int(definition[4])


def weapon_only_progression(pair_data: dict, catalogs: dict) -> list[dict]:
    """Stage proxy screen using the best matching weapon and no armor skills."""
    windows = [("Bajo_rango_proxy", 1, 3), ("Alto_rango_proxy", 4, 6),
               ("G_regular_proxy", 7, 10), ("Desviante_rareza_11", 11, 11)]
    bows = catalogs["bows"]
    rows = []
    for pair in pair_data["modeB"]["pairs"]:
        profile = pair["profile"]
        shot = pair["shotType"]
        element = pair["element"]
        monster_id, zone_id = selected_target(profile)
        for stage, low, high in windows:
            elemental_candidates = [b for b in bows if b["carga3_tipo"] == shot
                and b["elemento"] == element and int(b["num_cargas_naturales"]) >= 3
                and low <= int(b["rareza"]) <= high]
            raw_candidates = [b for b in bows if b["carga3_tipo"] == shot
                and b["elemento"] in {"Ninguno", "None"}
                and int(b["num_cargas_naturales"]) >= 3
                and low <= int(b["rareza"]) <= high]
            for package in PACKAGES:
                best_by_side = {}
                for side, candidates in (("elemental", elemental_candidates), ("raw", raw_candidates)):
                    scored = []
                    for bow in candidates:
                        request = {
                            "bowLevelId": int(bow["id_nivel"]), "armorIds": {}, "jewels": [],
                            "monsterId": monster_id, "defaultHitzoneId": zone_id,
                            "state": "A", "charge": 3, "combo": "power", "coating": "auto",
                            "distanceMultiplier": 1.5, "questMultiplier": 1.0, "shotsPerTest": 60,
                        }
                        result = dm.simulate(request, catalogs, package)
                        variant = result["rebalance"]
                        scored.append((float(variant["testDamage"]), bow, variant))
                    best_by_side[side] = max(scored, key=lambda x: x[0]) if scored else None
                eb, rb = best_by_side["elemental"], best_by_side["raw"]
                e_damage = eb[0] if eb else None
                r_damage = rb[0] if rb else None
                rows.append({
                    "package": package["name"], "profile": profile, "rarityStageProxy": stage,
                    "rarityMin": low, "rarityMax": high,
                    "elementalCandidateCount": len(elemental_candidates),
                    "rawCandidateCount": len(raw_candidates),
                    "loadUpCandidatesExcluded": sum(1 for b in bows if b["carga3_tipo"] == shot
                        and int(b["num_cargas_naturales"]) < 3 and low <= int(b["rareza"]) <= high
                        and (b["elemento"] == element or b["elemento"] in {"Ninguno", "None"})),
                    "elementalWinsWeaponOnly": bool(e_damage is not None and r_damage is not None and e_damage > r_damage),
                    "elementalVsRawPct": pct(e_damage, r_damage) if e_damage is not None and r_damage is not None else None,
                    "elementalDamage60": round(e_damage, 3) if e_damage is not None else None,
                    "rawDamage60": round(r_damage, 3) if r_damage is not None else None,
                    "elementalWeaponId": int(eb[1]["id_nivel"]) if eb else None,
                    "elementalWeaponName": eb[1]["nombre_es"] if eb else None,
                    "elementalRarity": int(eb[1]["rareza"]) if eb else None,
                    "elementalRaw": int(eb[1]["raw"]) if eb else None,
                    "elementalValue": int(eb[1]["elemento_valor"]) if eb else None,
                    "rawWeaponId": int(rb[1]["id_nivel"]) if rb else None,
                    "rawWeaponName": rb[1]["nombre_es"] if rb else None,
                    "rawRarity": int(rb[1]["rareza"]) if rb else None,
                    "rawBowRaw": int(rb[1]["raw"]) if rb else None,
                    "sameEquipmentInvestment": "both sides use no armor, jewels or talisman; weapon and coating differences remain",
                    "interpretation": "rarity-screen only; no armor skills, so bows requiring Load Up for charge 3 are excluded; not a legal progression build because weapon unlock recipes are absent",
                })
    return rows


def selected_weapon_rarity_audit(pair_data: dict, catalogs: dict) -> list[dict]:
    bow_by_id = {int(b["id_nivel"]): b for b in catalogs["bows"]}
    result = []
    for pair in pair_data["modeB"]["pairs"]:
        elemental = bow_by_id[int(pair["elemental"]["bowId"])]
        raw = bow_by_id[int(pair["physical"]["bowId"])]
        result.append({
            "profile": pair["profile"],
            "elementalBow": elemental["nombre_es"], "elementalRarity": int(elemental["rareza"]),
            "elementalC3": f"{elemental['carga3_tipo']} {elemental['carga3_nivel']}",
            "rawBow": raw["nombre_es"], "rawRarity": int(raw["rareza"]),
            "rawC3": f"{raw['carga3_tipo']} {raw['carga3_nivel']}",
            "rarityGapElementalMinusRaw": int(elemental["rareza"]) - int(raw["rareza"]),
            "sameRarity": int(elemental["rareza"]) == int(raw["rareza"]),
            "elementalWeaponLevelId": int(elemental["id_nivel"]),
            "rawWeaponLevelId": int(raw["id_nivel"]),
        })
    return result


def run() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    if not WEAPON_DB.is_file() or not GEAR_DB.is_file():
        raise FileNotFoundError("No encuentro las dos bases locales esperadas.")
    catalogs = dm.load_catalogs(WEAPON_DB, GEAR_DB)
    pair_data = json.loads(PAIR_FILE.read_text(encoding="utf-8"))
    monster_names = {int(m["id_monstruo"]): m["nombre_es"] for m in catalogs["monsters"]}
    zone_by_id = {int(z["id_hitzona"]): z for z in catalogs["hitzones"]}
    favorable = favorable_hitzones(catalogs)
    neutral = neutral_hitzones(catalogs)
    profiles = {p["profile"]: p for p in pair_data["modeB"]["pairs"]}
    all_rows: list[dict] = []

    for package in PACKAGES:
        print(f"Paquete {package['name']}: targets A/B y hitzones favorables", flush=True)
        for mode_key in ("modeA", "modeB"):
            mode = "A" if mode_key == "modeA" else "B"
            for pair in pair_data[mode_key]["pairs"]:
                profile = pair["profile"]
                monster_id, zone_id = selected_target(profile)
                monster_name = monster_names.get(monster_id, str(monster_id))
                zone = zone_by_id[zone_id]
                for scenario, distributed in (("A_objetivo_fijo", False), ("B_ruta_anatomica", True)):
                    e = simulate_profile(pair["elemental"], catalogs, monster_id, zone_id,
                                         distributed, package)
                    r = simulate_profile(pair["physical"], catalogs, monster_id, zone_id,
                                         distributed, package)
                    row = record_damage(profile, mode, scenario, package, monster_id,
                                        monster_name, zone_id, zone["nombre_parte_es"],
                                        int(zone[ELEMENT_COLUMN[next(x[1] for x in bo.ELEMENTAL_PROFILES if f"{x[0]}/{x[1]}" == profile)]] or 0),
                                        int(zone["disparo"] or 0), e, r)
                    row["equivalenceStatus"] = pair["equivalenceStatus"]
                    row["sameJewelsSpent"] = bool(pair["sameUsedSlotBudget"])
                    row["jewelSlotsSpentElemental"] = pair["jewelSlotsUsedElemental"]
                    row["jewelSlotsSpentRaw"] = pair["jewelSlotsUsedPhysical"]
                    all_rows.append(row)

        # Complete catalog sweep: mode B builds, all visible A-state body zones
        # with a good bow hitzone and at least a moderate elemental hitzone.
        for profile, pair in profiles.items():
            element = next(x[1] for x in bo.ELEMENTAL_PROFILES if f"{x[0]}/{x[1]}" == profile)
            for scenario, candidates in (("C_catalogo_hitzones", favorable),
                                         ("C_neutral_resistente", neutral)):
                matched_zones = [z for z in candidates if z["element"] == element]
                for i, target in enumerate(matched_zones, 1):
                    e = simulate_profile(pair["elemental"], catalogs, target["monsterId"],
                                         target["zoneId"], False, package)
                    r = simulate_profile(pair["physical"], catalogs, target["monsterId"],
                                         target["zoneId"], False, package)
                    all_rows.append(record_damage(profile, "B", scenario, package,
                        target["monsterId"], target["monster"], target["zoneId"], target["part"],
                        target["elementHitzone"], target["shotHitzone"], e, r))
                    if i % 75 == 0:
                        print(f"  {profile} {scenario}: {i}/{len(matched_zones)} hitzones", flush=True)

    # Save detailed rows as CSV for review by other analysts.
    detail_path = OUT / "comparaciones_paquetes_v3.csv"
    fields = list(dict.fromkeys(key for row in all_rows for key in row.keys()))
    with detail_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(all_rows)

    # Strict per-favorable-hit-zone acceptance check, not just an average.
    summaries = []
    grouped = defaultdict(list)
    for row in all_rows:
        grouped[(row["package"], row["scenario"], row["buildMode"])].append(row)
    for package in PACKAGES:
        for scenario in ("A_objetivo_fijo", "B_ruta_anatomica", "C_catalogo_hitzones", "C_neutral_resistente"):
          for mode in (("A", "B") if scenario in ("A_objetivo_fijo", "B_ruta_anatomica") else ("B",)):
            selected = grouped[(package["name"], scenario, mode)]
            if not selected:
                continue
            changes = [x["elementVsRawPct"] for x in selected if x["elementVsRawPct"] is not None]
            by_profile = defaultdict(list)
            for row in selected:
                by_profile[row["profile"]].append(row)
            profile_rows = []
            for profile, values in sorted(by_profile.items()):
                deltas = [x["elementVsRawPct"] for x in values if x["elementVsRawPct"] is not None]
                profile_rows.append({
                    "profile": profile, "count": len(deltas),
                    "wins": sum(x > 0 for x in deltas),
                    "losses": sum(x < 0 for x in deltas),
                    "meanPct": round(sum(deltas) / len(deltas), 3) if deltas else None,
                    "worstPct": min(deltas) if deltas else None,
                })
            worst = min((x for x in selected if x["elementVsRawPct"] is not None),
                        key=lambda x: x["elementVsRawPct"], default=None)
            band_summaries = []
            for band, values in sorted({
                band: [x for x in selected if x["weaknessBand"] == band]
                for band in {x["weaknessBand"] for x in selected}
            }.items()):
                vals = [x["elementVsRawPct"] for x in values if x["elementVsRawPct"] is not None]
                target_range = {"moderada": (5, 12), "clara": (10, 20), "muy_alta": (15, 25)}.get(band)
                band_summaries.append({
                    "band": band, "count": len(vals), "wins": sum(x > 0 for x in vals),
                    "meanPct": round(sum(vals) / len(vals), 3) if vals else None,
                    "minimumPct": min(vals) if vals else None,
                    "maximumPct": max(vals) if vals else None,
                    "insideDesignBand": (sum(target_range[0] <= x <= target_range[1] for x in vals)
                                         if target_range else None),
                })
            summaries.append({
                "package": package["name"], "label": package["label"], "scenario": scenario,
                "buildMode": mode, "comparisonCount": len(changes),
                "wins": sum(x > 0 for x in changes), "losses": sum(x < 0 for x in changes),
                "meanPct": round(sum(changes) / len(changes), 3) if changes else None,
                "medianPct": round(median(changes), 3) if changes else None,
                "minimumPct": min(changes) if changes else None,
                "maximumPct": max(changes) if changes else None,
                "allFavorableRowsWin": bool(changes and min(changes) > 0) if scenario == "C_catalogo_hitzones" else None,
                "worstMatchup": worst,
                "profileBreakdown": profile_rows,
                "weaknessBands": band_summaries,
            })

    stage_weapon_only = weapon_only_progression(pair_data, catalogs)
    stage_path = OUT / "progresion_armas_sin_habilidades_v3.csv"
    if stage_weapon_only:
        with stage_path.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(stage_weapon_only[0].keys()))
            writer.writeheader()
            writer.writerows(stage_weapon_only)
    selected_rarity_audit = selected_weapon_rarity_audit(pair_data, catalogs)
    selected_rarity_path = OUT / "auditoria_rareza_armas_elegidas_v3.csv"
    with selected_rarity_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(selected_rarity_audit[0].keys()))
        writer.writeheader()
        writer.writerows(selected_rarity_audit)

    stage_summary = []
    for package in PACKAGES:
        for stage in ("Bajo_rango_proxy", "Alto_rango_proxy", "G_regular_proxy", "Desviante_rareza_11"):
            rows = [r for r in stage_weapon_only if r["package"] == package["name"]
                    and r["rarityStageProxy"] == stage]
            paired = [r for r in rows if r["elementalVsRawPct"] is not None]
            deltas = [r["elementalVsRawPct"] for r in paired]
            stage_summary.append({
                "package": package["name"], "stageProxy": stage,
                "pairedProfileCount": len(paired), "elementalWins": sum(x > 0 for x in deltas),
                "elementalLosses": sum(x < 0 for x in deltas),
                "meanPct": round(sum(deltas) / len(deltas), 3) if deltas else None,
                "minimumPct": min(deltas) if deltas else None,
            })

    result = {
        "status": "local_screening_simulation_not_game_runtime_validation",
        "baseline": "corrected Iteration 02 paired build data; v0.3 constants",
        "packagesAre": "explicit exploratory screening configurations; prior study had not numerically defined these four package names",
        "packageDefinitions": PACKAGES,
        "favorableDefinition": "estado A; resolved visible body part; not internal slot; shot hitzone >=45; corresponding element hitzone >=15. C assigns every impact to that body part and is a controlled single-zone screen, not a trajectory.",
        "neutralDefinition": "same visible A-state and shot>=45 filter, with matching element hitzone<=5; screens whether Raw retains advantage where that element contributes little.",
        "models": {
            "A_objetivo_fijo": "existing optimizer target matchup; all impacts on one selected hitzone",
            "B_ruta_anatomica": "existing configurable anatomical route; not observed in-game trajectory",
            "C_catalogo_hitzones": "complete catalog sweep of qualifying elemental/shot hitzones, mode B legal G builds, one body zone per row",
        },
        "limitations": [
            "Mode B pairs spend the same jewel-slot count; their active skill tiers can differ.",
            "No talisman table is available; builds omit talismans.",
            "The coating capacity/multipliers in packages are experimental balance assumptions, not asserted MHGU original values.",
            "Damage per 60 releases is not DPS and excludes real cadence, stamina, movement, misses, stagger, and quest HP scaling beyond x1.0.",
            "No weapon material recipe or weapon unlock table is present in the local bow database; exact stage/farming claims require another source.",
        ],
        "summary": summaries,
        "selectedBowRarityAudit": selected_rarity_audit,
        "selectedBowRarityAuditCsv": str(selected_rarity_path),
        "weaponOnlyProgression": stage_weapon_only,
        "weaponOnlyProgressionCsv": str(stage_path),
        "weaponOnlyProgressionSummary": stage_summary,
        "detailCsv": str(detail_path),
        "detailRows": len(all_rows),
    }
    summary_path = OUT / "resumen_paquetes_v3.json"
    summary_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {len(all_rows)} rows to {detail_path}")
    print(f"Saved package summary to {summary_path}")
    for row in summaries:
        print(row["package"], row["scenario"], "n", row["comparisonCount"],
              "wins/losses", row["wins"], row["losses"], "mean/min",
              row["meanPct"], row["minimumPct"], "all favorable win", row["allFavorableRowsWin"])
    return result


if __name__ == "__main__":
    run()
