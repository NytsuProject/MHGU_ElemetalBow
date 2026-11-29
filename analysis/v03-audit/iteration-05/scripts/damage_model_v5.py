from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import math
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
V4_PATH = ROOT.parent / "iteration-04" / "scripts" / "damage_model_v4.py"
MODULE_NAME = "_damage_model_v4_base_for_i05"
_spec = importlib.util.spec_from_file_location(MODULE_NAME, V4_PATH)
if _spec is None or _spec.loader is None:
    raise ImportError(f"No se pudo cargar el modelo base: {V4_PATH}")
base = importlib.util.module_from_spec(_spec)
sys.modules[MODULE_NAME] = base
_spec.loader.exec_module(base)

VariantConfig = base.VariantConfig
V03_CONFIG = base.V03_CONFIG
SHOT_MVS = base.SHOT_MVS
CHARGE_RAW = base.CHARGE_RAW
CHARGE_ELEMENT = base.CHARGE_ELEMENT
NORMAL_ELEMENTS = base.NORMAL_ELEMENTS

_base_resolved_config = base._resolved_config
_base_variant_weapon = base._variant_weapon
_base_shot_record = base._shot_record
_base_calc_attack_hits = base._calc_attack_hits
_base_build_state = base._build_state

SCOPES = (
    "byFamily", "byStage", "byStageFamily", "byElement", "byProfile", "byBranch",
    "byUpgradeLevel", "byBranchUpgrade", "byWeaponId", "weaponOverrides",
)
RESERVED = set(SCOPES)
DELTA_FIELDS = {
    "rawFactorDelta": "rawFactor",
    "elementOffsetDelta": "elementOffset",
    "powerShotElementDelta": "powerShotElement",
    "shotUpElementDelta": "shotUpElement",
}


def _canonical_element(value: str | None) -> str | None:
    if value in {"Dragon", "Dragón"}:
        return "Dragon"
    return value


def _stage_key(weapon: dict[str, Any]) -> str | None:
    explicit = weapon.get("_i05_stage")
    if explicit:
        return str(explicit)
    return base._stage_key(weapon)


def _identity(weapon: dict[str, Any]) -> dict[str, Any]:
    existing = weapon.get("_i05_identity")
    if isinstance(existing, dict):
        return dict(existing)
    family = weapon.get("carga3_tipo")
    element = _canonical_element(weapon.get("elemento"))
    stage = _stage_key(weapon)
    return {
        "weaponLevelId": str(weapon.get("id_nivel", "")),
        "branchId": str(weapon.get("id_arma", "")),
        "upgradeLevel": str(weapon.get("nivel", "")),
        "family": family,
        "stage": stage,
        "stageFamily": f"{stage}/{family}" if stage and family else None,
        "element": element,
        "profile": f"{family}/{element}" if family and element in NORMAL_ELEMENTS else None,
    }


def _scope_values(config: dict[str, Any], scope: str, key: str | None) -> dict[str, Any]:
    if key is None:
        return {}
    values = config.get(scope, {}).get(key, {})
    if not values and scope in {"byElement", "byProfile"} and key and "/" not in key and key == "Dragon":
        values = config.get(scope, {}).get("Dragón", {})
    if not values and scope == "byProfile" and key and key.endswith("/Dragon"):
        values = config.get(scope, {}).get(key[:-6] + "Dragón", {})
    return dict(values) if isinstance(values, dict) else {}


def _merge(target: dict[str, Any], values: dict[str, Any]) -> None:
    for key, value in values.items():
        if isinstance(value, dict) and isinstance(target.get(key), dict):
            target[key].update(copy.deepcopy(value))
        else:
            target[key] = copy.deepcopy(value)


