from __future__ import annotations

import csv
import json
import sqlite3
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
ITERATION = SCRIPT_DIR.parent
PROJECT = ITERATION.parents[2]
AUDIT_ROOT = ITERATION.parent
sys.path.insert(0, str(AUDIT_ROOT / "iteration-02"))
sys.path.insert(0, str(AUDIT_ROOT / "iteration-02" / "scripts"))
sys.path.insert(0, str(SCRIPT_DIR))

import build_optimizer as bo
import damage_model_v3 as dm
import match_build_slot_budgets_v2 as matcher
from simulation_helpers_v3 import simulate_profile

WEAPON_DB = PROJECT / "DB" / "mhgu_elemental_bow.sqlite"
GEAR_DB = PROJECT / "DB" / "mhgu_armaduras_joyas.sqlite"
PAIR_DATA = ITERATION / "results" / "equal_slot_builds_v2.json"
WEAPON_SCREEN = ITERATION / "results" / "progresion_armas_sin_habilidades_v3.csv"
OUTPUT_JSON = ITERATION / "results" / "builds_progresion_v3.json"
OUTPUT_CSV = ITERATION / "results" / "comparacion_builds_progresion_v3.csv"

STAGES = [
    {"name": "Bajo_rango_proxy", "rarity": (1, 3), "maxGuildHr": 3,
     "maxVillageStars": 6, "armorRanks": {"Bajo"}, "jewelGuildHr": 3, "jewelVillageStars": 6},
    {"name": "Alto_rango_proxy", "rarity": (4, 6), "maxGuildHr": 7,
     "maxVillageStars": 10, "armorRanks": {"Bajo", "Alto"}, "jewelGuildHr": 7, "jewelVillageStars": 10},
    {"name": "G_regular_proxy", "rarity": (7, 10), "maxGuildHr": 13,
     "maxVillageStars": 10, "armorRanks": {"Bajo", "Alto", "G"}, "jewelGuildHr": 13, "jewelVillageStars": 10},
    {"name": "Desviante_rareza_11", "rarity": (11, 11), "maxGuildHr": 13,
     "maxVillageStars": 10, "armorRanks": {"Bajo", "Alto", "G", "Desviante"}, "jewelGuildHr": 13, "jewelVillageStars": 10},
]

PACKAGE_CONFIGS = [
    {"name": "v03_baseline", "rawFactor": .70, "elementOffset": 0,
     "powerShotElement": 1.10, "shotUpElement": 1.05,
     "elementCoatingCapacity": 20, "elementCoating1Multiplier": 1.35,
     "elementCoating2Multiplier": 1.50, "retypeC4": True},
    {"name": "conservador", "rawFactor": .75, "elementOffset": .10,
     "powerShotElement": 1.10, "shotUpElement": 1.05,
     "elementCoatingCapacity": 20, "elementCoating1Multiplier": 1.35,
     "elementCoating2Multiplier": 1.50, "retypeC4": True},
    {"name": "especializacion_elemental", "rawFactor": .75, "elementOffset": .20,
     "powerShotElement": 1.15, "shotUpElement": 1.10,
     "elementCoatingCapacity": 20, "elementCoating1Multiplier": 1.35,
     "elementCoating2Multiplier": 1.50, "retypeC4": True},
    {"name": "recubrimientos_eficiencia", "rawFactor": .70, "elementOffset": .10,
     "powerShotElement": 1.10, "shotUpElement": 1.05,
     "elementCoatingCapacity": 50, "elementCoating1Multiplier": 1.35,
     "elementCoating2Multiplier": 1.50, "retypeC4": True},
    {"name": "integral", "rawFactor": .80, "elementOffset": .20,
     "powerShotElement": 1.15, "shotUpElement": 1.10,
     "elementCoatingCapacity": 50, "elementCoating1Multiplier": 1.45,
     "elementCoating2Multiplier": 1.60, "retypeC4": True},
]


def _connect_ro(path: Path) -> sqlite3.Connection:
    return sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)


