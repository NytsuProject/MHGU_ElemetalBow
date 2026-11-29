from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
import sqlite3
from typing import Any

import damage_model_v2 as dm


PARTS = [("Head", "helmet"), ("Body", "chest"), ("Arms", "arms"),
         ("Waist", "waist"), ("Legs", "legs")]
SHOT_SKILLS = {"Rapid": 48, "Spread": 50, "Pierce": 49, "Heavy": 51}
ELEMENT_SKILLS = {"Fuego": 27, "Agua": 28, "Trueno": 29, "Hielo": 30, "Dragon": 31}
ELEMENT_TREE = dict(ELEMENT_SKILLS)
MODELED_TREES = {18, 27, 28, 29, 30, 31, 32, 48, 49, 50, 51,
                 60, 61, 67, 68, 70, 71, 74, 75, 94, 95, 203}
SHOT_ROUTE = {
    "Rapid": ["cabeza", "cuello", "cabeza", "cuello", "cabeza"],
    "Spread": ["cabeza", "cuello", "cabeza", "cuello", "cabeza"],
    "Pierce": ["cabeza", "cuello", "cuerpo", "cola", "cuerpo"],
    "Heavy": ["cabeza"],
}

ELEMENTAL_PROFILES = [
    ("Rapid", "Fuego", 314, 65, 240), ("Rapid", "Agua", 307, 96, 644),
    ("Rapid", "Hielo", 239, 113, 877), ("Rapid", "Trueno", 49, 40, 12),
    ("Rapid", "Dragon", 674, 67, 266), ("Spread", "Fuego", 368, 65, 240),
    ("Spread", "Agua", 724, 96, 644), ("Spread", "Hielo", 696, 113, 877),
    ("Spread", "Trueno", 197, 40, 12), ("Spread", "Dragon", 665, 67, 266),
    ("Pierce", "Fuego", 578, 65, 240), ("Pierce", "Agua", 254, 96, 644),
    ("Pierce", "Hielo", 279, 113, 877), ("Pierce", "Trueno", 33, 40, 12),
    ("Pierce", "Dragon", 383, 67, 266),
]
RAW_PROFILES = [("Rapid", 705, 48), ("Spread", 691, 50),
                ("Pierce", 657, 49), ("Heavy", 108, 51)]

ARMOR_BEAM_WIDTH = 600
ARMOR_CANDIDATES = 8
ARMOR_PER_BUCKET = 2
JEWEL_BEAM_PER_COST = 32
PROFILE_CANDIDATES_PER_COST = 16


@dataclass(frozen=True)
class ArmorState:
    points: tuple[int, ...]
    slots: tuple[int, ...]
    defense: int
    armor_ids: tuple[int, ...]


@dataclass(frozen=True)
class JewelState:
    points: tuple[int, ...]
    used_by_equipment: tuple[int, ...]
    last_jewel_index: int
    placements: tuple[tuple[int, str], ...]