def _apply_layer(target: dict[str, Any], values: dict[str, Any]) -> None:
    for source, destination in DELTA_FIELDS.items():
        if source in values:
            target[destination] = float(target.get(destination, 0)) + float(values[source])
    for source in ("rawAdditiveDelta", "elementAdditiveDelta", "affinityDelta", "slotsDelta"):
        if source in values:
            target[source] = int(target.get(source, 0)) + int(values[source])
    remaining = {key: value for key, value in values.items()
                 if key not in DELTA_FIELDS and key not in {
                     "rawAdditiveDelta", "elementAdditiveDelta", "affinityDelta", "slotsDelta"
                 }}
    _merge(target, remaining)


def _resolved_config(config: VariantConfig | dict[str, Any] | None,
                     weapon: dict[str, Any] | None = None) -> dict[str, Any]:
    defaults = _base_resolved_config(None)
    defaults.update({
        "rawAdditive": 0, "elementFactorMultiplier": 1.0, "elementAdditive": 0,
        "affinityDelta": 0, "affinityOverride": None, "slotsDelta": 0,
        "slotsOverride": None, "chargeTypes": {}, "chargeLevels": {},
        "motionValuesByTypeLevel": {}, "motionValuesByCharge": {},
        "chargeRawMultipliers": {}, "chargeElementMultipliers": {},
        "powerShotRawMultiplier": 1.0, "allowRawReferenceChanges": False,
    })
    if isinstance(config, VariantConfig):
        values = {
            "rawFactor": config.raw_factor, "elementOffset": config.element_offset,
            "powerShotElement": config.power_shot_element,
            "shotUpElement": config.shot_up_element, "retypeC4": config.retype_c4,
            "elementCoatingCapacity": config.element_coating_capacity,
            "elementCoating1Multiplier": config.element_coating1_multiplier,
            "elementCoating2Multiplier": config.element_coating2_multiplier,
        }
        _merge(defaults, values)
        return defaults
    if not isinstance(config, dict):
        return defaults
    global_values = {key: value for key, value in config.items() if key not in RESERVED}
    _apply_layer(defaults, global_values)
    if not weapon:
        return defaults
    identity = _identity(weapon)
    layers = (
        ("byFamily", identity["family"]), ("byStage", identity["stage"]),
        ("byStageFamily", identity["stageFamily"]),
        ("byElement", identity["element"]), ("byProfile", identity["profile"]),
        ("byBranch", identity["branchId"]), ("byUpgradeLevel", identity["upgradeLevel"]),
        ("byBranchUpgrade", f"{identity['branchId']}:{identity['upgradeLevel']}"),
        ("byWeaponId", identity["weaponLevelId"]),
        ("weaponOverrides", identity["weaponLevelId"]),
    )
    for scope, key in layers:
        _apply_layer(defaults, _scope_values(config, scope, key))
    return defaults


def _variant_weapon(bow: dict[str, Any], variant: str,
                    config: VariantConfig | dict[str, Any] | None = None) -> dict[str, Any]:
    resolved = _resolved_config(config, bow)
    result = _base_variant_weapon(bow, variant, resolved)
    result["_i05_identity"] = _identity(bow)
    if variant == "original":
        return result
    if result.get("rebalanceClass") == "elemental":
        result["raw"] = max(0, int(result.get("raw", 0)) + int(resolved.get("rawAdditive", 0)))
        result["elemento_valor"] = max(0, base._round_half_up(
            float(result.get("elemento_valor", 0)) * float(resolved.get("elementFactorMultiplier", 1.0))
        ) + int(resolved.get("elementAdditive", 0)))
        affinity = resolved.get("affinityOverride")
        if affinity is None:
            affinity = int(bow.get("afinidad", 0) or 0) + int(resolved.get("affinityDelta", 0))
        result["afinidad"] = max(-100, min(100, int(affinity)))
        slots = resolved.get("slotsOverride")
        if slots is None:
            slots = int(bow.get("slots", 0) or 0) + int(resolved.get("slotsDelta", 0))
        result["slots"] = max(0, min(3, int(slots)))
        charge_types = resolved.get("chargeTypes", {})
        charge_levels = resolved.get("chargeLevels", {})
        for charge in range(1, 5):
            type_key = f"carga{charge}_tipo"
            level_key = f"carga{charge}_nivel"
            if str(charge) in charge_types:
                result[type_key] = str(charge_types[str(charge)])
            if str(charge) in charge_levels:
                result[level_key] = max(1, min(5, int(charge_levels[str(charge)])))
        if resolved.get("retypeC4") and result.get("carga3_tipo"):
            if "4" not in charge_types:
                result["carga4_tipo"] = result["carga3_tipo"]
        if resolved.get("elementCoatingEnabled") is False:
            result["elemento_1"] = False
            result["elemento_2"] = False
    elif result.get("rebalanceClass") == "raw" and resolved.get("allowRawReferenceChanges"):
        result["raw"] = max(0, base._round_half_up(
            int(bow.get("raw", 0)) * float(resolved.get("rawFactor", 1.0))
        ) + int(resolved.get("rawDelta", 0)) + int(resolved.get("rawAdditive", 0)))
        result["afinidad"] = max(-100, min(100, int(
            resolved.get("affinityOverride") if resolved.get("affinityOverride") is not None
            else int(bow.get("afinidad", 0) or 0) + int(resolved.get("affinityDelta", 0))
        )))
    return result