def load_stage_data(base_data: dict[str, Any], stage: dict[str, Any]) -> tuple[dict[str, Any], dict[str, int]]:
    """Replace the G-only equipment pool with recipe-backed items available by stage gates."""
    data = {**base_data}
    conn = _connect_ro(GEAR_DB)
    try:
        armor_recipe_counts = {int(aid): int(count) for aid, count in conn.execute(
            "select id_armadura,count(*) from armadura_materiales group by id_armadura")}
        armor_rows: dict[int, dict[str, Any]] = {}
        query = """
            select * from armaduras_artillero
            where equipable_artillero=1 and genero='Ambos'
              and tipo_cazador in ('Artillero','Ambos','Espadachin_Cabeza_Universal')
              and es_evento=0 and es_arena=0 and exclusivo_mhxx_jp=0
        """
        armor_cursor = conn.execute(query)
        armor_columns = [d[0] for d in armor_cursor.description]
        for raw in armor_cursor:
            row = dict(zip(armor_columns, raw))
            aid = int(row["id_armadura"])
            if row["rango"] not in stage["armorRanks"] or armor_recipe_counts.get(aid, 0) <= 0:
                continue
            guild = row["desbloqueo_gremio_hr"]
            village = row["desbloqueo_aldeana_estrellas"]
            unlocked = ((guild is not None and int(guild) <= stage["maxGuildHr"])
                        or (village is not None and int(village) <= stage["maxVillageStars"]))
            if unlocked:
                armor_rows[aid] = row

        armor_skills: dict[int, dict[int, int]] = {}
        for aid, tree, points in conn.execute("select id_armadura,id_arbol,puntos from armadura_puntos_habilidad"):
            aid = int(aid)
            if aid in armor_rows:
                armor_skills.setdefault(aid, {})[int(tree)] = int(points)

        jewel_recipe_counts = {int(jid): int(count) for jid, count in conn.execute(
            "select id_joya,count(*) from joya_recetas group by id_joya")}
        jewel_unlocks = {}
        for jid, guild, village in conn.execute(
            "select id_joya,desbloqueo_gremio_hr,desbloqueo_aldeana_estrellas from joyas"):
            unlocked = ((guild is not None and int(guild) <= stage["jewelGuildHr"])
                        or (village is not None and int(village) <= stage["jewelVillageStars"]))
            if unlocked and jewel_recipe_counts.get(int(jid), 0) > 0:
                jewel_unlocks[int(jid)] = True

        parts = {part: [] for part, _ in bo.PARTS}
        for row in armor_rows.values():
            part = row["parte_en"]
            if part in parts:
                parts[part].append(row)
        for values in parts.values():
            values.sort(key=lambda row: (row["nombre_en"], int(row["id_armadura"])))

        data["armorRows"] = armor_rows
        data["armorSkills"] = armor_skills
        data["armorRecipes"] = {aid: armor_recipe_counts[aid] for aid in armor_rows}
        data["armorByPart"] = parts
        data["jewelById"] = {jid: item for jid, item in base_data["jewelById"].items()
                             if int(jid) in jewel_unlocks}
        data["jewelRecipes"] = {jid: jewel_recipe_counts[jid] for jid in data["jewelById"]}
        return data, {"armorCount": len(armor_rows), "jewelCount": len(data["jewelById"]),
                      "recipeBackedArmorCount": len(armor_rows),
                      "recipeBackedJewelCount": len(data["jewelById"])}
    finally:
        conn.close()


def damage_delta(pair: dict, catalogs: dict, monster_id: int, zone_id: int,
                 distributed: bool, config: dict) -> dict:
    e = simulate_profile(pair["elemental"], catalogs, monster_id, zone_id, distributed, config)["v03"]
    r = simulate_profile(pair["physical"], catalogs, monster_id, zone_id, distributed, config)["v03"]
    pct = round((e["testTotal"] / r["testTotal"] - 1) * 100, 3) if r["testTotal"] else None
    return {"elementRaw60": e["testRaw"], "elementDamage60": e["testElement"],
            "elementTotal60": e["testTotal"], "elementCoating": e["coating"],
            "elementCapacity": e["coatingCapacityUnits"],
            "rawDamage60": r["testRaw"], "rawTotal60": r["testTotal"],
            "rawCoating": r["coating"], "rawCapacity": r["coatingCapacityUnits"],
            "elementVsRawPct": pct}


