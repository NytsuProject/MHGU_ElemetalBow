"""Read-only MHGU bow build and damage model.

The two SQLite files are opened with SQLite's mode=ro flag.  No database is
created, migrated, or written by this application.
"""

from __future__ import annotations

import math
import sqlite3
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
WEAPON_DB = ROOT / "DB" / "mhgu_elemental_bow.sqlite"
GEAR_DB = ROOT / "DB" / "mhgu_armaduras_joyas.sqlite"

NORMAL_ELEMENTS = {"Fuego", "Agua", "Hielo", "Trueno", "Dragon", "Dragón"}
ELEMENT_TREE = {"Fuego": 27, "Agua": 28, "Trueno": 29, "Hielo": 30, "Dragon": 31, "Dragón": 31}
ELEMENT_COLUMN = {
    "Fuego": "fuego",
    "Agua": "agua",
    "Hielo": "hielo",
    "Trueno": "trueno",
    "Dragon": "dragon",
    "Dragón": "dragon",
}

# Shot type and shot level motion values are per impact, as percentages of raw.
SHOT_MVS = {
    "Rapid": {
        1: [12], 2: [12, 4], 3: [12, 4, 3],
        4: [12, 4, 3, 2], 5: [12, 4, 3, 3],
    },
    "Pierce": {
        1: [4, 4, 4], 2: [4, 4, 4, 4],
        3: [4, 4, 4, 4, 4], 4: [4, 4, 4, 4, 4],
        5: [4, 4, 4, 4, 4],
    },
    "Spread": {
        1: [4, 5, 4], 2: [5, 6, 5],
        3: [4, 5, 5, 5, 4], 4: [4, 5, 6, 5, 4],
        5: [5, 5, 6, 5, 5],
    },
    "Heavy": {1: [11], 2: [14], 3: [17], 4: [19], 5: [20]},
}

CHARGE_RAW = {1: 0.4, 2: 1.0, 3: 1.5, 4: 1.7}
CHARGE_ELEMENT = {1: 0.7, 2: 0.85, 3: 1.0, 4: 1.125}
SHOT_UP_RAW = {"Rapid": 1.10, "Pierce": 1.10, "Spread": 1.30, "Heavy": 1.10}
COATING_MULTIPLIER = {"power1": 1.35, "power2": 1.50, "element1": 1.35, "element2": 1.50}


@dataclass(frozen=True)
class VariantConfig:
    """Explicit experimental settings for the rebalance calculation."""

    raw_factor: float = 0.70
    element_offset: float = 0.0
    power_shot_element: float = 1.10
    shot_up_element: float = 1.05
    retype_c4: bool = True
    element_coating_capacity: int = 20
    element_coating1_multiplier: float = 1.35
    element_coating2_multiplier: float = 1.50


V03_CONFIG = VariantConfig()


def _stage_key(weapon: dict[str, Any] | None) -> str | None:
    if not weapon:
        return None
    rarity = int(weapon.get("rareza", 0) or 0)
    if rarity <= 3:
        return "Bajo_rango_proxy"
    if rarity <= 6:
        return "Alto_rango_proxy"
    if rarity <= 10:
        return "G_regular_proxy"
    return "Desviante_rareza_11"


def _resolved_config(config: VariantConfig | dict[str, Any] | None,
                     weapon: dict[str, Any] | None = None) -> dict[str, Any]:
    """Resolve global and scoped experimental settings for one bow level.

    Scoped layers apply in this order: family, stage, element, profile, weapon.
    The extension is local to Iteration 04; the original model/config remain intact.
    """
    defaults = {
        "rawFactor": V03_CONFIG.raw_factor,
        "elementOffset": V03_CONFIG.element_offset,
        "powerShotElement": V03_CONFIG.power_shot_element,
        "shotUpElement": V03_CONFIG.shot_up_element,
        "retypeC4": V03_CONFIG.retype_c4,
        "elementCoatingCapacity": V03_CONFIG.element_coating_capacity,
        "elementCoating1Multiplier": V03_CONFIG.element_coating1_multiplier,
        "elementCoating2Multiplier": V03_CONFIG.element_coating2_multiplier,
    }
    if isinstance(config, VariantConfig):
        defaults.update({
            "rawFactor": config.raw_factor,
            "elementOffset": config.element_offset,
            "powerShotElement": config.power_shot_element,
            "shotUpElement": config.shot_up_element,
            "retypeC4": config.retype_c4,
            "elementCoatingCapacity": config.element_coating_capacity,
            "elementCoating1Multiplier": config.element_coating1_multiplier,
            "elementCoating2Multiplier": config.element_coating2_multiplier,
        })
        return defaults
    if not isinstance(config, dict):
        return defaults
    scoped_keys = {"byFamily", "byStage", "byElement", "byProfile", "byWeaponId", "weaponOverrides"}
    defaults.update({k: v for k, v in config.items() if k not in scoped_keys})
    if weapon:
        family = weapon.get("carga3_tipo")
        element = weapon.get("elemento")
        profile = f"{family}/{element}" if family and element in NORMAL_ELEMENTS else None
        stage = _stage_key(weapon)
        weapon_id = str(weapon.get("id_nivel", ""))
        layers = (
            ("byFamily", family), ("byStage", stage), ("byElement", element),
            ("byProfile", profile), ("byWeaponId", weapon_id),
            ("weaponOverrides", weapon_id),
        )
        for scope, key in layers:
            values = config.get(scope, {}).get(key, {}) if key is not None else {}
            if values:
                values = dict(values)
                for source, target in (("rawFactorDelta", "rawFactor"),
                                      ("elementOffsetDelta", "elementOffset"),
                                      ("powerShotElementDelta", "powerShotElement"),
                                      ("shotUpElementDelta", "shotUpElement")):
                    if source in values:
                        defaults[target] = float(defaults[target]) + float(values.pop(source))
                defaults.update(values)
    return defaults