def connect_read_only(path: Path | str) -> sqlite3.Connection:
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(path)
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def make_target_specs(kind: str, shot: str, element: str | None,
                      active_rows: list[dict[str, Any]],
                      tree_rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    tree_by_id = {int(row["id_arbol"]): row for row in tree_rows}
    shot_id = SHOT_SKILLS[shot]
    requested = [
        ("shot", shot_id, 0),
        ("load_up", 67, 0),
        ("trueshot", 68, 0),
        ("weakness_exploit", 71, 0),
    ]
    if kind == "physical":
        requested.extend([
            ("core_offense", 18, 1),
            ("critical_damage", 75, 0),
            ("coating_access", 60, -1),
        ])
    else:
        if element not in ELEMENT_SKILLS:
            raise ValueError(f"Elemento sin objetivo validado en la tabla local: {element}")
        element_id = ELEMENT_SKILLS[element]
        requested.extend([
            ("core_offense", element_id, -1),
            ("critical_damage", 74, 0),
            ("coating_access", 61, -1),
        ])
    result = {}
    active_by_tree: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for row in active_rows:
        active_by_tree[int(row["id_arbol"])].append(row)
    for role, tree_id, desired_index in requested:
        positive_rows = sorted((row for row in active_by_tree.get(tree_id, [])
                                if int(row["puntos_requeridos"]) > 0),
                               key=lambda row: int(row["puntos_requeridos"]))
        negative_rows = sorted((row for row in active_by_tree.get(tree_id, [])
                                if int(row["puntos_requeridos"]) < 0),
                               key=lambda row: int(row["puntos_requeridos"]))
        if desired_index == -1:
            target_row = positive_rows[-1] if positive_rows else None
        else:
            target_row = positive_rows[desired_index] if desired_index < len(positive_rows) else None
        tree = tree_by_id.get(tree_id)
        result[role] = {
            "role": role,
            "treeId": tree_id,
            "targetPoints": int(target_row["puntos_requeridos"]) if target_row else 0,
            "targetSkillId": int(target_row["id_habilidad"]) if target_row else None,
            "targetSkillName": target_row["nombre_es"] if target_row else "Unavailable",
            "targetSkillNameEn": target_row["nombre_en"] if target_row else "Unavailable",
            "treeName": tree["nombre_es"] if tree else str(tree_id),
            "description": target_row["descripcion_es"] if target_row else "",
            "targetEffect": (_effect_record(dm._find_effect(target_row["nombre_en"], tree_id,
                                                              int(target_row["puntos_requeridos"]))
                                             ) if target_row else None),
            "positiveSkillTiers": [{"threshold": int(row["puntos_requeridos"]),
                                    "id": int(row["id_habilidad"]),
                                    "name": row["nombre_es"], "nameEn": row["nombre_en"]}
                                   for row in positive_rows],
            "negativeSkillTiers": [{"threshold": int(row["puntos_requeridos"]),
                                    "id": int(row["id_habilidad"]),
                                    "name": row["nombre_es"], "nameEn": row["nombre_en"]}
                                   for row in negative_rows],
        }
    return result


def _effect_record(effect: tuple[str, Any] | None) -> dict[str, Any] | None:
    return {"kind": effect[0], "value": effect[1]} if effect else None


def evaluate_targets(points: dict[int, int], targets: dict[str, dict[str, Any]],
                     active_rows: list[dict[str, Any]]) -> dict[str, Any]:
    details = {}
    for role, target in targets.items():
        tree_id = int(target["treeId"])
        actual_points = int(points.get(tree_id, 0))
        target_points = int(target["targetPoints"])
        actual_row = max((row for row in target["positiveSkillTiers"]
                          if actual_points >= row["threshold"]),
                         key=lambda row: row["threshold"], default=None)
        if actual_row is None:
            actual_row = min((row for row in target["negativeSkillTiers"]
                              if actual_points <= row["threshold"]),
                             key=lambda row: row["threshold"], default=None)
        actual_threshold = int(actual_row["threshold"]) if actual_row else None
        if not target.get("targetSkillId"):
            status = "unavailable"
        elif actual_threshold is None or actual_threshold <= 0:
            status = "inactive"
        elif actual_threshold < target_points:
            status = "lower_tier"
        else:
            status = "reached"
        reached = status == "reached"
        effect = None
        if actual_row:
            effect = _effect_record(dm._find_effect(actual_row["nameEn"], tree_id,
                                                     actual_threshold))
        details[role] = {
            "targetTreeId": tree_id,
            "targetPoints": target_points,
            "targetSkillName": target["targetSkillName"],
            "targetSkillNameEn": target["targetSkillNameEn"],
            "targetEffect": target["targetEffect"],
            "actualPoints": actual_points,
            "actualThreshold": actual_threshold,
            "actualSkillName": actual_row["name"] if actual_row else None,
            "actualSkillNameEn": actual_row["nameEn"] if actual_row else None,
            "actualEffect": effect,
            "targetReached": reached,
            "pointsMissing": max(0, target_points - actual_points),
            "status": status,
            "progress": round(min(max(actual_points, 0), target_points) / target_points, 6)
                        if target_points > 0 else 0.0,
        }
    fulfilled = sum(item["targetReached"] for item in details.values())
    coverage = sum(item["progress"] for item in details.values()) / max(1, len(details))
    missing = sum(item["pointsMissing"] for item in details.values())
    return {
        "fulfilled": fulfilled,
        "targetCount": len(details),
        "coverage": round(coverage, 6),
        "pointsMissing": missing,
        "targetSkillEvaluation": details,
        "targetSkillsActive": {
            str(item["targetTreeId"]): item["targetReached"] for item in details.values()
        },
        "capped_vec": [min(max(x["actualPoints"], 0), x["targetPoints"])
                       for x in details.values()],
        "tierSignature": tuple((item["actualThreshold"] or 0) for item in details.values()),
    }


def load_optimizer_data(weapon_db: Path | str, gear_db: Path | str) -> dict[str, Any]:
    catalogs = dm.load_catalogs(weapon_db, gear_db)
    conn = connect_read_only(gear_db)
    try:
        armor_recipes = {int(r["id_armadura"]): int(r["n"])
                         for r in conn.execute(
                             "select id_armadura,count(*) n from armadura_materiales group by id_armadura")}
        jewel_recipes = {int(r["id_joya"]): int(r["n"])
                         for r in conn.execute(
                             "select id_joya,count(*) n from joya_recetas group by id_joya")}
        armor_rows = {}
        for raw in conn.execute("""
            select * from armaduras_artillero
            where equipable_artillero=1 and rango='G' and genero='Ambos'
              and tipo_cazador in ('Artillero','Ambos','Espadachin_Cabeza_Universal')
              and es_evento=0 and es_arena=0 and exclusivo_mhxx_jp=0
        """):
            row = dict(raw)
            aid = int(row["id_armadura"])
            if armor_recipes.get(aid, 0) > 0:
                armor_rows[aid] = row
        armor_skills: dict[int, dict[int, int]] = defaultdict(dict)
        for raw in conn.execute("select id_armadura,id_arbol,puntos from armadura_puntos_habilidad"):
            aid, tree, points = map(int, raw)
            if aid in armor_rows:
                armor_skills[aid][tree] = points
        jewel_by_id = {int(row["id_joya"]): row for row in catalogs["jewels"]}
        jewel_skills: dict[int, dict[int, int]] = defaultdict(dict)
        for raw in conn.execute("select id_joya,id_arbol,puntos from joya_puntos_habilidad"):
            jid, tree, points = map(int, raw)
            jewel_skills[jid][tree] = points
        jewel_by_id = {jid: {**row, "skillsMap": jewel_skills.get(jid, {}),
                             "recipeRows": jewel_recipes.get(jid, 0)}
                       for jid, row in jewel_by_id.items()
                       if jewel_recipes.get(jid, 0) > 0}
        trees = {int(row["id_arbol"]): row for row in catalogs["trees"]}
        bows = {int(row["id_nivel"]): row for row in catalogs["bows"]}
        armor_by_part = {part: [] for part, _ in PARTS}
        for aid, row in armor_rows.items():
            part = row["parte_en"]
            if part in armor_by_part:
                armor_by_part[part].append(row)
        for values in armor_by_part.values():
            values.sort(key=lambda row: (row["nombre_en"], int(row["id_armadura"])))
        return {
            "catalogs": catalogs, "bows": bows, "trees": trees,
            "activeRows": catalogs["activeSkills"], "armorRows": armor_rows,
            "armorSkills": dict(armor_skills), "armorRecipes": armor_recipes,
            "armorByPart": armor_by_part, "jewelById": jewel_by_id,
            "jewelSkills": dict(jewel_skills), "jewelRecipes": jewel_recipes,
            "talismanTablePresent": False,
        }
    finally:
        conn.close()


def _points_map(points: tuple[int, ...], tracked: tuple[int, ...]) -> dict[int, int]:
    return dict(zip(tracked, points))


def _state_metrics(points: tuple[int, ...], targets: dict[str, dict[str, Any]],
                   active_rows: list[dict[str, Any]], tracked: tuple[int, ...]) -> dict[str, Any]:
    return evaluate_targets(_points_map(points, tracked), targets, active_rows)


def _armor_rank(state: ArmorState, targets: dict[str, dict[str, Any]],
                active_rows: list[dict[str, Any]], tracked: tuple[int, ...],
                weapon_slots: int,
                metrics_cache: dict[ArmorState, dict[str, Any]] | None = None) -> tuple[Any, ...]:
    metrics = (metrics_cache.get(state) if metrics_cache is not None else None)
    if metrics is None:
        metrics = _state_metrics(state.points, targets, active_rows, tracked)
        if metrics_cache is not None:
            metrics_cache[state] = metrics
    total_slots = weapon_slots + sum(state.slots)
    largest = max((weapon_slots, *state.slots), default=0)
    return (metrics["fulfilled"], metrics["coverage"], -metrics["pointsMissing"],
            total_slots, largest, state.defense)


def _tier_signature(state: ArmorState, targets: dict[str, dict[str, Any]],
                    active_rows: list[dict[str, Any]], tracked: tuple[int, ...],
                    metrics_cache: dict[ArmorState, dict[str, Any]] | None = None) -> tuple[int, ...]:
    metrics = metrics_cache.get(state) if metrics_cache is not None else None
    if metrics is None:
        metrics = _state_metrics(state.points, targets, active_rows, tracked)
        if metrics_cache is not None:
            metrics_cache[state] = metrics
    return metrics["tierSignature"]


def _trim_armor(states: list[ArmorState], limit: int,
                targets: dict[str, dict[str, Any]], active_rows: list[dict[str, Any]],
                tracked: tuple[int, ...], weapon_slots: int) -> list[ArmorState]:
    grouped: dict[tuple[Any, ...], dict[tuple[int, ...], list[ArmorState]]] = defaultdict(dict)
    metrics_cache: dict[ArmorState, dict[str, Any]] = {}
    for state in states:
        tier = _tier_signature(state, targets, active_rows, tracked, metrics_cache)
        group_key = (tier, weapon_slots + sum(state.slots))
        shape = state.slots
        group = grouped[group_key]
        entries = group.setdefault(shape, [])
        entries.append(state)
        entries.sort(key=lambda value: _armor_rank(value, targets, active_rows, tracked,
                                                  weapon_slots, metrics_cache), reverse=True)
        del entries[ARMOR_PER_BUCKET:]
    buckets = []
    for key, by_shape in grouped.items():
        bucket = [state for values in by_shape.values() for state in values]
        bucket.sort(key=lambda value: _armor_rank(value, targets, active_rows, tracked,
                                                  weapon_slots, metrics_cache), reverse=True)
        buckets.append((key, bucket))
    buckets.sort(key=lambda row: _armor_rank(row[1][0], targets, active_rows,
                                             tracked, weapon_slots, metrics_cache), reverse=True)
    kept = []
    depth = 0
    while len(kept) < limit:
        added = False
        for _, bucket in buckets:
            if depth < len(bucket):
                kept.append(bucket[depth])
                added = True
                if len(kept) == limit:
                    break
        if not added:
            break
        depth += 1
    return kept


def search_armor(targets: dict[str, dict[str, Any]], bow: dict[str, Any],
                 data: dict[str, Any], beam_width: int = ARMOR_BEAM_WIDTH,
                 candidate_limit: int = ARMOR_CANDIDATES) -> tuple[list[ArmorState], dict[str, Any]]:
    target_trees = {int(item["treeId"]) for item in targets.values()}
    tracked = tuple(sorted(target_trees | MODELED_TREES))
    index = {tree: i for i, tree in enumerate(tracked)}
    states = [ArmorState((0,) * len(tracked), (), 0, ())]
    stats = []
    for part, _ in PARTS:
        expanded = []
        for state in states:
            for item in data["armorByPart"][part]:
                aid = int(item["id_armadura"])
                points = list(state.points)
                for tree, value in data["armorSkills"].get(aid, {}).items():
                    if tree in index:
                        points[index[tree]] += int(value)
                expanded.append(ArmorState(
                    tuple(points), state.slots + (int(item["ranuras"] or 0),),
                    state.defense + int(item["defensa_max"] or 0),
                    state.armor_ids + (aid,),
                ))
        states = _trim_armor(expanded, beam_width, targets, data["activeRows"],
                             tracked, int(bow.get("slots") or 0))
        stats.append({"part": part, "candidateRows": len(data["armorByPart"][part]),
                      "statesExpanded": len(expanded), "frontierRetained": len(states)})
    states = _trim_armor(states, candidate_limit, targets, data["activeRows"],
                         tracked, int(bow.get("slots") or 0))
    return states, {"trackedTreeIds": list(tracked), "stageStats": stats,
                    "beamWidth": beam_width, "armorCandidateLimit": candidate_limit,
                    "optimalityProven": False,
                    "method": "tier-aware bounded beam with slot-shape and activation-tier diversity"}


def _target_tree_map(targets: dict[str, dict[str, Any]]) -> dict[int, int]:
    return {int(item["treeId"]): int(item["targetPoints"]) for item in targets.values()}


def _jewel_relevant(jewel: dict[str, Any], target_trees: set[int],
                    bonus_trees: set[int]) -> bool:
    skills = jewel["skillsMap"]
    return any(int(points) > 0 and tree in target_trees | bonus_trees
               for tree, points in skills.items())


def validate_slot_placements(capacities: dict[str, int], placements: list[dict[str, Any]],
                             jewel_sizes: dict[int, int]) -> dict[str, Any]:
    used = {name: 0 for name in capacities}
    errors = []
    for placement in placements:
        equipment = str(placement.get("equipment", ""))
        jewel_id = int(placement.get("jewelId", 0))
        size = int(jewel_sizes.get(jewel_id, 0))
        if equipment not in capacities:
            errors.append({"jewelId": jewel_id, "error": "unknown_equipment"})
            continue
        if size <= 0:
            errors.append({"jewelId": jewel_id, "error": "unknown_or_invalid_jewel_size"})
            continue
        if used[equipment] + size > int(capacities[equipment]):
            errors.append({"jewelId": jewel_id, "equipment": equipment,
                           "error": "equipment_slot_capacity_exceeded"})
            continue
        used[equipment] += size
    return {"legal": not errors, "errors": errors,
            "usedByEquipment": used, "usedSlots": sum(used.values())}


def _jewel_rank(state: JewelState, targets: dict[str, dict[str, Any]],
                active_rows: list[dict[str, Any]], tracked: tuple[int, ...],
                cost: int) -> tuple[Any, ...]:
    metrics = _state_metrics(state.points, targets, active_rows, tracked)
    bonus = sum(1 for tree in MODELED_TREES - {int(x["treeId"]) for x in targets.values()}
                if tree in tracked and state.points[tracked.index(tree)] > 0)
    return (metrics["fulfilled"], metrics["coverage"], -metrics["pointsMissing"],
            bonus, -cost, tuple(-x for x in state.used_by_equipment))


def _prune_jewel_cost(states: dict[tuple[Any, ...], JewelState], limit: int,
                      targets: dict[str, dict[str, Any]], active_rows: list[dict[str, Any]],
                      tracked: tuple[int, ...], cost: int) -> dict[tuple[Any, ...], JewelState]:
    ordered = sorted(states.values(),
                     key=lambda s: _jewel_rank(s, targets, active_rows, tracked, cost),
                     reverse=True)
    selected = []
    seen = set()
    # Keep one candidate for every distinct target-tier/slot-placement signature first.
    for state in ordered:
        metrics = _state_metrics(state.points, targets, active_rows, tracked)
        signature = (metrics["tierSignature"], state.used_by_equipment,
                     state.last_jewel_index)
        if signature in seen:
            continue
        selected.append(state)
        seen.add(signature)
        if len(selected) >= limit:
            break
    if len(selected) < limit:
        chosen = {id(s) for s in selected}
        selected.extend([s for s in ordered if id(s) not in chosen][:limit-len(selected)])
    return {(s.points, s.used_by_equipment): s for s in selected}


def search_jewels(armor: ArmorState, targets: dict[str, dict[str, Any]], bow: dict[str, Any],
                  data: dict[str, Any], tracked: tuple[int, ...],
                  beam_per_cost: int = JEWEL_BEAM_PER_COST) -> dict[int, list[JewelState]]:
    target_points = _target_tree_map(targets)
    target_trees = set(target_points)
    bonus_trees = MODELED_TREES - target_trees
    jewel_options = []
    for jid, jewel in data["jewelById"].items():
        size = int(jewel["ranuras_requeridas"] or 0)
        if size <= 0 or not _jewel_relevant(jewel, target_trees, bonus_trees):
            continue
        vec = tuple(int(jewel["skillsMap"].get(tree, 0)) for tree in tracked)
        jewel_options.append((int(jid), size, vec, jewel))
    jewel_options.sort(key=lambda row: row[0])
    equip_keys = ["weapon"] + [request_name for _, request_name in PARTS]
    capacities = (int(bow.get("slots") or 0),) + armor.slots
    max_cost = sum(capacities)
    initial = JewelState(armor.points, (0,) * len(capacities), 0, ())
    by_cost: list[dict[tuple[Any, ...], JewelState]] = [dict() for _ in range(max_cost + 1)]
    by_cost[0][(initial.points, initial.used_by_equipment)] = initial
    for cost in range(max_cost + 1):
        by_cost[cost] = _prune_jewel_cost(by_cost[cost], beam_per_cost, targets,
                                          data["activeRows"], tracked, cost)
        for state in list(by_cost[cost].values()):
            for jewel_index in range(state.last_jewel_index, len(jewel_options)):
                jid, size, vector, jewel = jewel_options[jewel_index]
                new_cost = cost + size
                if new_cost > max_cost:
                    continue
                current_map = _points_map(state.points, tracked)
                helps_target = any(vector[tracked.index(tree)] > 0
                                   and current_map.get(tree, 0) < target_points[tree]
                                   for tree in target_trees)
                helps_bonus = any(vector[tracked.index(tree)] > 0
                                  and current_map.get(tree, 0) < max(
                                      (int(row["puntos_requeridos"]) for row in data["activeRows"]
                                       if int(row["id_arbol"]) == tree and int(row["puntos_requeridos"]) > 0),
                                      default=0)
                                  for tree in bonus_trees if tree in tracked)
                if not helps_target and not helps_bonus:
                    continue
                for equip_index, equip_key in enumerate(equip_keys):
                    if capacities[equip_index] - state.used_by_equipment[equip_index] < size:
                        continue
                    used = list(state.used_by_equipment)
                    used[equip_index] += size
                    new_points = tuple(x + y for x, y in zip(state.points, vector))
                    child = JewelState(new_points, tuple(used), jewel_index,
                                       state.placements + ((jid, equip_key),))
                    bucket = by_cost[new_cost]
                    key = (child.points, child.used_by_equipment)
                    previous = bucket.get(key)
                    if previous is None or (child.last_jewel_index, child.placements) < (
                            previous.last_jewel_index, previous.placements):
                        bucket[key] = child
    return {cost: list(states.values()) for cost, states in enumerate(by_cost) if states}


def _candidate_rank(candidate: dict[str, Any]) -> tuple[Any, ...]:
    metrics = candidate["metrics"]
    effects = candidate["effects"]
    bonus = (float(effects.get("rawFlat", 0)) + float(effects.get("affinity", 0)) / 10
             + 5 * int(bool(effects.get("weaknessExploit")))
             + 3 * int(bool(effects.get("criticalBoost")))
             + 3 * int(bool(effects.get("criticalElement")))
             + 2 * int(bool(effects.get("trueShotUp")))
             + 2 * int(bool(effects.get("loadUp"))))
    return (metrics["fulfilled"], metrics["coverage"], -metrics["pointsMissing"],
            bonus, candidate["availableSlots"], candidate["defenseMax"])


def _materialize_candidate(profile: dict[str, Any], armor: ArmorState,
                           jewel_state: JewelState, cost: int, tracked: tuple[int, ...],
                           targets: dict[str, dict[str, Any]], data: dict[str, Any]) -> dict[str, Any]:
    bow = data["bows"][int(profile["bowId"])]
    armor_by_id = data["armorRows"]
    pieces = []
    armor_ids = {}
    slots_by_equipment = {"weapon": int(bow.get("slots") or 0)}
    for ((db_part, request_part), aid, slots) in zip(PARTS, armor.armor_ids, armor.slots):
        row = armor_by_id[aid]
        pieces.append({"slot": db_part, "id": aid, "nameEn": row["nombre_en"],
                       "nameEs": row["nombre_es"], "slots": int(row["ranuras"] or 0),
                       "slotFormat": row["ranuras_formato"],
                       "skills": data["armorSkills"].get(aid, {}),
                       "recipeRows": data["armorRecipes"].get(aid, 0),
                       "rank": row["rango"], "event": row["es_evento"],
                       "gender": row["genero"]})
        armor_ids[request_part] = aid
        slots_by_equipment[request_part] = int(slots)
    placements = []
    jewels = []
    for jid, equipment in jewel_state.placements:
        jewel = data["jewelById"][jid]
        placements.append({"jewelId": jid, "equipment": equipment})
        jewels.append({"id": jid, "nameEn": jewel["nombre_en"],
                       "nameEs": jewel["nombre_es"],
                       "size": int(jewel["ranuras_requeridas"] or 0),
                       "equipment": equipment, "skills": jewel["skillsMap"],
                       "recipeRows": jewel["recipeRows"]})
    request = {"bowLevelId": int(profile["bowId"]), "armorIds": armor_ids,
               "jewels": placements}
    placement_check = validate_slot_placements(
        slots_by_equipment, placements,
        {jid: int(jewel["ranuras_requeridas"] or 0)
         for jid, jewel in data["jewelById"].items()},
    )
    if not placement_check["legal"] or placement_check["usedSlots"] != cost:
        raise RuntimeError(f"Illegal jewelry placement generated: {placement_check}")
    state = dm._build_state(request, data["catalogs"])
    used_by = {key: int(value) for key, value in state["usedSlots"].items()}
    used_total = sum(used_by.values())
    if used_total != cost:
        raise RuntimeError(f"Slot counter mismatch: expected {cost}, model placed {used_total}")
    metrics = evaluate_targets(state["skillPoints"], targets, data["activeRows"])
    full_active = state["activeSkills"]
    effects = state["effects"]
    effect_summary = {"rawFlat": effects["rawFlat"], "affinity": effects["affinity"],
                      "elementAll": effects["elementAll"],
                      "elementSpecific": effects["elementSpecific"],
                      "weaknessExploit": effects["weaknessExploit"],
                      "criticalElement": effects["criticalElement"],
                      "criticalBoost": effects["criticalBoost"],
                      "shotUpTrees": sorted(effects["shotUpTrees"]),
                      "loadUp": effects["loadUp"], "trueShotUp": effects["trueShotUp"],
                      "unmodeled": effects["unmodeled"]}
    active_details = []
    for skill in full_active:
        effect = dm._find_effect(skill["nameEn"], int(skill["treeId"]), int(skill["threshold"]))
        active_details.append({"treeId": int(skill["treeId"]), "points": int(skill["points"]),
                               "threshold": int(skill["threshold"]), "name": skill["name"],
                               "nameEn": skill["nameEn"], "effect": _effect_record(effect)})
    available_total = sum(slots_by_equipment.values())
    return {
        "label": profile["label"], "kind": profile["kind"], "shotType": profile["shotType"],
        "element": profile.get("element"), "bowId": int(profile["bowId"]),
        "bow": {"nameEn": bow["nombre_en"], "nameEs": bow["nombre_es"],
                "raw": int(bow["raw"] or 0), "element": bow["elemento"],
                "elementValue": int(bow["elemento_valor"] or 0),
                "affinity": int(bow["afinidad"] or 0), "slots": int(bow["slots"] or 0),
                "charge3Type": bow.get("carga3_tipo"), "charge3Level": bow.get("carga3_nivel"),
                "charge4Type": bow.get("carga4_tipo"), "charge4Level": bow.get("carga4_nivel")},
        "pieces": pieces, "jewels": jewels, "jewelPlacements": placements,
        "talisman": None,
        "talismanNote": "Omitido; la base local no contiene tabla de talismanes.",
        "slotsByEquipment": slots_by_equipment, "usedByEquipment": used_by,
        "availableSlots": available_total, "usedSlots": used_total,
        "unusedSlots": available_total - used_total,
        "skillPoints": {str(k): int(v) for k, v in sorted(state["skillPoints"].items()) if v},
        "targets": targets, "targetSkillEvaluation": metrics["targetSkillEvaluation"],
        "targetSkillsActive": metrics["targetSkillsActive"],
        "fulfilled": metrics["fulfilled"], "coverage": metrics["coverage"],
        "pointsMissing": metrics["pointsMissing"], "capped_vec": metrics["capped_vec"],
        "metrics": {"fulfilled": metrics["fulfilled"], "coverage": metrics["coverage"],
                    "pointsMissing": metrics["pointsMissing"]},
        "activeSkills": active_details, "effects": effect_summary,
        "defenseMax": int(state["defense"]),
        "craftStatus": "five G-rank pieces and jewels with local recipe rows; no charm",
        "slotModelNote": "Jewel size is checked against the available equipment slot count and exact equipment placement.",
        "slotPlacementValidation": placement_check,
        "optimizerScore": {"fulfilled": metrics["fulfilled"], "coverage": metrics["coverage"],
                           "pointsMissing": metrics["pointsMissing"]},
    }


def _trim_profile_candidates(candidates: list[dict[str, Any]], limit: int) -> list[dict[str, Any]]:
    candidates.sort(key=_candidate_rank, reverse=True)
    selected, seen = [], set()
    for item in candidates:
        sig = (tuple((v["status"], v["actualThreshold"])
                     for v in item["targetSkillEvaluation"].values()),
               item["availableSlots"])
        if sig in seen:
            continue
        selected.append(item)
        seen.add(sig)
        if len(selected) >= limit:
            return selected
    return selected


def optimize_profile(profile: dict[str, Any], data: dict[str, Any],
                     beam_width: int = ARMOR_BEAM_WIDTH,
                     armor_limit: int = ARMOR_CANDIDATES,
                     jewel_beam: int = JEWEL_BEAM_PER_COST) -> dict[str, Any]:
    bow = data["bows"].get(int(profile["bowId"]))
    if bow is None:
        raise ValueError(f"Bow id is missing in the verified weapon database: {profile['bowId']}")
    targets = make_target_specs(profile["kind"], profile["shotType"],
                                profile.get("element"), data["activeRows"],
                                list(data["trees"].values()))
    armor_frontier, search_stats = search_armor(targets, bow, data, beam_width, armor_limit)
    target_trees = {int(x["treeId"]) for x in targets.values()}
    tracked = tuple(sorted(target_trees | MODELED_TREES))
    all_by_cost: dict[int, list[dict[str, Any]]] = defaultdict(list)
    jewel_search_stats = []
    for armor in armor_frontier:
        jewel_frontiers = search_jewels(armor, targets, bow, data, tracked, jewel_beam)
        jewel_search_stats.append({"armorIds": list(armor.armor_ids),
                                   "maxAvailableSlots": int(bow.get("slots") or 0)+sum(armor.slots),
                                   "costLevelsFound": len(jewel_frontiers),
                                   "candidateStatesByCost": {str(k): len(v) for k, v in jewel_frontiers.items()}})
        for cost, states in jewel_frontiers.items():
            for state in states:
                item = _materialize_candidate(profile, armor, state, cost, tracked, targets, data)
                all_by_cost[cost].append(item)
    candidates_by_cost = {}
    for cost, candidates in sorted(all_by_cost.items()):
        candidates_by_cost[str(cost)] = _trim_profile_candidates(
            candidates, PROFILE_CANDIDATES_PER_COST)
    all_candidates = [item for rows in candidates_by_cost.values() for item in rows]
    best = max(all_candidates, key=_candidate_rank) if all_candidates else None
    target_summary = list(targets.values())
    return {
        **profile,
        "targets": target_summary,
        "search": {**search_stats, "jewelBeamPerCost": jewel_beam,
                   "profileCandidateLimitPerUsedSlotCost": PROFILE_CANDIDATES_PER_COST,
                   "jewelSearchByArmor": jewel_search_stats,
                   "frontierCountsByUsedSlots": {key: len(value) for key, value in candidates_by_cost.items()},
                   "optimalityProven": False,
                   "searchConclusion": "bounded heuristic frontier; no global optimum claim"},
        "candidatesByUsedSlots": candidates_by_cost,
        "bestFoundLegalCandidate": best,
    }


def profile_definitions(data: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    for shot, element, bow_id, monster, zone in ELEMENTAL_PROFILES:
        bow = data["bows"].get(bow_id)
        if bow is None or bow.get("carga3_tipo") != shot:
            raise ValueError(f"Weapon {bow_id} does not match expected {shot}/{element} profile")
        out.append({"label": f"{shot}/{element}", "kind": "elemental", "shotType": shot,
                    "element": element, "bowId": bow_id, "monsterId": monster, "zoneId": zone})
    for shot, bow_id, zone in RAW_PROFILES:
        bow = data["bows"].get(bow_id)
        if bow is None or bow.get("carga3_tipo") != shot:
            raise ValueError(f"Weapon {bow_id} does not match expected Raw/{shot} profile")
        out.append({"label": f"Raw/{shot}", "kind": "physical", "shotType": shot,
                    "element": None, "bowId": bow_id, "monsterId": 128 if shot == "Heavy" else 0,
                    "zoneId": 1059 if shot == "Heavy" else zone})
    return out