def _shot_record(bow: dict[str, Any], charge: int, variant: str,
                 config: VariantConfig | dict[str, Any] | None = None) -> dict[str, Any] | None:
    if variant == "original":
        return _base_shot_record(bow, charge, variant, config)
    weapon_class = bow.get("rebalanceClass")
    elemental = (weapon_class == "elemental" if weapon_class is not None else
                 bow.get("carga3_tipo") in {"Rapid", "Spread", "Pierce"}
                 and bow.get("elemento") in NORMAL_ELEMENTS)
    if not elemental:
        return _base_shot_record(bow, charge, variant, config)
    record = _base_shot_record(bow, charge, variant, config)
    if record is None:
        return None
    resolved = _resolved_config(config, bow)
    charge_types = resolved.get("chargeTypes", {})
    charge_levels = resolved.get("chargeLevels", {})
    if str(charge) in charge_types:
        record["shotType"] = str(charge_types[str(charge)])
    if str(charge) in charge_levels:
        record["shotLevel"] = max(1, min(5, int(charge_levels[str(charge)])))
    by_type = resolved.get("motionValuesByTypeLevel", {})
    by_charge = resolved.get("motionValuesByCharge", {})
    mvs = by_charge.get(str(charge), by_type.get(f"{record['shotType']}:{record['shotLevel']}"))
    if mvs is None:
        mvs = by_charge.get(f"{charge}:{record['shotType']}:{record['shotLevel']}")
    if mvs is not None:
        if not isinstance(mvs, list) or not mvs or any(float(value) <= 0 for value in mvs):
            raise ValueError("Los motion values deben ser una lista no vacía de valores positivos.")
        record["mvs"] = [float(value) for value in mvs]
    else:
        record["mvs"] = list(base.SHOT_MVS.get(record["shotType"], {}).get(record["shotLevel"], []))
        if not record["mvs"]:
            return None
    return record