def _variant_config(config: VariantConfig | dict[str, Any] | None,
                    weapon: dict[str, Any] | None = None) -> VariantConfig:
    resolved = _resolved_config(config, weapon)
    return VariantConfig(
        raw_factor=float(resolved["rawFactor"]),
        element_offset=float(resolved["elementOffset"]),
        power_shot_element=float(resolved["powerShotElement"]),
        shot_up_element=float(resolved["shotUpElement"]),
        retype_c4=bool(resolved["retypeC4"]),
        element_coating_capacity=int(resolved["elementCoatingCapacity"]),
        element_coating1_multiplier=float(resolved["elementCoating1Multiplier"]),
        element_coating2_multiplier=float(resolved["elementCoating2Multiplier"]),
    )


def _connect(path: Path) -> sqlite3.Connection:
    if not path.is_file():
        raise FileNotFoundError(f"No se encontró la base local: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _rows(conn: sqlite3.Connection, sql: str, params: tuple = ()) -> list[dict[str, Any]]:
    return [dict(row) for row in conn.execute(sql, params)]


def load_catalogs(weapon_db: Path | str | None = None,
                  gear_db: Path | str | None = None) -> dict[str, Any]:
    """Load the local catalog once at launch; all source connections are read-only."""
    weapon_conn = _connect(Path(weapon_db) if weapon_db else WEAPON_DB)
    gear_conn = _connect(Path(gear_db) if gear_db else GEAR_DB)
    try:
        bows = _rows(weapon_conn, """
            SELECT n.*, r.nombre_final_es, r.nombre_final_kiranico_es,
                   r.nombre_final_en, r.elemento_final, r.elemento_valor_final,
                   r.raw_final, r.niveles_totales
            FROM arcos_niveles AS n
            JOIN arcos_ramas AS r ON r.id_arma = n.id_arma
            ORDER BY n.nombre_es, n.nivel
        """)

        armor = _rows(gear_conn, """
            SELECT id_armadura, id_familia, parte, parte_en, nombre_es,
                   nombre_es_fanpatch, nombre_en, tipo_cazador, genero,
                   rareza, rango, defensa_base, defensa_max, res_fuego,
                   res_agua, res_rayo, res_hielo, res_draco, ranuras,
                   ranuras_formato, es_torso_up, resumen_habilidades_es,
                   es_evento, es_arena, exclusivo_mhxx_jp
            FROM armaduras_artillero
            WHERE equipable_artillero = 1
              AND tipo_cazador IN ('Artillero', 'Ambos', 'Espadachin_Cabeza_Universal')
            ORDER BY parte, nombre_es, rareza
        """)
        armor_skills: dict[int, list[dict[str, Any]]] = defaultdict(list)
        for row in _rows(gear_conn, """
            SELECT id_armadura, id_arbol, nombre_arbol_es, puntos
            FROM armadura_puntos_habilidad ORDER BY id_armadura, id_arbol
        """):
            armor_skills[row["id_armadura"]].append({
                "treeId": row["id_arbol"], "name": row["nombre_arbol_es"], "points": row["puntos"]
            })
        for item in armor:
            item["skills"] = armor_skills.get(item["id_armadura"], [])

        jewels = _rows(gear_conn, """
            SELECT id_joya, nombre_es, nombre_kiranico_es, nombre_en, rareza,
                   ranuras_requeridas, ranuras_formato, id_arbol_positivo,
                   habilidad_positiva_es, puntos_positivos, id_arbol_negativo,
                   habilidad_negativa_es, puntos_negativos, resumen_habilidades_es,
                   es_clave_arco
            FROM joyas ORDER BY nombre_es
        """)
        jewel_skills: dict[int, list[dict[str, Any]]] = defaultdict(list)
        for row in _rows(gear_conn, """
            SELECT id_joya, id_arbol, nombre_arbol_es, puntos
            FROM joya_puntos_habilidad ORDER BY id_joya, id_arbol
        """):
            jewel_skills[row["id_joya"]].append({
                "treeId": row["id_arbol"], "name": row["nombre_arbol_es"], "points": row["puntos"]
            })
        for item in jewels:
            item["skills"] = jewel_skills.get(item["id_joya"], [])

        trees = _rows(gear_conn, """
            SELECT id_arbol, nombre_es, nombre_kiranico_es, nombre_en, es_clave_arco
            FROM arboles_habilidad ORDER BY nombre_es
        """)
        active_skills = _rows(gear_conn, """
            SELECT id_habilidad, id_arbol, puntos_requeridos, nombre_es,
                   nombre_en, descripcion_es, descripcion_en, es_compuesta,
                   efectos_compuestos_es
            FROM habilidades_activadas ORDER BY id_arbol, puntos_requeridos
        """)
        monsters = _rows(weapon_conn, """
            SELECT id_monstruo, nombre_es, nombre_en, nombre_kiranico_es,
                   clase, hp_base, estados_hitzone
            FROM monstruos
            WHERE es_monstruo_grande = 1 AND tiene_datos_combate = 1
            ORDER BY nombre_es
        """)
        hitzones = _rows(weapon_conn, """
            SELECT id_hitzona, id_monstruo, estado_tabla,
                   condicion_estado_es, indice_parte, nombre_parte_es,
                   nombre_resuelto, es_slot_interno, corte, impacto, disparo,
                   fuego, agua, hielo, trueno, dragon, aturdimiento, fatiga,
                   wex_disparo, mejor_elemento, mejor_elemento_valor
            FROM monstruo_hitzonas ORDER BY id_monstruo, estado_tabla, indice_parte
        """)
        return {
            "bows": bows,
            "armor": armor,
            "jewels": jewels,
            "trees": trees,
            "activeSkills": active_skills,
            "monsters": monsters,
            "hitzones": hitzones,
            "counts": {
                "bows": len(bows), "branches": len({b["id_arma"] for b in bows}),
                "armor": len(armor), "jewels": len(jewels), "monsters": len(monsters),
            },
        }
    finally:
        weapon_conn.close()
        gear_conn.close()


def _activated_skills(points: dict[int, int], active_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_tree: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for row in active_rows:
        by_tree[row["id_arbol"]].append(row)
    result = []
    for tree_id, total in points.items():
        eligible = []
        for row in by_tree.get(tree_id, []):
            threshold = row["puntos_requeridos"]
            if threshold > 0 and total >= threshold:
                eligible.append(row)
            elif threshold < 0 and total <= threshold:
                eligible.append(row)
        if not eligible:
            continue
        chosen = max(eligible, key=lambda r: r["puntos_requeridos"]) if total >= 0 else min(
            eligible, key=lambda r: r["puntos_requeridos"]
        )
        result.append({
            "treeId": tree_id,
            "points": total,
            "threshold": chosen["puntos_requeridos"],
            "name": chosen["nombre_es"],
            "nameEn": chosen["nombre_en"],
            "description": chosen["descripcion_es"],
            "compound": bool(chosen["es_compuesta"]),
            "compoundEffects": chosen["efectos_compuestos_es"],
        })
    return result


def _add_points(target: dict[int, int], skills: list[dict[str, Any]]) -> None:
    for skill in skills:
        target[skill["treeId"]] = target.get(skill["treeId"], 0) + int(skill["points"])


def _find_effect(skill_name: str, tree_id: int, threshold: int) -> tuple[str, int] | None:
    name = skill_name.lower()
    if tree_id == 18 and "attack up" in name:
        return "raw_flat", {10: 10, 15: 15, 20: 20}.get(threshold, 0)
    if tree_id == 18 and "attack down" in name:
        return "raw_flat", {-10: -5, -15: -10, -20: -15}.get(threshold, 0)
    if tree_id in {27, 28, 29, 30, 31}:
        if "down" in name:
            return "element_skill", -1
        if threshold >= 15:
            return "element_skill", 2
        if threshold >= 10:
            return "element_skill", 1
    if tree_id == 32:
        return ("element_all", 1 if threshold > 0 else -1)
    if tree_id == 70 and "critical eye" in name:
        return "affinity", {10: 10, 15: 20, 20: 30, -10: -5, -15: -10, -20: -15}.get(threshold, 0)
    if tree_id == 71 and "weakness exploit" in name:
        return "weakness_exploit", 1
    if tree_id == 74 and "elemental crit" in name:
        return "critical_element", 1
    if tree_id == 75 and "critical boost" in name:
        return "critical_boost", 1
    if tree_id in {48, 49, 50, 51}:
        return "shot_up", tree_id
    if tree_id == 67 and "load up" in name:
        return "load_up", 1
    if tree_id == 68 and "trueshot up" in name:
        return "trueshot_up", 1
    if tree_id == 94 and "challenger" in name:
        return "challenger", 1 if threshold == 10 else 2
    if tree_id == 95 and "peak performance" in name:
        return "peak_performance", 1
    if tree_id == 203 and "torso up" in name:
        return "torso_up", 1
    return None


def _derive_effects(active: list[dict[str, Any]], request: dict[str, Any],
                    hitzones: list[dict[str, Any]]) -> dict[str, Any]:
    raw_flat = float(request.get("manualRaw", 0) or 0)
    affinity = float(request.get("manualAffinity", 0) or 0)
    element_flat = float(request.get("manualElement", 0) or 0)
    manual_element_multiplier = request.get("manualElementMultiplier", 1)
    element_multiplier = float(1 if manual_element_multiplier is None else manual_element_multiplier)
    result = {
        "rawFlat": raw_flat,
        "affinity": affinity,
        "elementFlat": element_flat,
        "elementMultiplier": max(0.0, element_multiplier),
        "elementAll": 0,
        "elementSpecific": {},
        "weaknessExploit": False,
        "criticalElement": False,
        "criticalBoost": False,
        "shotUpTrees": set(),
        "loadUp": False,
        "trueShotUp": False,
        "challenger": 0,
        "peakPerformance": False,
        "torsoUp": False,
        "unmodeled": [],
        "activeNames": [skill["name"] for skill in active],
    }
    modeled_ids = {18, 27, 28, 29, 30, 31, 32, 48, 49, 50, 51, 60, 61, 67, 68, 70, 71, 74, 75, 94, 95, 203}
    for skill in active:
        effect = _find_effect(skill["nameEn"], skill["treeId"], skill["threshold"])
        if effect is None:
            if skill["treeId"] not in modeled_ids:
                result["unmodeled"].append(skill["name"])
            continue
        key, value = effect
        if key == "raw_flat":
            result["rawFlat"] += value
        elif key == "affinity":
            result["affinity"] += value
        elif key == "element_all":
            result["elementAll"] = value
        elif key == "element_skill":
            result["elementSpecific"][skill["treeId"]] = value
        elif key == "weakness_exploit":
            result["weaknessExploit"] = True
        elif key == "critical_element":
            result["criticalElement"] = True
        elif key == "critical_boost":
            result["criticalBoost"] = True
        elif key == "shot_up":
            result["shotUpTrees"].add(value)
        elif key == "load_up":
            result["loadUp"] = True
        elif key == "trueshot_up":
            result["trueShotUp"] = True
        elif key == "challenger":
            result["challenger"] = value
        elif key == "peak_performance":
            result["peakPerformance"] = True
        elif key == "torso_up":
            result["torsoUp"] = True

    if result["challenger"] and request.get("monsterEnraged"):
        if result["challenger"] == 1:
            result["rawFlat"] += 10
            result["affinity"] += 10
        else:
            result["rawFlat"] += 20
            result["affinity"] += 15
    if result["peakPerformance"] and request.get("fullHealth"):
        result["rawFlat"] += 20
    return result


def _build_state(request: dict[str, Any], catalogs: dict[str, Any]) -> dict[str, Any]:
    armor_by_id = {item["id_armadura"]: item for item in catalogs["armor"]}
    jewel_by_id = {item["id_joya"]: item for item in catalogs["jewels"]}
    bow_by_id = {item["id_nivel"]: item for item in catalogs["bows"]}
    selected_bow = bow_by_id.get(int(request.get("bowLevelId", 0) or 0))
    if selected_bow is None:
        raise ValueError("Selecciona un nivel de arco válido.")

    armor_ids = request.get("armorIds") or {}
    selected_armor: dict[str, dict[str, Any]] = {}
    armor_points: dict[int, int] = defaultdict(int)
    chest_points: dict[int, int] = defaultdict(int)
    defense = 0
    resist = {"Fuego": 0, "Agua": 0, "Trueno": 0, "Hielo": 0, "Dragón": 0}
    for part, raw_id in armor_ids.items():
        if not raw_id:
            continue
        item = armor_by_id.get(int(raw_id))
        if item is None:
            continue
        selected_armor[part] = item
        _add_points(armor_points, item["skills"])
        if part == "chest":
            _add_points(chest_points, item["skills"])
        defense += int(item["defensa_max"] or 0)
        for element, column in (("Fuego", "res_fuego"), ("Agua", "res_agua"),
                                ("Trueno", "res_rayo"), ("Hielo", "res_hielo"),
                                ("Dragón", "res_draco")):
            resist[element] += int(item[column] or 0)

    jewel_points: dict[int, int] = defaultdict(int)
    chest_jewel_points: dict[int, int] = defaultdict(int)
    equipment_slots = {"weapon": int(selected_bow["slots"] or 0)}
    for part, item in selected_armor.items():
        equipment_slots[part] = int(item["ranuras"] or 0)
    equipment_slots["charm"] = max(0, min(3, int(request.get("charmSlots", 0) or 0)))
    used_slots: dict[str, int] = defaultdict(int)
    placed_jewels = []
    for placement in request.get("jewels", []) or []:
        jewel = jewel_by_id.get(int(placement.get("jewelId", 0) or 0))
        equipment = str(placement.get("equipment", ""))
        if jewel is None or equipment not in equipment_slots:
            continue
        size = int(jewel["ranuras_requeridas"] or 0)
        if used_slots[equipment] + size > equipment_slots[equipment]:
            continue
        used_slots[equipment] += size
        placed_jewels.append({"id": jewel["id_joya"], "name": jewel["nombre_es"],
                              "equipment": equipment, "size": size})
        _add_points(jewel_points, jewel["skills"])
        if equipment == "chest":
            _add_points(chest_jewel_points, jewel["skills"])

    charm_points: dict[int, int] = defaultdict(int)
    for row in request.get("charmPoints", []) or []:
        try:
            tree_id, points = int(row.get("treeId", 0)), int(row.get("points", 0))
        except (TypeError, ValueError):
            continue
        if tree_id and points:
            charm_points[tree_id] += max(-20, min(20, points))

    points: dict[int, int] = defaultdict(int)
    for source in (armor_points, jewel_points, charm_points):
        for tree_id, total in source.items():
            points[tree_id] += total

    active = _activated_skills(dict(points), catalogs["activeSkills"])
    has_torso_up = any(skill["treeId"] == 203 and skill["threshold"] > 0 for skill in active)
    if has_torso_up:
        for source in (chest_points, chest_jewel_points):
            for tree_id, total in source.items():
                points[tree_id] += total
        active = _activated_skills(dict(points), catalogs["activeSkills"])

    effects = _derive_effects(active, request, [])
    return {
        "bow": selected_bow,
        "armor": selected_armor,
        "activeSkills": active,
        "skillPoints": dict(points),
        "effects": effects,
        "defense": defense,
        "resistances": resist,
        "slots": equipment_slots,
        "usedSlots": dict(used_slots),
        "jewels": placed_jewels,
        "maxNaturalCharge": int(selected_bow["num_cargas_naturales"] or 0),
    }


def _variant_weapon(bow: dict[str, Any], variant: str,
                    config: VariantConfig | dict[str, Any] | None = None) -> dict[str, Any]:
    resolved = _resolved_config(config, bow)
    cfg = _variant_config(resolved)
    result = dict(bow)
    result["raw"] = int(bow["raw"] or 0)
    result["elemento_valor"] = int(bow["elemento_valor"] or 0)
    result["rebalanceClass"] = "original"
    result["power_1"] = bool(bow["power_1"])
    result["power_2"] = bool(bow["power_2"])
    result["elemento_1"] = bool(bow["elemento_1"])
    result["elemento_2"] = bool(bow["elemento_2"])
    result["powerShotElementMultiplier"] = 1.0
    result["shotUpElementMultiplier"] = 1.0
    if variant == "original":
        return result

    third_type = bow.get("carga3_tipo")
    element = bow.get("elemento")
    if third_type in {"Rapid", "Spread", "Pierce"} and element in NORMAL_ELEMENTS:
        final_value = int(bow.get("elemento_valor_final") or 0)
        factor = 2.0 if final_value <= 20 else 1.75 if final_value <= 30 else 1.50 if final_value <= 40 else 1.30
        result["raw"] = max(0, _round_half_up(int(bow["raw"] or 0) * cfg.raw_factor)
                            + int(resolved.get("rawDelta", 0) or 0))
        result["elemento_valor"] = _round_half_up(
            int(bow["elemento_valor"] or 0) * max(0.0, factor + cfg.element_offset)
        ) + int(resolved.get("elementValueDelta", 0) or 0)
        result["elemento_valor"] = max(0, result["elemento_valor"])
        if "charge3Type" in resolved:
            result["carga3_tipo"] = resolved["charge3Type"]
        if "charge3Level" in resolved:
            result["carga3_nivel"] = max(1, min(5, int(resolved["charge3Level"])))
        result["rebalanceClass"] = "elemental"
        result["power_1"] = False
        result["power_2"] = False
        result["elemento_1"] = True
        result["elemento_2"] = True
        if resolved.get("elementCoatingEnabled") is False:
            result["elemento_1"] = False
            result["elemento_2"] = False
        result["powerShotElementMultiplier"] = cfg.power_shot_element
        result["shotUpElementMultiplier"] = cfg.shot_up_element
    elif third_type == "Heavy":
        result["rebalanceClass"] = "heavy"
        if element in NORMAL_ELEMENTS:
            result["elemento_valor"] = 3
        result["elemento_1"] = False
        result["elemento_2"] = False
    elif element in {"Ninguno", "None"}:
        result["rebalanceClass"] = "raw"
        result["elemento_valor"] = 0
        result["elemento_1"] = False
        result["elemento_2"] = False
    elif element in {"Explosión", "Explosion"}:
        result["rebalanceClass"] = "blast"
        result["elemento_1"] = False
        result["elemento_2"] = False
    return result


def _round_half_up(value: float) -> int:
    return math.floor(value + 0.5)


def _shot_record(bow: dict[str, Any], charge: int, variant: str,
                 config: VariantConfig | dict[str, Any] | None = None) -> dict[str, Any] | None:
    if charge < 1 or charge > 4:
        return None
    shot_type = bow.get(f"carga{charge}_tipo")
    shot_level = bow.get(f"carga{charge}_nivel")
    if not shot_type or not shot_level:
        return None
    resolved = _resolved_config(config, bow)
    cfg = _variant_config(resolved)
    if variant == "rebalance":
        delta = int((resolved.get("chargeLevelDeltas", {}) or {}).get(str(charge), 0) or 0)
        shot_level = int(shot_level) + delta
        if charge == 3 and resolved.get("charge3Level") is not None:
            shot_level = int(resolved["charge3Level"])
        shot_level = max(1, min(5, shot_level))
    if variant == "rebalance" and cfg.retype_c4 and charge == 4 and bow.get("carga3_tipo"):
        shot_type = bow["carga3_tipo"]
    mvs = SHOT_MVS.get(shot_type, {}).get(int(shot_level))
    if not mvs:
        return None
    return {"charge": charge, "shotType": shot_type, "shotLevel": int(shot_level), "mvs": mvs}


def _sequence(bow: dict[str, Any], charge: int, max_charge: int, combo: str,
              variant: str,
              config: VariantConfig | dict[str, Any] | None = None) -> list[dict[str, Any]]:
    first = _shot_record(bow, charge, variant, config)
    if first is None:
        raise ValueError(f"El arco no tiene definida la carga {charge}.")
    sequence = [{**first, "label": f"Disparo cargado · carga {charge}", "powerShot": False, "valorExtra": False}]
    if combo in {"power", "valor"}:
        next_charge = min(charge + 1, max_charge)
        follow = _shot_record(bow, next_charge, variant, config) or first
        sequence.append({**follow, "label": f"Power Shot · carga {follow['charge']}", "powerShot": True, "valorExtra": False})
    if combo == "valor":
        follow = sequence[-1]
        sequence.append({**follow, "label": f"Power Shot Valor · carga {follow['charge']}", "powerShot": True, "valorExtra": True})
    return sequence


def _coating_options(weapon: dict[str, Any], effects: dict[str, Any], variant: str) -> list[str]:
    options = ["none"]
    if weapon.get("power_1") or effects["loadUp"] and False:
        options.append("power1")
    if weapon.get("power_2"):
        options.append("power2")
    # Coating skills are distinct from Load Up.
    active_points = effects.get("skillPoints", {})
    if weapon.get("elemento_1"):
        options.append("element1")
    if weapon.get("elemento_2"):
        options.append("element2")
    return list(dict.fromkeys(options))


def _available_coatings(weapon: dict[str, Any], effects: dict[str, Any],
                        skill_points: dict[int, int], variant: str,
                        allow_element: bool = True) -> list[str]:
    options = ["none"]
    has_element = weapon.get("elemento") in NORMAL_ELEMENTS and weapon.get("elemento_valor", 0) > 0
    physical_family = variant == "rebalance" and weapon.get("rebalanceClass") in {"raw", "heavy"}
    elemental_family = variant == "rebalance" and weapon.get("rebalanceClass") == "elemental"

    # v0.3 makes the two coating families exclusive for normal-element bows.
    # In the original variant, retain whatever the source record or skill grants.
    allow_power = not elemental_family
    allow_element = allow_element and has_element and not physical_family and not (variant == "rebalance" and weapon.get("rebalanceClass") in {"raw", "heavy", "blast"})
    if allow_power and (weapon.get("power_1") or skill_points.get(60, 0) >= 10):
        options.append("power1")
    if allow_power and (weapon.get("power_2") or skill_points.get(60, 0) >= 15):
        options.append("power2")
    if allow_element and (weapon.get("elemento_1") or skill_points.get(61, 0) >= 10):
        options.append("element1")
    if allow_element and (weapon.get("elemento_2") or skill_points.get(61, 0) >= 15):
        options.append("element2")
    return list(dict.fromkeys(options))


def _resolve_coating(request_mode: str, options: list[str], weapon: dict[str, Any],
                     effects: dict[str, Any], points: dict[int, int], combo: str) -> str:
    if request_mode != "auto":
        return request_mode if request_mode in options else "none"
    candidates = [name for name in options if name != "none"]
    if not candidates:
        return "none"
    # The automatic choice maximizes this build's computed sequence at its hitzones;
    # the damage routine scores all available choices below.
    if weapon.get("rebalanceClass") == "elemental":
        preferred = ["element2", "element1", "power2", "power1"]
    else:
        preferred = ["power2", "power1", "element2", "element1"]
    return next((name for name in preferred if name in candidates), candidates[0])


def _select_zones(request: dict[str, Any], monster_id: int, state: str,
                  variant: str, attack_index: int, impact_count: int,
                  zone_by_id: dict[int, dict[str, Any]]) -> list[int]:
    plan = request.get("zoneOverrides") or {}
    key = f"{variant}:{attack_index}"
    ids = plan.get(key, []) or []
    fallback = int(request.get("defaultHitzoneId", 0) or 0)
    result = []
    for i in range(impact_count):
        candidate = ids[i] if i < len(ids) else fallback
        try:
            candidate = int(candidate)
        except (ValueError, TypeError):
            candidate = fallback
        zone = zone_by_id.get(candidate)
        if not zone or zone["id_monstruo"] != monster_id or zone["estado_tabla"] != state:
            candidate = fallback
        result.append(candidate)
    return result


def _has_shot_up(effects: dict[str, Any], shot_type: str) -> bool:
    tree_for_type = {"Rapid": 48, "Pierce": 49, "Spread": 50, "Heavy": 51}
    return tree_for_type.get(shot_type) in effects["shotUpTrees"]


def _element_from_skills(base: float, effects: dict[str, Any], element: str) -> float:
    if element not in NORMAL_ELEMENTS:
        return 0.0
    specific_level = int(effects["elementSpecific"].get(ELEMENT_TREE.get(element, -1), 0))
    specific_pct = {0: 0.0, 1: 0.05, 2: 0.10, -1: -0.10}.get(specific_level, 0.0)
    specific_flat = {0: 0, 1: 4, 2: 6, -1: 0}.get(specific_level, 0)
    global_pct = 0.10 if effects["elementAll"] > 0 else -0.10 if effects["elementAll"] < 0 else 0.0
    multiplier = max(0.0, min(1.20, 1 + global_pct + specific_pct))
    value = base * multiplier + specific_flat + effects["elementFlat"]
    return max(0.0, value * effects["elementMultiplier"])


def _calc_attack_hits(attack: dict[str, Any], weapon: dict[str, Any], effects: dict[str, Any],
                      hitzone_ids: list[int], zone_by_id: dict[int, dict[str, Any]],
                      request: dict[str, Any], coating: str, variant: str,
                      config: VariantConfig | dict[str, Any] | None = None) -> dict[str, Any]:
    hit_details = []
    raw_sum = element_sum = total_sum = 0.0
    crit_sum = affinity_sum = 0.0
    element = weapon.get("elemento")
    true_raw = max(0.0, float(weapon.get("raw", 0) or 0) / 1.2 + effects["rawFlat"])
    true_element = _element_from_skills(float(weapon.get("elemento_valor", 0) or 0), effects, element)
    quest_value = request.get("questMultiplier", 1.0)
    distance_value = request.get("distanceMultiplier", 1.5)
    quest = max(0.0, min(2.0, float(1.0 if quest_value is None else quest_value)))
    distance = max(0.0, min(2.0, float(1.5 if distance_value is None else distance_value)))
    coating_factor = COATING_MULTIPLIER.get(coating, 1.0)
    cfg = _variant_config(config, weapon)
    resolved = _resolved_config(config, weapon)
    if variant == "rebalance" and weapon.get("rebalanceClass") == "elemental":
        coating_factor = {
            "element1": cfg.element_coating1_multiplier,
            "element2": cfg.element_coating2_multiplier,
        }.get(coating, coating_factor)

    shot_mult = SHOT_UP_RAW[attack["shotType"]] if _has_shot_up(effects, attack["shotType"]) else 1.0
    if attack["powerShot"] and effects["trueShotUp"]:
        shot_mult *= 1.20
    if attack["valorExtra"]:
        shot_mult *= 1.30

    element_shot_up = weapon.get("shotUpElementMultiplier", 1.0) if (
        variant == "rebalance" and weapon.get("rebalanceClass") == "elemental"
        and _has_shot_up(effects, attack["shotType"])
    ) else 1.0
    element_power = weapon.get("powerShotElementMultiplier", 1.0) if attack["powerShot"] else 1.0

    raw_coating = coating_factor if coating.startswith("power") else 1.0
    element_coating = coating_factor if coating.startswith("element") else 1.0
    affinity_base = float(weapon.get("afinidad", 0) or 0)
    if request.get("frenzyActive") and weapon.get("afinidad_frenesi") is not None:
        affinity_base = float(weapon["afinidad_frenesi"])

    for impact, mv in enumerate(attack["mvs"]):
        zone_id = hitzone_ids[impact] if impact < len(hitzone_ids) else int(request.get("defaultHitzoneId", 0) or 0)
        zone = zone_by_id.get(zone_id)
        if not zone:
            continue
        hitzone_raw = float(zone["disparo"] or 0) / 100.0
        hitzone_element = float(zone.get(ELEMENT_COLUMN.get(element, ""), 0) or 0) / 100.0 if element in NORMAL_ELEMENTS else 0.0
        affinity = affinity_base + effects["affinity"]
        if effects["weaknessExploit"] and int(zone.get("wex_disparo", 0) or 0):
            affinity += 50
        affinity += float(request.get("manualAffinityPerHit", 0) or 0)
        affinity = max(-100.0, min(100.0, affinity))

        # MHXX's bow formula truncates the shot-power product before applying
        # critical distance. Hitzone and affinity are applied after that stage.
        raw_core = true_raw * CHARGE_RAW[attack["charge"]] * (float(mv) / 100.0)
        raw_core *= shot_mult * raw_coating
        raw_core = math.floor(max(0.0, raw_core) + 1e-9)
        raw_distance = math.floor(raw_core * distance + 1e-9)
        raw_base = raw_distance * hitzone_raw
        crit_factor = 1.40 if effects["criticalBoost"] else 1.25
        normal_raw = raw_base
        positive_crit_raw = raw_base * crit_factor
        negative_crit_raw = raw_base * 0.75
        if affinity >= 0:
            expected_raw = (affinity / 100 * positive_crit_raw) + ((1 - affinity / 100) * normal_raw)
            positive_crit_chance = affinity / 100
        else:
            expected_raw = ((-affinity) / 100 * negative_crit_raw) + ((1 + affinity / 100) * normal_raw)
            positive_crit_chance = 0.0

        # Element is calculated independently: charge/coating/specialist
        # modifiers are truncated before the elemental hitzone, and distance
        # and ordinary raw critical multipliers do not affect it.
        element_core = true_element * CHARGE_ELEMENT[attack["charge"]] * element_coating
        element_core *= element_shot_up * element_power
        element_core = math.floor(max(0.0, element_core) + 1e-9)
        normal_element = element_core * hitzone_element
        critical_element = normal_element * (1.35 if effects["criticalElement"] else 1.0)
        expected_element = positive_crit_chance * critical_element + (1 - positive_crit_chance) * normal_element

        # Per-hit HP damage combines physical and elemental damage before the
        # final mission multiplier. Expected damage averages the integer hit
        # outcomes, rather than flooring each component independently.
        if affinity >= 0:
            normal_hit = math.floor(math.floor(normal_raw + normal_element + 1e-9) * quest + 1e-9)
            critical_hit = math.floor(math.floor(positive_crit_raw + critical_element + 1e-9) * quest + 1e-9)
            hit_total = (1 - positive_crit_chance) * normal_hit + positive_crit_chance * critical_hit
        else:
            normal_hit = math.floor(math.floor(normal_raw + normal_element + 1e-9) * quest + 1e-9)
            negative_hit = math.floor(math.floor(negative_crit_raw + normal_element + 1e-9) * quest + 1e-9)
            negative_crit_chance = -affinity / 100
            hit_total = (1 - negative_crit_chance) * normal_hit + negative_crit_chance * negative_hit
        hit_details.append({
            "impact": impact + 1,
            "motionValue": mv,
            "hitzoneId": zone_id,
            "part": zone["nombre_parte_es"],
            "shotHitzone": int(zone["disparo"] or 0),
            "elementHitzone": int(zone.get(ELEMENT_COLUMN.get(element, ""), 0) or 0) if element in NORMAL_ELEMENTS else 0,
            "affinity": affinity,
            "rawNormal": round(normal_raw, 3),
            "rawCritical": round(positive_crit_raw, 3),
            "rawExpected": round(expected_raw, 3),
            "elementNormal": round(normal_element, 3),
            "elementCritical": round(critical_element, 3),
            "elementExpected": round(expected_element, 3),
            "totalExpected": round(hit_total, 3),
        })
        raw_sum += expected_raw
        element_sum += expected_element
        total_sum += hit_total
        affinity_sum += affinity
        crit_sum += positive_crit_chance

    return {
        "hits": hit_details,
        "mvs": list(attack["mvs"]),
        "raw": round(raw_sum, 3), "element": round(element_sum, 3),
        "total": round(total_sum, 3),
        "averageAffinity": round(affinity_sum / max(1, len(hit_details)), 2),
        "positiveCritChance": round(crit_sum / max(1, len(hit_details)), 3),
        "chargeRawMultiplier": CHARGE_RAW[attack["charge"]],
        "chargeElementMultiplier": CHARGE_ELEMENT[attack["charge"]],
        "shotType": attack["shotType"], "shotLevel": attack["shotLevel"],
        "charge": attack["charge"], "label": attack["label"],
        "powerShot": attack["powerShot"], "valorExtra": attack["valorExtra"],
    }


def _summarize_capacity(coating: str, variant: str,
                        config: VariantConfig | dict[str, Any] | None = None,
                        weapon: dict[str, Any] | None = None) -> int:
    if coating == "none":
        return 0
    if coating.startswith("element"):
        cfg = _variant_config(config, weapon)
        if variant == "rebalance" and weapon and weapon.get("rebalanceClass") == "elemental":
            return max(0, min(1000, cfg.element_coating_capacity))
        return 20
    return 50


def _calc_variant(request: dict[str, Any], state: dict[str, Any], catalogs: dict[str, Any],
                  zone_by_id: dict[int, dict[str, Any]], variant: str,
                  config: VariantConfig | dict[str, Any] | None = None) -> dict[str, Any]:
    base_bow = state["bow"]
    weapon = _variant_weapon(base_bow, variant, config)
    points = state["skillPoints"]
    effects = state["effects"]
    load_up = effects["loadUp"]
    max_charge = min(4, state["maxNaturalCharge"] + (1 if load_up else 0))
    charge = int(request.get("charge", 3) or 3)
    if charge < 1 or charge > max_charge:
        raise ValueError(f"La carga {charge} requiere Carga+; esta build llega hasta carga {max_charge}.")
    combo = request.get("combo", "power")
    sequence = _sequence(weapon, charge, max_charge, combo, variant, config)
    monster_id = int(request.get("monsterId", 0) or 0)
    state_code = str(request.get("state", "A"))
    all_zones = catalogs["hitzones"]
    variant_zones = [row for row in all_zones if row["id_monstruo"] == monster_id and row["estado_tabla"] == state_code]
    if not variant_zones:
        raise ValueError("No hay hitzones para ese monstruo y estado.")
    resolved_config = _resolved_config(config, weapon)
    if variant == "rebalance" and weapon.get("rebalanceClass") == "elemental" \
            and resolved_config.get("elementCoatingEnabled") is False:
        weapon["elemento_1"] = False
        weapon["elemento_2"] = False
    element_coatings_disabled = bool(
        variant == "rebalance" and weapon.get("rebalanceClass") == "elemental"
        and resolved_config.get("elementCoatingEnabled") is False)
    coating_options = _available_coatings(
        weapon, effects, points, variant, allow_element=not element_coatings_disabled)
    requested_coating = str(request.get("coating", "auto"))
    manual_coating_valid = requested_coating == "auto" or requested_coating in coating_options

    # Coating choice is optimized for the selected test length, including
    # magazine depletion, rather than only for one short combo.
    uses = max(1, min(1000, int(request.get("shotsPerTest", 60) or 60)))
    uncoated_sequence = []
    for i, attack in enumerate(sequence):
        ids = _select_zones(request, monster_id, state_code, variant, i, len(attack["mvs"]), zone_by_id)
        uncoated_sequence.append(_calc_attack_hits(attack, weapon, effects, ids, zone_by_id, request, "none", variant, config))
    candidates = coating_options if requested_coating == "auto" else [
        requested_coating if requested_coating in coating_options else "none"
    ]
    candidate_results = []
    for coating in candidates:
        attacks = []
        for i, attack in enumerate(sequence):
            ids = _select_zones(request, monster_id, state_code, variant, i, len(attack["mvs"]), zone_by_id)
            attacks.append(_calc_attack_hits(attack, weapon, effects, ids, zone_by_id, request, coating, variant, config))
        capacity = _summarize_capacity(coating, variant, config, weapon)
        test_total = sum(
            (attacks if coating != "none" and shot_index < capacity else uncoated_sequence)[shot_index % len(sequence)]["total"]
            for shot_index in range(uses)
        )
        combo_total = sum(row["total"] for row in attacks)
        candidate_results.append((test_total, combo_total, coating, attacks))
    best_test_damage, best_damage, chosen_coating, coated_attacks = max(
        candidate_results, key=lambda entry: (entry[0], entry[1], entry[2] != "none")
    )

    # Damage over a user-selected number of individual bow shots, consuming one
    # coating per shot and continuing uncoated after the magazine is depleted.
    capacity = _summarize_capacity(chosen_coating, variant, config, weapon)
    damage_over_test = 0.0
    raw_over_test = 0.0
    element_over_test = 0.0
    for shot_index in range(uses):
        seq_index = shot_index % len(sequence)
        use_coating = chosen_coating != "none" and shot_index < capacity
        attack_result = coated_attacks[seq_index] if use_coating else uncoated_sequence[seq_index]
        damage_over_test += attack_result["total"]
        raw_over_test += attack_result["raw"]
        element_over_test += attack_result["element"]

    coating_labels = {
        "none": "Sin recubrimiento", "power1": "Potencia 1", "power2": "Potencia 2",
        "element1": "Elemental 1", "element2": "Elemental 2",
    }
    all_attacks = []
    for index, attack in enumerate(coated_attacks):
        attack["uncoatedTotal"] = uncoated_sequence[index]["total"]
        attack["uncoatedRaw"] = uncoated_sequence[index]["raw"]
        attack["uncoatedElement"] = uncoated_sequence[index]["element"]
        attack["uncoatedHits"] = uncoated_sequence[index]["hits"]
        attack["profileKey"] = f"{variant}:{index}"
        all_attacks.append(attack)

    return {
        "variant": variant,
        "weapon": {
            "name": base_bow["nombre_es"], "familyName": base_bow["nombre_final_es"],
            "level": base_bow["nivel"], "raw": weapon["raw"],
            "element": weapon["elemento"], "elementValue": weapon["elemento_valor"],
            "affinity": base_bow["afinidad"], "defense": base_bow["defensa"],
            "slots": base_bow["slots"], "rebalanceClass": weapon["rebalanceClass"],
        },
        "maxCharge": max_charge,
        "coating": chosen_coating,
        "coatingLabel": coating_labels.get(chosen_coating, "Sin recubrimiento"),
        "coatingCapacity": capacity,
        "coatingAvailable": coating_options,
        "coatingValid": manual_coating_valid,
        "comboDamage": round(best_damage, 3),
        "comboRaw": round(sum(row["raw"] for row in coated_attacks), 3),
        "comboElement": round(sum(row["element"] for row in coated_attacks), 3),
        "shotsPerTest": uses,
        "testDamage": round(damage_over_test, 3),
        "testRaw": round(raw_over_test, 3),
        "testElement": round(element_over_test, 3),
        "attacks": all_attacks,
        "profiles": [{"key": row["profileKey"], "label": row["label"],
                      "impacts": [{"index": i + 1, "mv": mv}
                                  for i, mv in enumerate(row["mvs"])]} for row in all_attacks],
    }


def simulate(request: dict[str, Any], catalogs: dict[str, Any],
             variant_config: VariantConfig | dict[str, Any] | None = None) -> dict[str, Any]:
    state = _build_state(request, catalogs)
    monster_id = int(request.get("monsterId", 0) or 0)
    monster = next((m for m in catalogs["monsters"] if m["id_monstruo"] == monster_id), None)
    if monster is None:
        raise ValueError("Selecciona un monstruo grande con hitzones disponibles.")
    zone_by_id = {row["id_hitzona"]: row for row in catalogs["hitzones"]}
    original = _calc_variant(request, state, catalogs, zone_by_id, "original", variant_config)
    rebalance = _calc_variant(request, state, catalogs, zone_by_id, "rebalance", variant_config)
    delta = rebalance["comboDamage"] - original["comboDamage"]
    percent = (delta / original["comboDamage"] * 100) if original["comboDamage"] else 0.0
    test_delta = rebalance["testDamage"] - original["testDamage"]
    warnings = []
    if request.get("coating") != "auto" and (not original["coatingValid"] or not rebalance["coatingValid"]):
        warnings.append("El recubrimiento elegido no está disponible en una de las dos variantes; esa variante se calculó sin recubrimiento.")
    if state["bow"].get("elemento") in {"Explosión", "Explosion"}:
        warnings.append("Blast se muestra como estado acumulable, pero esta versión no calcula umbrales ni daño de detonación.")
    if state["effects"]["unmodeled"]:
        warnings.append("Hay habilidades activas fuera del modelo de daño: " + ", ".join(state["effects"]["unmodeled"]) + ". Puedes reflejar bonos no modelados en los campos manuales.")
    if state["effects"]["trueShotUp"]:
        warnings.append("TrueShot Up se aplicó solo al componente físico del Power Shot; no aumenta el daño elemental del arco.")
    if any(a["valorExtra"] for a in rebalance["attacks"]):
        warnings.append("El modificador Valor ×1,30 se aplicó solo al componente físico del Power Shot adicional. El bono elemental ×1,10 de v0.3 sigue siendo una propuesta del proyecto, no una mecánica original confirmada de Recomp.")

    tree_names = {tree["id_arbol"]: tree["nombre_es"] for tree in catalogs["trees"]}
    points_list = [{"treeId": tree_id, "name": tree_names.get(tree_id, str(tree_id)), "points": value}
                   for tree_id, value in sorted(state["skillPoints"].items(), key=lambda x: tree_names.get(x[0], "")) if value]
    return {
        "build": {
            "activeSkills": state["activeSkills"], "skillPoints": points_list,
            "defenseMax": state["defense"], "resistances": state["resistances"],
            "slots": state["slots"], "usedSlots": state["usedSlots"],
            "jewels": state["jewels"], "hasLoadUp": state["effects"]["loadUp"],
        },
        "monster": {"id": monster["id_monstruo"], "name": monster["nombre_es"],
                    "hpBase": monster["hp_base"], "state": request.get("state", "A")},
        "original": original,
        "rebalance": rebalance,
        "delta": {"combo": round(delta, 3), "percent": round(percent, 2),
                  "test": round(test_delta, 3), "testPercent": round(
                      test_delta / original["testDamage"] * 100 if original["testDamage"] else 0, 2)},
        "warnings": warnings,
        "model": {
            "questMultiplier": float(1.0 if request.get("questMultiplier") is None else request.get("questMultiplier", 1.0)),
            "distanceMultiplier": float(1.5 if request.get("distanceMultiplier") is None else request.get("distanceMultiplier", 1.5)),
            "shotsPerTest": int(request.get("shotsPerTest", 60) or 60),
            "formulaVersion": "MHGU bow · component model 0.2 (audit truncation order)",
        },
    }
