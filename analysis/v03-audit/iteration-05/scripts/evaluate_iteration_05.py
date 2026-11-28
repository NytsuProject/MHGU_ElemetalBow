from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import json
import shutil
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean, median
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parents[3]
AUDIT = PROJECT / "analysis" / "v03-audit"
sys.path.insert(0, str(ROOT / "scripts"))

import damage_model_v5 as dm
import calibrate_stage_family_i05 as cal

STAGE_DATA = cal.STAGE_DATA
PARAMETERS = ROOT / "PARAMETROS_ETAPA_FAMILIA.json"
SPLIT = ROOT / "results" / "SPLIT_I05.json"
CURVES = ROOT / "CURVAS_PROGRESION_ARCOS.csv"
MATRIX = ROOT / "MATRIZ_60_PERFILES.csv"
CALIBRATION_RESULTS = ROOT / "results" / "RESULTADOS_CALIBRACION_I05.csv"
FINAL_RESULTS = ROOT / "RESULTADOS_ITERACION_05.csv"
FINAL_SENSITIVITY = ROOT / "results" / "SENSIBILIDAD_I05.csv"
FINAL_UNAVAILABLE = ROOT / "results" / "SENSIBILIDAD_NO_DISPONIBLE_I05.csv"
FINAL_BRANCHES = ROOT / "results" / "ANALISIS_RAMAS_I05.csv"
FINAL_EXCEPTIONS = ROOT / "results" / "EXCEPCIONES_CANDIDATAS_I05.csv"
FINAL_SUMMARY = ROOT / "results" / "RESUMEN_EVALUACION_I05.json"
FINAL_BRANCH_DOC = ROOT / "ANALISIS_POR_RAMA.md"
FINAL_SENSITIVITY_DOC = ROOT / "ANALISIS_SENSIBILIDAD_V5.md"
FINAL_OUTPUTS = (
    FINAL_RESULTS, FINAL_SENSITIVITY, FINAL_UNAVAILABLE, FINAL_BRANCHES,
    FINAL_EXCEPTIONS, FINAL_SUMMARY, FINAL_BRANCH_DOC, FINAL_SENSITIVITY_DOC,
)
FAVORABLE_SCENARIOS = ("stage_fixed", "stage_route")
VARIANT_DESCRIPTIONS = {
    "rawFactor_minus_0.10": "Raw de la celda seleccionada menos 0,10",
    "rawFactor_plus_0.10": "Raw de la celda seleccionada más 0,10",
    "elementOffset_minus_0.10": "Offset elemental de la celda menos 0,10",
    "elementOffset_plus_0.10": "Offset elemental de la celda más 0,10",
    "powerShotElement_1.00": "Power Shot elemental sin bonus",
    "shotUpElement_1.00": "Shot Up elemental sin bonus",
    "C4_unretyped": "C4 conserva su tipo original; carga de prueba C3",
    "C3_level_plus_1": "Nivel de disparo C3 elemental más 1",
    "C3_level_minus_1": "Nivel de disparo C3 elemental menos 1",
    "motionValues_minus_10pct": "Motion values C3 elementales menos 10%",
    "motionValues_plus_10pct": "Motion values C3 elementales más 10%",
    "coatingCapacity_10": "Capacidad elemental modelada 10",
    "coatingCapacity_30": "Capacidad elemental modelada 30",
    "coatingStrength_1.00": "Multiplicadores de recubrimiento elemental 1,00",
    "noElementCoatings": "Sin recubrimientos elementales",
    "C1_direct": "Carga directa C1; objetivo fijo",
    "C2_direct": "Carga directa C2; objetivo fijo",
    "C4_direct": "Carga directa C4; objetivo fijo",
}
VARIANT_ORDER = tuple(VARIANT_DESCRIPTIONS)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def relative_path(path: Path) -> str:
    return path.resolve().relative_to(PROJECT.resolve()).as_posix()