def _calc_attack_hits(attack: dict[str, Any], weapon: dict[str, Any], effects: dict[str, Any],
                      hitzone_ids: list[int], zone_by_id: dict[int, int], request: dict[str, Any],
                      coating: str, variant: str,
                      config: VariantConfig | dict[str, Any] | None = None) -> dict[str, Any]:
    if variant != "rebalance":
        return _base_calc_attack_hits(attack, weapon, effects, hitzone_ids, zone_by_id,
                                      request, coating, variant, config)
    resolved = _resolved_config(config, weapon)
    charge_key = str(attack["charge"])
    raw_multiplier = float(resolved.get("chargeRawMultipliers", {}).get(charge_key, 1.0))
    element_multiplier = float(resolved.get("chargeElementMultipliers", {}).get(charge_key, 1.0))
    raw_protected = (weapon.get("rebalanceClass") == "raw"
                     and not resolved.get("allowRawReferenceChanges", False))
    if raw_protected:
        raw_multiplier = 1.0
    if attack.get("powerShot") and not raw_protected:
        raw_multiplier *= float(resolved.get("powerShotRawMultiplier", 1.0))
    adjusted = dict(weapon)
    adjusted["raw"] = float(weapon.get("raw", 0)) * raw_multiplier
    adjusted["elemento_valor"] = float(weapon.get("elemento_valor", 0)) * element_multiplier
    result = _base_calc_attack_hits(attack, adjusted, effects, hitzone_ids, zone_by_id,
                                    request, coating, variant, resolved)
    result["chargeRawMultiplier"] = float(base.CHARGE_RAW[attack["charge"]]) * raw_multiplier
    result["chargeElementMultiplier"] = float(base.CHARGE_ELEMENT[attack["charge"]]) * element_multiplier
    return result


def _build_state(request: dict[str, Any], catalogs: dict[str, Any]) -> dict[str, Any]:
    state = _base_build_state(request, catalogs)
    state["bow"] = dict(state["bow"])
    if request.get("stageOverride") is not None:
        state["bow"]["_i05_stage"] = str(request["stageOverride"])
    return state


def _config_hash(config: VariantConfig | dict[str, Any] | None) -> str:
    if isinstance(config, VariantConfig):
        payload = {"rawFactor": config.raw_factor, "elementOffset": config.element_offset,
                   "powerShotElement": config.power_shot_element,
                   "shotUpElement": config.shot_up_element, "retypeC4": config.retype_c4,
                   "elementCoatingCapacity": config.element_coating_capacity,
                   "elementCoating1Multiplier": config.element_coating1_multiplier,
                   "elementCoating2Multiplier": config.element_coating2_multiplier}
    else:
        payload = config or {}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def simulate(request: dict[str, Any], catalogs: dict[str, Any],
             variant_config: VariantConfig | dict[str, Any] | None = None) -> dict[str, Any]:
    result = base.simulate(request, catalogs, variant_config)
    state = _build_state(request, catalogs)
    identity = _identity(state["bow"])
    resolved = _resolved_config(variant_config, state["bow"])
    transformed = _variant_weapon(state["bow"], "rebalance", variant_config)
    result["rebalance"]["weapon"].update({
        "affinity": transformed.get("afinidad", state["bow"].get("afinidad", 0)),
        "slots": transformed.get("slots", state["bow"].get("slots", 0)),
    })
    result["model"].update({
        "formulaVersion": "MHGU bow · v5 scoped extension over audited v4 component model",
        "weaponLevelId": identity["weaponLevelId"], "branchId": identity["branchId"],
        "upgradeLevel": identity["upgradeLevel"], "stage": identity["stage"],
        "profile": identity["profile"], "configSha256": _config_hash(variant_config),
        "matchedScopes": [scope for scope, key in (
            ("byFamily", identity["family"]), ("byStage", identity["stage"]),
            ("byStageFamily", identity["stageFamily"]), ("byElement", identity["element"]),
            ("byProfile", identity["profile"]),
            ("byBranch", identity["branchId"]), ("byUpgradeLevel", identity["upgradeLevel"]),
            ("byBranchUpgrade", f"{identity['branchId']}:{identity['upgradeLevel']}"),
            ("byWeaponId", identity["weaponLevelId"]),
            ("weaponOverrides", identity["weaponLevelId"]),
        ) if isinstance(variant_config, dict) and _scope_values(variant_config, scope, key)],
        "effectiveRawFactor": resolved.get("rawFactor"),
        "effectiveElementOffset": resolved.get("elementOffset"),
    })
    return result


base._resolved_config = _resolved_config
base._variant_weapon = _variant_weapon
base._shot_record = _shot_record
base._calc_attack_hits = _calc_attack_hits
base._build_state = _build_state

load_catalogs = base.load_catalogs
_connect = base._connect
_rows = base._rows