def run() -> dict:
    pair_data = json.loads(PAIR_DATA.read_text(encoding="utf-8"))
    stage_rows = list(csv.DictReader(WEAPON_SCREEN.open(encoding="utf-8-sig", newline="")))
    baseline_weapons = {(r["profile"], r["rarityStageProxy"]): r for r in stage_rows
                        if r["package"] == "v03_baseline"}
    base_data = bo.load_optimizer_data(WEAPON_DB, GEAR_DB)
    definitions = {p["label"]: p for p in bo.profile_definitions(base_data)}
    monsters = {int(m["id_monstruo"]): m for m in base_data["catalogs"]["monsters"]}
    results = []

    for stage in STAGES:
        print(f"Etapa {stage['name']}: creando pool por rango/desbloqueo", flush=True)
        stage_data, equipment_counts = load_stage_data(base_data, stage)
        for pair_index, existing_pair in enumerate(pair_data["modeB"]["pairs"], 1):
            profile = existing_pair["profile"]
            screen = baseline_weapons.get((profile, stage["name"]))
            if not screen or not screen.get("elementalWeaponId") or not screen.get("rawWeaponId"):
                continue
            e_profile = {**definitions[profile], "bowId": int(screen["elementalWeaponId"])}
            shot = existing_pair["shotType"]
            raw_label = f"Raw/{shot}"
            r_profile = {**definitions[raw_label], "bowId": int(screen["rawWeaponId"])}
            print(f"  [{pair_index}/15] {profile}: arma elemental {e_profile['bowId']} vs Raw {r_profile['bowId']}", flush=True)
            e_opt = bo.optimize_profile(e_profile, stage_data, beam_width=300,
                                        armor_limit=4, jewel_beam=16)
            r_opt = bo.optimize_profile(r_profile, stage_data, beam_width=300,
                                        armor_limit=4, jewel_beam=16)
            matched = matcher.select_pair(e_opt, r_opt, "B")
            matched["elemental"]["craftStatus"] = f"recipe-backed, stage-filtered equipment; no talisman; {stage['name']}"
            matched["physical"]["craftStatus"] = f"recipe-backed, stage-filtered equipment; no talisman; {stage['name']}"

            # The selected target monster/hitzone is the same role-specific matchup used by the previous study.
            profile_def = next(x for x in bo.ELEMENTAL_PROFILES if f"{x[0]}/{x[1]}" == profile)
            monster_id, zone_id = int(profile_def[3]), int(profile_def[4])
            zone = next(z for z in stage_data["catalogs"]["hitzones"] if int(z["id_hitzona"]) == zone_id)
            package_rows = {}
            for config in PACKAGE_CONFIGS:
                fixed = damage_delta(matched, stage_data["catalogs"], monster_id, zone_id, False, config)
                routed = damage_delta(matched, stage_data["catalogs"], monster_id, zone_id, True, config)
                package_rows[config["name"]] = {"scenarioA": fixed, "scenarioB": routed}
            results.append({
                "stage": stage["name"], "rarityWindow": list(stage["rarity"]),
                "profile": profile, "shotType": shot, "element": existing_pair["element"],
                "monsterId": monster_id, "monster": monsters.get(monster_id, {}).get("nombre_es"),
                "hitzoneId": zone_id, "part": zone["nombre_parte_es"],
                "elementHitzone": int(zone[dm.ELEMENT_COLUMN[existing_pair["element"]]] or 0),
                "shotHitzone": int(zone["disparo"] or 0),
                "elementalWeapon": matched["elemental"]["bow"],
                "rawWeapon": matched["physical"]["bow"],
                "elementalWeaponId": matched["elemental"]["bowId"],
                "rawWeaponId": matched["physical"]["bowId"],
                "elementalBuild": matched["elemental"], "rawBuild": matched["physical"],
                "sharedJewelSlotSpend": matched["jewelSlotsUsedElemental"],
                "elementalSkillsFulfilled": matched["elemental"]["fulfilled"],
                "rawSkillsFulfilled": matched["physical"]["fulfilled"],
                "equivalentRoleCount": matched["equivalentRoleCount"],
                "availableStageArmor": equipment_counts["armorCount"],
                "availableStageJewels": equipment_counts["jewelCount"],
                "packages": package_rows,
            })

    OUTPUT_JSON.write_text(json.dumps({
        "status": "stage_build_screen_by_local_gear_unlocks_weapon_rarity_proxy",
        "method": "Per rarity window choose the weapon with highest v0.3 weapon-only result on the role target, then optimize stage-eligible recipe-backed armor/jewels and pair at equal used jewel-slot cost.",
        "optimizerLimits": {"armorBeamWidth": 300, "armorCandidates": 4,
                            "jewelBeamPerCost": 16, "optimalityProven": False},
        "stageFilters": [{k: (sorted(v) if isinstance(v, set) else v)
                          for k, v in stage.items()} for stage in STAGES],
        "limitations": [
            "Weapon stages use rarity windows as a proxy because the local weapon database has no weapon recipe or unlock table.",
            "The weapon is selected by a no-armor v0.3 screen; this can differ from the build-optimal weapon.",
            "Armor and jewel pools use local recipe rows and guild/village unlock fields, but the bounded optimizer is not globally optimal.",
            "No talisman table exists; builds omit talismans.",
            "Mode B pairs spend the same number of jewel slots; skill roles and tiers can differ.",
            "Damage is 60 modeled bow releases, not DPS or an in-game measurement.",
        ],
        "pairCount": len(results), "pairs": results,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    csv_rows = []
    for row in results:
        out = {k: v for k, v in row.items() if k not in {"elementalBuild", "rawBuild", "packages"}}
        for package, scenarios in row["packages"].items():
            for scenario_name, damage in scenarios.items():
                for key, value in damage.items():
                    out[f"{package}_{scenario_name}_{key}"] = value
        csv_rows.append(out)
    if csv_rows:
        with OUTPUT_CSV.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
            writer.writeheader()
            writer.writerows(csv_rows)
    print(f"Guardados {len(results)} pares de build en {OUTPUT_JSON}")
    print(f"Resumen tabular: {OUTPUT_CSV}")
    return {"pairs": len(results), "csv": str(OUTPUT_CSV), "json": str(OUTPUT_JSON)}


if __name__ == "__main__":
    run()