def config_hash(config: dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(config, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def atomic_write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(path)


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"No hay filas para escribir en {path}")
    fields = list(dict.fromkeys(key for row in rows for key in row))
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def write_json(path: Path, document: dict[str, Any]) -> None:
    atomic_write_text(path, json.dumps(document, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def pct(a: float, b: float) -> float | None:
    return round((a / b - 1.0) * 100.0, 4) if b else None


def contribution(a: float, b: float, reference: float) -> float | None:
    return round((a - b) / reference * 100.0, 4) if reference else None


def fmt(value: Any, digits: int = 2) -> str:
    if value is None:
        return "—"
    if isinstance(value, bool):
        return "sí" if value else "no"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return f"{value:.{digits}f}"
    return str(value).replace("|", "\\|")


def verify_inputs(parameters: dict[str, Any]) -> dict[str, str]:
    expected = {
        cal.WEAPON_DB: "533fc6dc97007f9a66f8099108c9c23630fedd979269b46fe4f5ffdfa6afd868",
        cal.GEAR_DB: "522384fe5beeb3ee0142c3d691981373141935d9bf20a63a0122c2e7d6265dac",
        STAGE_DATA: "6774b23ff70b179e08cd35be61223004988f950d5d0abf5fd985b31b3a1fb756",
    }
    hashes = {}
    for path, expected_hash in expected.items():
        actual = sha256_file(path)
        if actual != expected_hash:
            raise RuntimeError(f"Hash no verificado para {relative_path(path)}: {actual}")
        hashes[relative_path(path)] = actual
    if sha256_file(SPLIT) != parameters["trainingProtocol"]["splitSha256"]:
        raise RuntimeError("El split no coincide con el predeclarado en los parámetros.")
    calibration_manifest = json.loads(
        (ROOT / "checkpoints" / "calibration_stage_family_v2" / "RUN_MANIFEST.json").read_text(encoding="utf-8")
    )
    expected_calibration_hash = calibration_manifest["outputHashes"][relative_path(CALIBRATION_RESULTS)]
    if sha256_file(CALIBRATION_RESULTS) != expected_calibration_hash:
        raise RuntimeError("Los resultados de calibración no coinciden con el manifiesto v2.")
    for path in (PARAMETERS, CURVES, MATRIX, CALIBRATION_RESULTS, SPLIT,
                 ROOT / "scripts" / "damage_model_v5.py",
                 ROOT / "scripts" / "calibrate_stage_family_i05.py", Path(__file__).resolve()):
        hashes[relative_path(path)] = sha256_file(path)
    return hashes


def cell_map(parameters: dict[str, Any]) -> dict[str, dict[str, Any]]:
    cells = {f"{cell['stage']}/{cell['family']}": cell for cell in parameters["cells"]}
    active = {key: cell for key, cell in cells.items() if cell["parameters"] is not None}
    if len(active) != 10:
        raise RuntimeError("Se esperaban 10 celdas etapa × familia con parámetros.")
    configured = parameters["modelConfig"]["byStageFamily"]
    if set(active) != set(configured):
        raise RuntimeError("Las celdas activas y modelConfig no coinciden.")
    for key, cell in active.items():
        if configured[key] != cell["parameters"]:
            raise RuntimeError(f"Parámetros inconsistentes para {key}.")
    return cells


def neutral_zone(pair: dict[str, Any], catalogs: dict[str, Any]) -> dict[str, Any] | None:
    column = cal.ELEMENT_COLUMN[pair["element"]]
    candidates = [
        zone for zone in catalogs["hitzones"]
        if int(zone["id_monstruo"]) == int(pair["monsterId"])
        and zone["estado_tabla"] == "A"
        and int(zone.get("nombre_resuelto", 1) or 0) == 1
        and not int(zone.get("es_slot_interno", 0) or 0)
        and int(zone.get("disparo", 0) or 0) >= 45
        and int(zone.get(column, 0) or 0) < 15
    ]
    if not candidates:
        return None
    return max(candidates, key=lambda zone: (
        int(zone.get("disparo", 0) or 0),
        -int(zone.get(column, 0) or 0),
        -int(zone["id_hitzona"]),
    ))


def max_charge(build: dict[str, Any], catalogs: dict[str, Any], monster_id: int, zone_id: int) -> int:
    state = dm._build_state(cal.base_request(build, monster_id, zone_id), catalogs)
    return min(4, int(state["maxNaturalCharge"]) + (1 if state["effects"]["loadUp"] else 0))


def simulate_build(build: dict[str, Any], pair: dict[str, Any], zone_id: int,
                   config: dict[str, Any], catalogs: dict[str, Any], distributed: bool,
                   coating: str, charge: int,
                   override_cache: dict[tuple[Any, ...], dict[str, list[int]]],
                   raw_cache: dict[tuple[Any, ...], dict[str, Any]]) -> dict[str, Any]:
    monster_id = int(pair["monsterId"])
    build_hash = config_hash(build)
    request = cal.base_request(build, monster_id, zone_id)
    request["coating"] = coating
    request["charge"] = charge
    if distributed:
        if charge != 3:
            raise ValueError("Las rutas I05 solo se evalúan con carga 3.")
        key = (build_hash, monster_id, zone_id, config_hash(config))
        if key not in override_cache:
            override_cache[key] = cal.zone_overrides(request, catalogs, config)
        request["zoneOverrides"] = override_cache[key]
    raw_key = (build_hash, monster_id, zone_id, distributed, coating, charge, config_hash(config))
    if raw_key not in raw_cache:
        raw_cache[raw_key] = dm.simulate(request, catalogs, config)["rebalance"]
    return raw_cache[raw_key]


def comparison_row(pair: dict[str, Any], curve: dict[str, str], scenario: str, package: str,
                   config: dict[str, Any], catalogs: dict[str, Any], split_document: dict[str, Any],
                   cells: dict[str, dict[str, Any]], coating: str, charge: int,
                   override_cache: dict[tuple[Any, ...], dict[str, list[int]]],
                   raw_cache: dict[tuple[Any, ...], dict[str, Any]],
                   sensitivity_variant: str = "reference") -> dict[str, Any] | None:
    distributed = scenario == "stage_route"
    if scenario == "neutral_fixed":
        zone = neutral_zone(pair, catalogs)
        if zone is None:
            return None
        zone_id = int(zone["id_hitzona"])
        part = str(zone["nombre_parte_es"])
    else:
        zone_id = int(pair["hitzoneId"])
        part = str(pair["part"])
    elemental = simulate_build(pair["elementalBuild"], pair, zone_id, config, catalogs,
                               distributed, coating, charge, override_cache, raw_cache)
    raw = simulate_build(pair["rawBuild"], pair, zone_id, config, catalogs,
                         distributed, coating, charge, override_cache, raw_cache)
    elemental_route = cal.route_summary(elemental) if distributed else None
    raw_route = cal.route_summary(raw) if distributed else None
    if distributed:
        element_hz = elemental_route["weightedElementHitzone"]
        shot_hz = elemental_route["weightedShotHitzone"]
        band = (cal.weakness_band(element_hz) if elemental_route["favorableImpactShare"] >= 0.5
                and shot_hz >= 45 else "ruta_no_favorable")
    else:
        zone_record = next(row for row in catalogs["hitzones"] if int(row["id_hitzona"]) == zone_id)
        element_hz = int(zone_record.get(cal.ELEMENT_COLUMN[pair["element"]], 0) or 0)
        shot_hz = int(zone_record.get("disparo", 0) or 0)
        band = (cal.weakness_band(element_hz) if element_hz >= 15 and shot_hz >= 45
                else "neutral_resistente")
        elemental_route = {
            "weightedElementHitzone": None, "weightedShotHitzone": None,
            "favorableImpactShare": None,
            "hitDistribution": [{"hitzoneId": zone_id, "part": part,
                                 "elementHitzone": element_hz, "shotHitzone": shot_hz,
                                 "impacts": None, "motionValueWeight": None}],
        }
    elemental_total = float(elemental["testDamage"])
    raw_total = float(raw["testDamage"])
    value = pct(elemental_total, raw_total)
    target_low, target_high = cal.TARGET_BANDS.get(band, (None, None))
    request = cal.base_request(pair["elementalBuild"], int(pair["monsterId"]), zone_id)
    resolved = dm._resolved_config(config, dm._build_state(request, catalogs)["bow"])
    cell = cells[f"{pair['stage']}/{pair['shotType']}"]
    return {
        "package": package, "scenario": scenario, "sensitivityVariant": sensitivity_variant,
        "split": cal.split_for_monster(int(pair["monsterId"]), split_document),
        "stage": pair["stage"], "stageFamily": f"{pair['stage']}/{pair['shotType']}",
        "profile": pair["profile"], "family": pair["shotType"], "element": pair["element"],
        "branchId": curve["branchId"], "upgradeLevel": curve["upgradeLevel"],
        "rarity": curve["rarity"], "cellStatus": cell["status"],
        "atSearchBoundary": cell.get("atSearchBoundary"),
        "elementalWeaponLevelId": int(pair["elementalWeaponId"]),
        "rawWeaponLevelId": int(pair["rawWeaponId"]),
        "elementalWeaponNameEs": pair["elementalWeapon"]["nameEs"],
        "rawWeaponNameEs": pair["rawWeapon"]["nameEs"],
        "monsterId": int(pair["monsterId"]), "monster": pair["monster"],
        "hitzoneId": zone_id, "part": part,
        "elementHitzoneWeighted": element_hz, "shotHitzoneWeighted": shot_hz,
        "rawElementHitzoneWeighted": raw_route["weightedElementHitzone"] if raw_route else None,
        "rawShotHitzoneWeighted": raw_route["weightedShotHitzone"] if raw_route else None,
        "favorableImpactShare": elemental_route["favorableImpactShare"],
        "rawFavorableImpactShare": raw_route["favorableImpactShare"] if raw_route else None,
        "weaknessBand": band, "targetLow": target_low, "targetHigh": target_high,
        "withinTargetBand": (target_low <= value <= target_high) if value is not None and target_low is not None else None,
        "elementalPhysical60": elemental["testRaw"], "elementalDamage60": elemental["testElement"],
        "elementalTotal60": elemental_total, "elementalCoating": elemental["coating"],
        "elementalCoatingCapacity": elemental["coatingCapacity"],
        "elementalCoatingActiveReleases": min(int(elemental["shotsPerTest"]), int(elemental["coatingCapacity"])),
        "rawPhysical60": raw["testRaw"], "rawElementDamage60": raw["testElement"],
        "rawTotal60": raw_total, "rawCoating": raw["coating"], "rawCoatingCapacity": raw["coatingCapacity"],
        "rawCoatingActiveReleases": min(int(raw["shotsPerTest"]), int(raw["coatingCapacity"])),
        "elementVsRawPct": value, "elementWins": elemental_total > raw_total,
        "physicalContributionPP": contribution(float(elemental["testRaw"]), float(raw["testRaw"]), raw_total),
        "elementContributionPP": contribution(float(elemental["testElement"]), float(raw["testElement"]), raw_total),
        "elementalElementSharePct": round(float(elemental["testElement"]) / elemental_total * 100.0, 4)
        if elemental_total else None,
        "equivalenceStatus": "not_equivalent", "equivalentRoleCount": int(pair["equivalentRoleCount"]),
        "roleCount": 7, "sameJewelSlotsSpent": pair["sharedJewelSlotSpend"],
        "charge": charge, "coating": coating, "shotsPerTest": int(elemental["shotsPerTest"]),
        "effectiveRawFactor": resolved.get("rawFactor"), "effectiveElementOffset": resolved.get("elementOffset"),
        "configSha256": config_hash(config),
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
    }


def summary(rows: list[dict[str, Any]], favorable_only: bool = True) -> dict[str, Any]:
    usable = [row for row in rows if row["elementVsRawPct"] is not None
              and (not favorable_only or row["weaknessBand"] in cal.TARGET_BANDS)]
    values = [float(row["elementVsRawPct"]) for row in usable]
    by_band: dict[str, list[float]] = defaultdict(list)
    for row, value in zip(usable, values):
        by_band[row["weaknessBand"]].append(value)
    band_metrics = {}
    medians_in_range: bool | None = bool(values) if favorable_only else None
    for band, group in sorted(by_band.items()):
        band_median = median(group)
        target = cal.TARGET_BANDS.get(band)
        in_range = None
        if target is not None:
            low, high = target
            in_range = low <= band_median <= high
            if medians_in_range is not None:
                medians_in_range = medians_in_range and in_range
        band_metrics[band] = {
            "n": len(group), "medianPct": round(band_median, 4),
            "meanPct": round(mean(group), 4), "minimumPct": round(min(group), 4),
            "maximumPct": round(max(group), 4),
            "targetLow": target[0] if target else None, "targetHigh": target[1] if target else None,
            "medianInRange": in_range,
        }
    p10 = cal.percentile(values, 0.10) if values else None
    losses = sum(value <= 0 for value in values)
    target_rows = [row for row in usable if row["weaknessBand"] in cal.TARGET_BANDS]
    return {
        "totalRows": len(rows), "favorableRows": len(target_rows),
        "excludedRows": len(rows) - len(target_rows), "wins": sum(value > 0 for value in values),
        "losses": losses, "meanPct": round(mean(values), 4) if values else None,
        "medianPct": round(median(values), 4) if values else None,
        "p10Pct": round(p10, 4) if p10 is not None else None,
        "minimumPct": round(min(values), 4) if values else None,
        "maximumPct": round(max(values), 4) if values else None,
        "underTargetRows": sum(
            float(row["elementVsRawPct"]) < cal.TARGET_BANDS[row["weaknessBand"]][0]
            for row in target_rows),
        "overTargetRows": sum(
            float(row["elementVsRawPct"]) > cal.TARGET_BANDS[row["weaknessBand"]][1]
            for row in target_rows),
        "band": band_metrics, "bandMediansInRange": medians_in_range,
        "p10Nonnegative": p10 is not None and p10 >= 0,
        "meetsCoreCriteria": (bool(values) and losses == 0 and p10 >= 0 and medians_in_range)
        if favorable_only else None,
    }


def grouped_summary(rows: list[dict[str, Any]], dimensions: tuple[str, ...],
                    favorable_only: bool = True) -> list[dict[str, Any]]:
    groups: dict[tuple[Any, ...], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[tuple(row.get(dimension) for dimension in dimensions)].append(row)
    result = []
    for key, group in sorted(groups.items(), key=lambda item: tuple(str(value) for value in item[0])):
        record = dict(zip(dimensions, key))
        record.update(summary(group, favorable_only))
        result.append(record)
    return result


def ensure_unique(rows: list[dict[str, Any]]) -> None:
    fields = ("package", "scenario", "sensitivityVariant", "stage", "profile",
              "monsterId", "hitzoneId", "charge", "coating")
    seen = {}
    for index, row in enumerate(rows):
        identity = tuple(row.get(field) for field in fields)
        if identity in seen:
            raise ValueError(f"Fila duplicada {seen[identity]}/{index}: {identity}")
        seen[identity] = index


def branch_analysis(pairs: list[dict[str, Any]], curves: list[dict[str, str]],
                    main_rows: list[dict[str, Any]], cells: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    curve_by_id = {row["weaponLevelId"]: row for row in curves}
    branches: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in curves:
        branches[row["branchId"]].append(row)
    result = []
    for pair in pairs:
        curve = curve_by_id[str(pair["elementalWeaponId"])]
        levels = sorted(branches[curve["branchId"]], key=lambda row: int(row["upgradeLevel"]))
        first, final = levels[0], levels[-1]
        pair_rows = [row for row in main_rows if row["package"] == "I05_selected"
                     and row["stage"] == pair["stage"] and row["profile"] == pair["profile"]
                     and int(row["monsterId"]) == int(pair["monsterId"])]
        favorable = [row for row in pair_rows if row["weaknessBand"] in cal.TARGET_BANDS]
        fixed = next((row for row in pair_rows if row["scenario"] == "stage_fixed"), None)
        route = next((row for row in pair_rows if row["scenario"] == "stage_route"), None)
        neutral = next((row for row in pair_rows if row["scenario"] == "neutral_fixed"), None)
        losses = sum(not row["elementWins"] for row in favorable)
        outside = [row for row in favorable if not row["withinTargetBand"]]
        if not favorable:
            status = "sin_fila_favorable"
        elif losses:
            status = "pierde_en_al_menos_un_escenario"
        elif outside:
            status = "gana_pero_fuera_de_banda"
        else:
            status = "gana_dentro_de_banda"
        excess = any(row["weaknessBand"] in cal.TARGET_BANDS
                     and row["elementVsRawPct"] > row["targetHigh"] for row in pair_rows)
        deficit = any(row["weaknessBand"] in cal.TARGET_BANDS
                      and row["elementVsRawPct"] < row["targetLow"] for row in pair_rows)
        if excess and deficit:
            direction = "exceso_y_deficit_entre_escenarios_investigar_rama"
        elif excess:
            direction = "investigar_reduccion_elemental_o_recubrimientos_por_rama"
        elif deficit or losses:
            direction = "investigar_raw_y_elemento_especificos_por_rama"
        else:
            direction = "sin_ajuste_individual_justificado"
        metrics = summary(favorable)
        cell = cells[f"{pair['stage']}/{pair['shotType']}"]
        result.append({
            "stage": pair["stage"], "profile": pair["profile"], "family": pair["shotType"],
            "element": pair["element"], "branchId": curve["branchId"],
            "weaponLevelId": curve["weaponLevelId"], "upgradeLevel": curve["upgradeLevel"],
            "weaponNameEs": curve["weaponNameEs"], "weaponNameEn": curve["weaponNameEn"],
            "branchFinalNameEn": final["branchFinalNameEn"], "branchLevelCount": len(levels),
            "rarity": curve["rarity"], "rawCurve": f"{first['raw']}->{final['raw']}",
            "rawDeltaCurve": int(final["raw"]) - int(first["raw"]),
            "elementCurve": f"{first['elementValue']}->{final['elementValue']}",
            "elementDeltaCurve": int(final["elementValue"]) - int(first["elementValue"]),
            "affinity": curve["affinity"], "familyOriginalC3": curve["familyOriginalC3"],
            "cellStatus": cell["status"], "selectedRawFactor": cell["parameters"]["rawFactor"],
            "selectedElementOffset": cell["parameters"]["elementOffset"],
            "monsterId": pair["monsterId"], "monster": pair["monster"],
            "fixedPct": fixed["elementVsRawPct"] if fixed else None,
            "routePct": route["elementVsRawPct"] if route else None,
            "fixedBand": fixed["weaknessBand"] if fixed else None,
            "routeBand": route["weaknessBand"] if route else None,
            "neutralPct": neutral["elementVsRawPct"] if neutral else None,
            "favorableRows": metrics["favorableRows"], "wins": metrics["wins"], "losses": losses,
            "meanFavorablePct": metrics["meanPct"], "minimumFavorablePct": metrics["minimumPct"],
            "maximumFavorablePct": metrics["maximumPct"],
            "physicalContributionPP": round(mean(float(row["physicalContributionPP"]) for row in favorable), 4)
            if favorable else None,
            "elementContributionPP": round(mean(float(row["elementContributionPP"]) for row in favorable), 4)
            if favorable else None,
            "physicalDeficit": bool(favorable) and mean(float(row["physicalContributionPP"]) for row in favorable) < 0,
            "elementalExcess": excess, "outsideBandRows": len(outside),
            "branchStatus": status, "exceptionCandidate": status != "gana_dentro_de_banda",
            "directionalNeed": direction, "equivalentRoleCount": pair["equivalentRoleCount"],
            "evidenceStatus": "single_saved_pair_not_equivalent",
            "approvalStatus": "no_weapon_override_approved",
        })
    return result


def sensitivity_specs(pair: dict[str, Any], selected: dict[str, Any], catalogs: dict[str, Any]
                      ) -> tuple[list[tuple[str, dict[str, Any], int, tuple[str, ...]]], list[dict[str, Any]]]:
    key = f"{pair['stage']}/{pair['shotType']}"
    specs: list[tuple[str, dict[str, Any], int, tuple[str, ...]]] = []
    unavailable: list[dict[str, Any]] = []

    def add(name: str, config: dict[str, Any], charge: int = 3,
            scenarios: tuple[str, ...] = FAVORABLE_SCENARIOS) -> None:
        specs.append((name, config, charge, scenarios))

    for delta, name in ((-0.10, "rawFactor_minus_0.10"), (0.10, "rawFactor_plus_0.10")):
        config = copy.deepcopy(selected)
        config["byStageFamily"][key]["rawFactor"] += delta
        add(name, config)
    for delta, name in ((-0.10, "elementOffset_minus_0.10"), (0.10, "elementOffset_plus_0.10")):
        config = copy.deepcopy(selected)
        config["byStageFamily"][key]["elementOffset"] += delta
        add(name, config)
    for name, field in (("powerShotElement_1.00", "powerShotElement"),
                        ("shotUpElement_1.00", "shotUpElement")):
        config = copy.deepcopy(selected)
        config[field] = 1.0
        add(name, config)
    config = copy.deepcopy(selected)
    config["retypeC4"] = False
    add("C4_unretyped", config)

    request = cal.base_request(pair["elementalBuild"], int(pair["monsterId"]), int(pair["hitzoneId"]))
    state = dm._build_state(request, catalogs)
    transformed = dm._variant_weapon(state["bow"], "rebalance", selected)
    third = dm._shot_record(transformed, 3, "rebalance", selected)
    if third is None:
        raise RuntimeError(f"Sin registro C3 para {pair['stage']}/{pair['profile']}")
    for delta, name in ((1, "C3_level_plus_1"), (-1, "C3_level_minus_1")):
        level = int(third["shotLevel"]) + delta
        if not 1 <= level <= 5:
            unavailable.append({"stage": pair["stage"], "profile": pair["profile"],
                                "sensitivityVariant": name, "reason": "shot_level_outside_1_to_5"})
            continue
        config = copy.deepcopy(selected)
        config["chargeLevels"] = {"3": level}
        add(name, config)
    for scale, name in ((0.90, "motionValues_minus_10pct"), (1.10, "motionValues_plus_10pct")):
        config = copy.deepcopy(selected)
        config["motionValuesByCharge"] = {"3": [float(value) * scale for value in third["mvs"]]}
        add(name, config)
    for capacity in (10, 30):
        config = copy.deepcopy(selected)
        config["elementCoatingCapacity"] = capacity
        add(f"coatingCapacity_{capacity}", config)
    config = copy.deepcopy(selected)
    config["elementCoating1Multiplier"] = 1.0
    config["elementCoating2Multiplier"] = 1.0
    add("coatingStrength_1.00", config)
    config = copy.deepcopy(selected)
    config["elementCoatingEnabled"] = False
    add("noElementCoatings", config)

    elemental_max = max_charge(pair["elementalBuild"], catalogs, int(pair["monsterId"]), int(pair["hitzoneId"]))
    raw_max = max_charge(pair["rawBuild"], catalogs, int(pair["monsterId"]), int(pair["hitzoneId"]))
    for charge in (1, 2, 4):
        name = f"C{charge}_direct"
        if charge > min(elemental_max, raw_max):
            unavailable.append({"stage": pair["stage"], "profile": pair["profile"],
                                "sensitivityVariant": name, "charge": charge,
                                "elementalMaxCharge": elemental_max, "rawMaxCharge": raw_max,
                                "reason": "requested_charge_unavailable_in_at_least_one_build"})
            continue
        add(name, copy.deepcopy(selected), charge, ("stage_fixed",))
    return specs, unavailable


def sensitivity_analysis(pairs: list[dict[str, Any]], curves: list[dict[str, str]],
                         selected: dict[str, Any], main_rows: list[dict[str, Any]],
                         catalogs: dict[str, Any], split_document: dict[str, Any],
                         cells: dict[str, dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    curve_by_id = {row["weaponLevelId"]: row for row in curves}
    references = {
        (row["stage"], row["profile"], int(row["monsterId"]), int(row["hitzoneId"]), row["scenario"]): row
        for row in main_rows if row["package"] == "I05_selected" and row["charge"] == 3
    }
    rows = []
    unavailable = []
    override_cache: dict[tuple[Any, ...], dict[str, list[int]]] = {}
    raw_cache: dict[tuple[Any, ...], dict[str, Any]] = {}
    for pair in pairs:
        curve = curve_by_id[str(pair["elementalWeaponId"])]
        specs, missing = sensitivity_specs(pair, selected, catalogs)
        for item in missing:
            unavailable.append({**item, "stage": pair["stage"], "profile": pair["profile"],
                                "monsterId": pair["monsterId"], "monster": pair["monster"],
                                "branchId": curve["branchId"], "weaponNameEs": curve["weaponNameEs"]})
        for name, config, charge, scenarios in specs:
            for scenario in scenarios:
                row = comparison_row(pair, curve, scenario, "I05_sensitivity", config, catalogs,
                                     split_document, cells, "auto", charge, override_cache, raw_cache, name)
                if row is None:
                    raise RuntimeError(f"Sensibilidad inesperadamente sin zona: {name}/{pair['profile']}")
                reference = references[(pair["stage"], pair["profile"], int(pair["monsterId"]),
                                        int(pair["hitzoneId"]), scenario)]
                row["referenceElementVsRawPct"] = reference["elementVsRawPct"]
                row["deltaPp"] = round(float(row["elementVsRawPct"]) - float(reference["elementVsRawPct"]), 4)
                row["deltaWins"] = int(row["elementWins"]) - int(reference["elementWins"])
                row["variantDescription"] = VARIANT_DESCRIPTIONS[name]
                rows.append(row)
    ensure_unique(rows)
    return rows, unavailable


def sensitivity_summaries(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    overall = []
    by_family = []
    for variant in VARIANT_ORDER:
        variant_rows = [row for row in rows if row["sensitivityVariant"] == variant]
        if not variant_rows:
            continue
        metrics = summary(variant_rows)
        overall.append({
            "sensitivityVariant": variant, "description": VARIANT_DESCRIPTIONS[variant], **metrics,
            "referenceMeanPct": round(mean(float(row["referenceElementVsRawPct"]) for row in variant_rows
                                           if row["weaknessBand"] in cal.TARGET_BANDS), 4)
            if metrics["favorableRows"] else None,
            "deltaMeanPp": round(mean(float(row["deltaPp"]) for row in variant_rows
                                      if row["weaknessBand"] in cal.TARGET_BANDS), 4)
            if metrics["favorableRows"] else None,
        })
        for family in cal.FAMILIES:
            family_rows = [row for row in variant_rows if row["family"] == family]
            family_metrics = summary(family_rows)
            by_family.append({
                "sensitivityVariant": variant, "family": family, **family_metrics,
                "deltaMeanPp": round(mean(float(row["deltaPp"]) for row in family_rows
                                          if row["weaknessBand"] in cal.TARGET_BANDS), 4)
                if family_metrics["favorableRows"] else None,
            })
    return overall, by_family


def render_branch_doc(branches: list[dict[str, Any]], main_rows: list[dict[str, Any]],
                      parameters: dict[str, Any], summary_document: dict[str, Any]) -> str:
    selected = [row for row in main_rows if row["package"] == "I05_selected"]
    stage_family = grouped_summary(selected, ("stage", "family"))
    split_scenario = grouped_summary(
        [row for row in selected if row["scenario"] in FAVORABLE_SCENARIOS], ("split", "scenario"))
    status_counts = Counter(row["branchStatus"] for row in branches)
    lines = [
        "# Análisis por rama — Iteración 05", "",
        "Fecha: 2026-11-28.  ",
        "Estado: análisis del modelo local; ninguna arma ni excepción está aprobada para implementación.", "",
        "## 1. Alcance y límites", "",
        "Se evalúan las 29 parejas de progresión guardadas, con las mismas builds y objetivos para `v03_baseline` e `I05_selected`. "
        "La matriz tiene 60 celdas: 29 con progresión aproximada, 26 sin arco elemental y 5 sin referencia Raw. "
        "Las 29 parejas son no equivalentes en habilidades; igual gasto de ranuras no demuestra causalidad exclusiva del arma. "
        "Las etapas son proxies de rareza y las recetas siguen siendo candidatas.", "",
        "La validación I05 usa solo el monstruo 67 en estas parejas. No existe una fila favorable genuinamente inédita. "
        "Los resultados son daño modelado por 60 liberaciones, no DPS ni mediciones de Recomp. "
        "Las rutas marcadas `ruta_no_favorable` se muestran solo como diagnóstico y no entran en la aceptación.", "",
        "## 2. Resultado por etapa y familia", "",
        "| Etapa | Familia | n favorable | Victorias | Derrotas | Media % | Mediana % | p10 % | Mín % | Máx % |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in stage_family:
        lines.append("| " + " | ".join(fmt(row[key]) for key in (
            "stage", "family", "favorableRows", "wins", "losses", "meanPct", "medianPct",
            "p10Pct", "minimumPct", "maximumPct")) + " |")
    lines += ["", "## 3. Separación de calibración y validación", "",
              "| Split | Escenario | n favorable | Victorias | Derrotas | Media % | Mín % | Máx % |",
              "|---|---|---:|---:|---:|---:|---:|---:|"]
    for row in split_scenario:
        lines.append("| " + " | ".join(fmt(row[key]) for key in (
            "split", "scenario", "favorableRows", "wins", "losses", "meanPct",
            "minimumPct", "maximumPct")) + " |")
    lines += ["", "La validación no se usó para seleccionar parámetros, pero no es una validación independiente de mecánicas ni de datos.", "",
              "## 4. Déficit físico y exceso elemental", "",
              "La contribución física es `(físico elemental − físico Raw) / total Raw × 100`; la elemental se calcula igual sobre el componente elemental. "
              "Ambas se expresan en puntos porcentuales. `Déficit físico` significa que la contribución física media es negativa; "
              "`exceso elemental` significa que alguna fila favorable supera el techo de su banda. Una rama puede tener déficit físico y aun así estar dentro de banda.", "",
              "| Rama | Arma | Niveles | Raw curva | Elemento curva | Físico pp | Elemento pp | Déficit físico | Exceso elemental | Estado |",
              "|---:|---|---:|---|---:|---:|---:|:---:|:---:|---|"]
    for row in branches:
        lines.append("| " + " | ".join(fmt(row[key]) for key in (
            "branchId", "weaponNameEs", "branchLevelCount", "rawCurve", "elementCurve",
            "physicalContributionPP", "elementContributionPP", "physicalDeficit",
            "elementalExcess", "branchStatus")) + " |")
    lines += ["", "Estados de rama: " + "; ".join(f"`{key}`: {value}" for key, value in sorted(status_counts.items())) + ".", "",
              "## 5. Evaluación individual de las 29 armas", "",
              "| Etapa/perfil | Arma | Rama | Fijo % | Ruta % | Neutral % | Roles equivalentes | Necesidad direccional |",
              "|---|---|---:|---:|---:|---:|---:|---|"]
    for row in branches:
        route_display = fmt(row["routePct"])
        if row["routeBand"] == "ruta_no_favorable":
            route_display += " (ruta no favorable)"
        lines.append("| " + " | ".join((
            fmt(f"{row['stage']}/{row['profile']}"), fmt(row["weaponNameEs"]), fmt(row["branchId"]),
            fmt(row["fixedPct"]), route_display, fmt(row["neutralPct"]),
            fmt(row["equivalentRoleCount"]), fmt(row["directionalNeed"]),
        )) + " |")
    lines += ["", "## 6. Excepciones candidatas", "",
              f"Hay {summary_document['branchStatusCounts'].get('pierde_en_al_menos_un_escenario', 0)} ramas con alguna derrota favorable y "
              f"{summary_document['branchStatusCounts'].get('gana_pero_fuera_de_banda', 0)} que ganan pero quedan fuera de banda. "
              "Se conservan como candidatos de investigación, no como overrides aprobados.", "",
              "| Perfil | Arco | Motivo | Acción permitida ahora |",
              "|---|---|---|---|"]
    exceptions = [row for row in branches if row["exceptionCandidate"]]
    for row in exceptions:
        reason = row["branchStatus"].replace("_", " ")
        lines.append(f"| {fmt(row['profile'])} | {fmt(row['weaponNameEs'])} | {fmt(reason)} | sin override; reunir más matchup y validar Recomp |")
    if not exceptions:
        lines.append("| — | — | Ninguna | Ninguna |")
    lines += ["", "Ninguna fila de `EXCEPCIONES_CANDIDATAS_I05.csv` modifica `modelConfig`. "
              "No se emiten valores Raw, elemento, motion values ni recubrimientos por arma porque una sola pareja no equivalente no justifica una excepción causal.", "",
              "## 7. Lectura de progresión", "",
              "Las curvas de cada rama proceden de los 735 niveles canónicos reconstruidos. La columna de curva muestra el primer y último nivel de la rama, "
              "no una fecha de desbloqueo ni una receta verificada. El jugador recibe una recompensa de estadísticas dentro de la rama, pero la ventaja competitiva "
              "frente a Raw solo puede afirmarse en los matchup favorables evaluados y con las limitaciones anteriores.", "",
              "## 8. Conclusión", "",
              "La especialización por etapa × familia mejora el baseline, pero no demuestra todavía la filosofía completa en todas las etapas, familias y perfiles. "
              "Las derrotas y excesos individuales siguen visibles; no se ocultan tras una media global. No se aprueba implementación hasta validar mecánicas y builds en Recomp.", ""]
    return "\n".join(lines)


def render_sensitivity_doc(rows: list[dict[str, Any]], unavailable: list[dict[str, Any]],
                           overall: list[dict[str, Any]], by_family: list[dict[str, Any]],
                           parameters: dict[str, Any], summary: dict[str, Any],
                           selected_rows: list[dict[str, Any]]) -> str:
    overall_by_variant = {row["sensitivityVariant"]: row for row in overall}
    family_delta = {(row["sensitivityVariant"], row["family"]): row["deltaMeanPp"] for row in by_family}
    available = [row for row in overall if row["favorableRows"]]
    largest_drop = min(available, key=lambda row: row["deltaMeanPp"]) if available else None
    largest_gain = max(available, key=lambda row: row["deltaMeanPp"]) if available else None
    status_counts = parameters["cellStatusCounts"]
    accepted = [row for row in summary["stageFamilySummaries"] if row["meetsCoreCriteria"]]
    accepted_names = ", ".join(f"{row['stage']}/{row['family']}" for row in accepted)
    splits_by_cell = defaultdict(set)
    for row in selected_rows:
        if row["scenario"] in FAVORABLE_SCENARIOS:
            splits_by_cell[(row["stage"], row["family"])].add(row["split"])
    calibration_only = sum(splits_by_cell[(row["stage"], row["family"])] == {"calibration"}
                           for row in accepted)
    with_validation = len(accepted) - calibration_only
    lines = [
        "# Análisis de sensibilidad — Modelo v5", "",
        "Fecha: 2026-11-28.  ",
        "Estado: sensibilidades locales una a una; no son un factorial completo ni pruebas de mecánicas de Recomp.", "",
        "## 1. Método", "",
        "Cada variante parte de `I05_selected` y cambia un solo factor sobre las mismas 29 parejas. "
        "Se comparan filas favorables de objetivo fijo y ruta; C1/C2/C4 directos usan solo objetivo fijo porque la ruta I05 está construida para C3. "
        "Los deltas son puntos porcentuales frente a la fila de referencia C3. No se seleccionaron parámetros con estas variantes. "
        "Los overrides v5 de niveles y motion values actúan solo sobre el arco elemental; la referencia Raw conserva la semántica v4.", "",
        f"La calibración produjo {status_counts['calibrated_experimental_not_approved']} celdas experimentales no aprobadas, "
        f"{status_counts['partial_candidate_not_approved']} parciales, {status_counts['best_candidate_fails_acceptance']} fallida "
        f"y {status_counts['unavailable_no_elemental_bow_in_proxy']} sin arco elemental en el proxy. "
        f"Al reevaluar las {len(summary['stageFamilySummaries'])} celdas disponibles sobre todas las filas favorables, "
        f"{len(accepted)} cumplen el núcleo de aceptación: {accepted_names}. "
        f"Solo {calibration_only} de esas celdas usa exclusivamente calibración; las otras {with_validation} incluyen validación. "
        "Las sensibilidades no corrigen ni ocultan esos estados.", "",
        "## 2. Efecto global", "",
        "| Variante | n | Victorias | Derrotas | Media % | Δ medio pp | Mín % | Máx % |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in overall:
        lines.append("| " + " | ".join(fmt(row[key]) for key in (
            "sensitivityVariant", "favorableRows", "wins", "losses", "meanPct",
            "deltaMeanPp", "minimumPct", "maximumPct")) + " |")
    lines += ["", "## 3. Efecto medio por familia", "",
              "| Variante | Rapid Δ pp | Spread Δ pp | Pierce Δ pp |",
              "|---|---:|---:|---:|"]
    for variant in VARIANT_ORDER:
        if variant not in overall_by_variant:
            continue
        lines.append(f"| {fmt(variant)} | {fmt(family_delta.get((variant, 'Rapid')))} | "
                     f"{fmt(family_delta.get((variant, 'Spread')))} | {fmt(family_delta.get((variant, 'Pierce')))} |")
    lines += ["", "## 4. Cargas no disponibles", "",
              "| Variante | Perfil | Carga | Máx elemental | Máx Raw | Motivo |",
              "|---|---|---:|---:|---:|---|"]
    for row in unavailable:
        lines.append("| " + " | ".join(fmt(row.get(key)) for key in (
            "sensitivityVariant", "profile", "charge", "elementalMaxCharge", "rawMaxCharge", "reason")) + " |")
    if not unavailable:
        lines.append("| — | — | — | — | — | Ninguna |")
    lines += ["", "## 5. Interacciones observadas", ""]
    if largest_drop:
        lines.append(f"- La reducción media más grande la produce `{largest_drop['sensitivityVariant']}`: {fmt(largest_drop['deltaMeanPp'])} pp.")
    if largest_gain:
        lines.append(f"- El aumento medio más grande lo produce `{largest_gain['sensitivityVariant']}`: {fmt(largest_gain['deltaMeanPp'])} pp.")
    for variant in ("rawFactor_minus_0.10", "rawFactor_plus_0.10", "elementOffset_minus_0.10",
                    "elementOffset_plus_0.10", "powerShotElement_1.00", "shotUpElement_1.00",
                    "C4_unretyped", "motionValues_minus_10pct", "motionValues_plus_10pct",
                    "coatingCapacity_10", "coatingCapacity_30", "coatingStrength_1.00", "noElementCoatings"):
        row = overall_by_variant.get(variant)
        if row:
            lines.append(f"- `{variant}`: media {fmt(row['meanPct'])}%, Δ {fmt(row['deltaMeanPp'])} pp, "
                         f"{row['wins']}/{row['favorableRows']} victorias.")
    lines += ["- `coatingStrength_1.00` y `noElementCoatings` tienen el mismo daño modelado: un multiplicador elemental 1,00 neutraliza el recubrimiento; puede cambiar la etiqueta elegida, pero no el total.",
              "", "Los recubrimientos, Power Shot, Shot Up, C4 y motion values modulan el resultado, pero una variante no identifica por sí sola "
              "la causa mecánica dentro del juego. Los efectos no son aditivos y no deben extrapolarse a otros paquetes.", "",
              "## 6. Decisiones de diseño que no se toman", "",
              "- No se modifican niveles de disparo por una sensibilidad pequeña o por una sola rama.",
              "- No se modifican motion values sin evidencia de Recomp y sin análisis anatómico específico.",
              "- No se cambian capacidad o multiplicadores de recubrimientos como mecánicas confirmadas.",
              "- No se aprueba C4 sin retipar ni se cambia su tipo almacenado.",
              "- No se convierten las variantes en excepciones por perfil o arma.", "",
              "## 7. Conclusión", "",
              "Las palancas principales siguen siendo Raw físico y offset elemental por etapa × familia. "
              "Las demás variables son moduladores y requieren protocolo Recomp antes de convertirse en cambios definitivos. "
              "Ninguna sensibilidad de este informe aprueba una modificación del mod.", ""]
    return "\n".join(lines)


def run() -> None:
    parser = argparse.ArgumentParser(description="Evalúa ramas y sensibilidades de Iteración 05.")
    parser.add_argument("--checkpoint-dir", type=Path,
                        default=ROOT / "checkpoints" / "evaluation_stage_family_v1")
    parser.add_argument("--checkpoint-only", action="store_true",
                        help="Escribe y preserva las salidas sin reemplazar los entregables finales.")
    args = parser.parse_args()
    if not args.checkpoint_only:
        existing = [path for path in FINAL_OUTPUTS if path.exists()]
        if existing:
            raise FileExistsError("No se sobrescribirán salidas finales existentes: " + ", ".join(map(str, existing)))
    parameters = json.loads(PARAMETERS.read_text(encoding="utf-8"))
    if parameters["approvalStatus"] != "not_approved_no_implementation":
        raise RuntimeError("Los parámetros no conservan el estado no aprobado.")
    input_hashes = verify_inputs(parameters)
    cells = cell_map(parameters)
    split_document = json.loads(SPLIT.read_text(encoding="utf-8"))
    pairs_document = json.loads(STAGE_DATA.read_text(encoding="utf-8"))
    pairs = pairs_document["pairs"]
    if len(pairs) != 29 or any(int(pair["equivalentRoleCount"]) >= 7 for pair in pairs):
        raise RuntimeError("Se esperaban 29 parejas no equivalentes.")
    curves = read_csv(CURVES)
    if len(curves) != 735:
        raise RuntimeError("Se esperaban 735 niveles de curva.")
    args.checkpoint_dir.mkdir(parents=True, exist_ok=False)
    manifest = {
        "schemaVersion": 1, "status": "running",
        "startedAtUtc": datetime.now(timezone.utc).isoformat(),
        "inputHashes": input_hashes, "parametersSha256": sha256_file(PARAMETERS),
        "splitSha256": sha256_file(SPLIT), "pairCount": len(pairs),
        "publicationMode": "checkpoint_only" if args.checkpoint_only else "final_outputs",
        "neutralSelectionRule": "same monster; visible shot>=45 and element<15; max shot, min element, min hitzone id",
    }
    write_json(args.checkpoint_dir / "RUN_MANIFEST.json", manifest)
    catalogs = dm.load_catalogs(cal.WEAPON_DB, cal.GEAR_DB)
    curve_by_id = {row["weaponLevelId"]: row for row in curves}
    pair_keys = [(pair["stage"], pair["profile"]) for pair in pairs]
    if len(set(pair_keys)) != len(pair_keys):
        raise RuntimeError("Hay parejas duplicadas por etapa y perfil.")
    for pair in pairs:
        request = cal.base_request(pair["elementalBuild"], int(pair["monsterId"]), int(pair["hitzoneId"]))
        identity = dm._identity(dm._build_state(request, catalogs)["bow"])
        expected_profile = f"{pair['shotType']}/{pair['element']}"
        if (identity["stage"], identity["family"], identity["profile"]) != (
                pair["stage"], pair["shotType"], expected_profile):
            raise RuntimeError(f"Identidad v5 inconsistente para {pair['stage']}/{pair['profile']}: {identity}")
        zone = next(row for row in catalogs["hitzones"] if int(row["id_hitzona"]) == int(pair["hitzoneId"]))
        if (int(zone.get(cal.ELEMENT_COLUMN[pair["element"]], 0) or 0) < 15
                or int(zone.get("disparo", 0) or 0) < 45):
            raise RuntimeError(f"El objetivo guardado no es favorable para {pair['stage']}/{pair['profile']}")
    override_cache: dict[tuple[Any, ...], dict[str, list[int]]] = {}
    raw_cache: dict[tuple[Any, ...], dict[str, Any]] = {}
    main_rows = []
    neutral_pair_count = 0
    for package, config in (("v03_baseline", cal.BASELINE), ("I05_selected", parameters["modelConfig"])):
        for pair in pairs:
            curve = curve_by_id[str(pair["elementalWeaponId"])]
            for scenario in FAVORABLE_SCENARIOS:
                row = comparison_row(pair, curve, scenario, package, config, catalogs,
                                     split_document, cells, "auto", 3, override_cache, raw_cache)
                if row is None:
                    raise RuntimeError(f"Fila principal ausente: {package}/{pair['profile']}/{scenario}")
                main_rows.append(row)
            neutral = comparison_row(pair, curve, "neutral_fixed", package, config, catalogs,
                                     split_document, cells, "auto", 3, override_cache, raw_cache)
            if neutral is not None:
                main_rows.append(neutral)
                if package == "I05_selected":
                    neutral_pair_count += 1
    ensure_unique(main_rows)
    write_csv(args.checkpoint_dir / "RESULTADOS_ITERACION_05.csv", main_rows)

    branches = branch_analysis(pairs, curves, main_rows, cells)
    exceptions = [{
        "stage": row["stage"], "profile": row["profile"], "branchId": row["branchId"],
        "weaponLevelId": row["weaponLevelId"], "weaponNameEs": row["weaponNameEs"],
        "monsterId": row["monsterId"], "monster": row["monster"],
        "fixedPct": row["fixedPct"], "routePct": row["routePct"],
        "losses": row["losses"], "outsideBandRows": row["outsideBandRows"],
        "branchStatus": row["branchStatus"], "directionalNeed": row["directionalNeed"],
        "equivalentRoleCount": row["equivalentRoleCount"],
        "evidenceStatus": row["evidenceStatus"], "approvalStatus": row["approvalStatus"],
    } for row in branches if row["exceptionCandidate"]]
    write_csv(args.checkpoint_dir / "ANALISIS_RAMAS_I05.csv", branches)
    write_csv(args.checkpoint_dir / "EXCEPCIONES_CANDIDATAS_I05.csv", exceptions)

    sensitivity_rows, unavailable = sensitivity_analysis(
        pairs, curves, parameters["modelConfig"], main_rows, catalogs, split_document, cells)
    overall_sensitivity, family_sensitivity = sensitivity_summaries(sensitivity_rows)
    write_csv(args.checkpoint_dir / "SENSIBILIDAD_I05.csv", sensitivity_rows)
    write_csv(args.checkpoint_dir / "SENSIBILIDAD_NO_DISPONIBLE_I05.csv", unavailable)

    selected_rows = [row for row in main_rows if row["package"] == "I05_selected"]
    calibration_ids = sorted({int(row["monsterId"]) for row in selected_rows if row["split"] == "calibration"})
    validation_ids = sorted({int(row["monsterId"]) for row in selected_rows if row["split"] == "validation"})
    summary_document = {
        "schemaVersion": 1, "status": "evaluated_experimental_not_approved",
        "generatedAtUtc": datetime.now(timezone.utc).isoformat(),
        "approvalStatus": "not_approved_no_implementation",
        "inputHashes": input_hashes, "parametersSha256": sha256_file(PARAMETERS),
        "cellStatusCounts": parameters["cellStatusCounts"],
        "matrixCoverage": {
            "cells": 60, "savedApproximateProgressionPairs": 29,
            "withoutElementalBow": 26, "withoutRawReference": 5,
            "validEquivalentBuildComparisons": 0,
            "unavailableCalibrationCells": ["G_regular_proxy/Pierce", "Desviante_rareza_11/Spread"],
        },
        "counts": {
            "pairs": len(pairs), "mainRows": len(main_rows), "neutralPairs": neutral_pair_count,
            "branchRows": len(branches), "exceptionCandidates": len(exceptions),
            "sensitivityRows": len(sensitivity_rows), "sensitivityUnavailableRows": len(unavailable),
        },
        "splitUsage": {
            "calibrationPairCount": sum(cal.split_for_monster(int(pair["monsterId"]), split_document) == "calibration"
                                        for pair in pairs),
            "validationPairCount": sum(cal.split_for_monster(int(pair["monsterId"]), split_document) == "validation"
                                       for pair in pairs),
            "calibrationMonsterIdsUsed": calibration_ids, "validationMonsterIdsUsed": validation_ids,
            "validationIsSingleHistoricallyExposedMonster": validation_ids == [67],
            "genuinelyUnseenFavorableValidationExists": False,
        },
        "packageSummaries": grouped_summary(main_rows, ("package", "split", "scenario")),
        "stageFamilySummaries": grouped_summary(selected_rows, ("stage", "family")),
        "profileSummaries": grouped_summary(selected_rows, ("profile",)),
        "neutralSummaries": grouped_summary([row for row in main_rows if row["scenario"] == "neutral_fixed"],
                                            ("package",), favorable_only=False),
        "branchStatusCounts": dict(sorted(Counter(row["branchStatus"] for row in branches).items())),
        "exceptionProfiles": sorted({row["profile"] for row in exceptions}),
        "sensitivityOverall": overall_sensitivity, "sensitivityByFamily": family_sensitivity,
        "sensitivityUnavailable": unavailable,
        "limitations": [
            "All 29 progression build pairs are not_equivalent; results are conditional estimates.",
            "I05 validation pairs use only historically exposed monster 67; no genuinely unseen favorable validation exists.",
            "Neutral/resistant evidence is a supplemental fixed-hitzone screen, not an anatomical route.",
            "Sensitivities are one-at-a-time and not additive or a full factorial design.",
            "Stages are rarity proxies and recipes/unlocks remain candidates.",
            "Damage is 60 modeled releases, not DPS or a Recomp measurement.",
            "No Recomp mechanic, motion value, coating rule or weapon override is approved.",
        ],
    }
    write_json(args.checkpoint_dir / "RESUMEN_EVALUACION_I05.json", summary_document)
    branch_doc = render_branch_doc(branches, main_rows, parameters, summary_document)
    sensitivity_doc = render_sensitivity_doc(
        sensitivity_rows, unavailable, overall_sensitivity, family_sensitivity,
        parameters, summary_document, selected_rows)
    atomic_write_text(args.checkpoint_dir / "ANALISIS_POR_RAMA.md", branch_doc)
    atomic_write_text(args.checkpoint_dir / "ANALISIS_SENSIBILIDAD_V5.md", sensitivity_doc)

    if not args.checkpoint_only:
        write_csv(FINAL_RESULTS, main_rows)
        write_csv(FINAL_SENSITIVITY, sensitivity_rows)
        write_csv(FINAL_UNAVAILABLE, unavailable)
        write_csv(FINAL_BRANCHES, branches)
        write_csv(FINAL_EXCEPTIONS, exceptions)
        write_json(FINAL_SUMMARY, summary_document)
        atomic_write_text(FINAL_BRANCH_DOC, branch_doc)
        atomic_write_text(FINAL_SENSITIVITY_DOC, sensitivity_doc)
    preserved = args.checkpoint_dir / ("outputs" if args.checkpoint_only else "final_outputs_v1")
    preserved.mkdir(exist_ok=False)
    for path in FINAL_OUTPUTS:
        source = args.checkpoint_dir / path.name if args.checkpoint_only else path
        shutil.copy2(source, preserved / path.name)
    manifest["status"] = "completed"
    manifest["completedAtUtc"] = datetime.now(timezone.utc).isoformat()
    manifest["counts"] = summary_document["counts"]
    output_paths = ([args.checkpoint_dir / path.name for path in FINAL_OUTPUTS]
                    if args.checkpoint_only else FINAL_OUTPUTS)
    manifest["outputHashes"] = {relative_path(path): sha256_file(path) for path in output_paths}
    write_json(args.checkpoint_dir / "RUN_MANIFEST.json", manifest)
    print(json.dumps(summary_document["counts"], ensure_ascii=True), flush=True)
    print(json.dumps(summary_document["branchStatusCounts"], ensure_ascii=True), flush=True)


if __name__ == "__main__":
    run()
