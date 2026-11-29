from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import io
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
I05 = ROOT.parent / "iteration-05"
I03 = ROOT.parent / "iteration-03"
PROJECT = ROOT.parents[2]
CHECKPOINT = I05 / "checkpoints" / "evaluation_stage_family_v7"
FAVORABLE = {"moderada", "clara", "muy_alta"}
TARGETS = {"moderada": (5.0, 12.0), "clara": (10.0, 20.0), "muy_alta": (15.0, 25.0)}
TEST_STATES = {
    "confirmed_runtime", "partially_confirmed", "hypothesis_supported",
    "hypothesis_rejected", "inconclusive", "not_tested",
}
RECIPE_STATES = {
    "verified_mhgu", "corroborated_mhgu", "candidate_mhxx", "candidate_hyper",
    "single_source", "unknown", "conflicting",
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def canonical_hash(value: Any) -> str:
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def csv_text(rows: list[dict[str, Any]], fieldnames: list[str]) -> str:
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({key: row.get(key, "") for key in fieldnames})
    return output.getvalue()


def parse_json(value: str, default: Any) -> Any:
    if not value or value == "unknown":
        return default
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return default


def weakness_band(value: int) -> str:
    if value >= 30:
        return "muy_alta"
    if value >= 20:
        return "clara"
    if value >= 15:
        return "moderada"
    return "fuera_de_favorable"


def active_vector(build: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for skill in build.get("activeSkills", []):
        rows.append({
            "treeId": int(skill["treeId"]),
            "name": skill.get("name", ""),
            "nameEn": skill.get("nameEn", ""),
            "threshold": int(skill["threshold"]),
            "points": int(skill.get("points", 0)),
        })
    return sorted(rows, key=lambda row: (row["treeId"], row["threshold"], row["nameEn"]))


def active_signature(build: dict[str, Any]) -> list[list[int]]:
    return [[row["treeId"], row["threshold"]] for row in active_vector(build)]


def vector_difference(left: dict[str, Any], right: dict[str, Any]) -> list[dict[str, Any]]:
    left_map = {(row["treeId"], row["threshold"]): row for row in active_vector(left)}
    right_map = {(row["treeId"], row["threshold"]): row for row in active_vector(right)}
    result = []
    for key in sorted(set(left_map) | set(right_map)):
        if key not in left_map:
            result.append({"treeId": key[0], "threshold": key[1], "presentIn": "raw_only"})
        elif key not in right_map:
            result.append({"treeId": key[0], "threshold": key[1], "presentIn": "elemental_only"})
    return result


def load_model() -> Any:
    path = I05 / "scripts" / "damage_model_v5.py"
    spec = importlib.util.spec_from_file_location("_damage_model_v5_for_i06_templates", path)
    if spec is None or spec.loader is None:
        raise ImportError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build_sources() -> dict[str, Any]:
    curves = read_csv(I05 / "CURVAS_PROGRESION_ARCOS.csv")
    pairs = read_json(I03 / "results" / "builds_progresion_v3.json")
    results = read_csv(CHECKPOINT / "RESULTADOS_ITERACION_05.csv")
    exceptions = read_csv(I05 / "results" / "EXCEPCIONES_CANDIDATAS_I05.csv")
    recipes = read_csv(I05 / "RECETAS_Y_DESBLOQUEOS.csv")
    exposure = read_csv(I05 / "results" / "EXPOSICION_MONSTRUOS_I05.csv")
    hitzones = read_csv(PROJECT / "data" / "csv" / "monstruo_hitzonas.csv")
    return {
        "curves": curves,
        "curveById": {int(row["weaponLevelId"]): row for row in curves},
        "pairs": pairs,
        "results": results,
        "exceptions": exceptions,
        "recipes": recipes,
        "exposure": exposure,
        "hitzones": hitzones,
        "zoneById": {int(row["id_hitzona"]): row for row in hitzones},
        "model": load_model(),
    }


def pair_reference_map(results: list[dict[str, str]]) -> dict[tuple[int, str], dict[str, str]]:
    return {
        (int(row["branchId"]), row["scenario"]): row
        for row in results
        if row["package"] == "I05_selected" and row["sensitivityVariant"] == "reference"
    }


def build_equivalence_rows(sources: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for index, pair in enumerate(sources["pairs"]["pairs"], start=1):
        elemental = pair["elementalBuild"]
        raw = pair["rawBuild"]
        elemental_vector = active_vector(elemental)
        raw_vector = active_vector(raw)
        elemental_signature = active_signature(elemental)
        raw_signature = active_signature(raw)
        equivalent = elemental_signature == raw_signature
        rows.append({
            "pairId": f"I06-P{index:03d}",
            "stage": pair["stage"],
            "profile": pair["profile"],
            "elementalWeaponLevelId": pair["elementalWeaponId"],
            "rawWeaponLevelId": pair["rawWeaponId"],
            "monsterId": pair["monsterId"],
            "hitzoneId": pair["hitzoneId"],
            "elementalBuildId": f"I05-E-P{index:03d}",
            "rawBuildId": f"I05-R-P{index:03d}",
            "elementalActiveSkillsJson": canonical(elemental_vector),
            "rawActiveSkillsJson": canonical(raw_vector),
            "elementalVectorSha256": canonical_hash(elemental_signature),
            "rawVectorSha256": canonical_hash(raw_signature),
            "sameJewelSlotSpend": pair["sharedJewelSlotSpend"],
            "elementalSkillsFulfilled": pair["elementalSkillsFulfilled"],
            "rawSkillsFulfilled": pair["rawSkillsFulfilled"],
            "equivalentRoleCountI05": pair["equivalentRoleCount"],
            "roleCountI05": 7,
            "fullVectorEquivalent": equivalent,
            "vectorDifferenceJson": canonical(vector_difference(elemental, raw)),
            "equivalenceStatusI06": "equivalent" if equivalent else "not_equivalent",
            "agreedTargetVectorJson": "",
            "legalTargetVectorAvailable": "unknown",
            "searchStatus": "not_run",
            "noEquivalentBuildAvailableClaimed": False,
            "optimizerLimitsJson": canonical(sources["pairs"]["optimizerLimits"]),
            "talismanUsedI05": canonical(elemental.get("talisman")),
            "conclusion": "vector_completo_igual" if equivalent else "builds_guardadas_no_equivalentes_no_es_prueba_de_inexistencia",
        })
    return rows


def comparison_rows(sources: dict[str, Any], matrix: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    isolated = []
    equivalent = []
    practical = []
    references = pair_reference_map(sources["results"])
    for pair, equivalence in zip(sources["pairs"]["pairs"], matrix):
        elemental_weapon = pair["elementalWeapon"]
        raw_weapon = pair["rawWeapon"]
        fixed = references[(int(pair["elementalWeaponId"] and next(
            row["branchId"] for row in sources["curves"]
            if int(row["weaponLevelId"]) == int(pair["elementalWeaponId"])
        )), "stage_fixed")]
        route = references[(int(fixed["branchId"]), "stage_route")]
        common = {
            "pairId": equivalence["pairId"],
            "stage": pair["stage"],
            "profile": pair["profile"],
            "elementalWeaponLevelId": pair["elementalWeaponId"],
            "rawWeaponLevelId": pair["rawWeaponId"],
            "monsterId": pair["monsterId"],
            "hitzoneId": pair["hitzoneId"],
            "elementalWeaponNameEs": elemental_weapon["nameEs"],
            "rawWeaponNameEs": raw_weapon["nameEs"],
            "elementalC3Type": elemental_weapon["charge3Type"],
            "rawC3Type": raw_weapon["charge3Type"],
            "elementalC3Level": elemental_weapon["charge3Level"],
            "rawC3Level": raw_weapon["charge3Level"],
            "sameC3Type": elemental_weapon["charge3Type"] == raw_weapon["charge3Type"],
            "sameC3Level": elemental_weapon["charge3Level"] == raw_weapon["charge3Level"],
            "equivalenceStatusI05": "not_equivalent",
            "fullVectorEquivalentI05": equivalence["fullVectorEquivalent"],
            "status": "not_tested",
            "observedElementalTotal": "",
            "observedRawTotal": "",
            "elementVsRawPct": "",
            "evidencePath": "",
            "conclusion": "plantilla_preparada_sin_ejecutar",
        }
        isolated.append({
            **common,
            "comparisonType": "weapon_isolated",
            "commonBuildId": "",
            "commonArmorIdsJson": "",
            "commonCharmId": "",
            "commonJewelsJson": "",
            "commonActiveSkillsJson": "",
            "commonBuildLegalBoth": "unknown",
            "sameBuffs": "unknown",
            "sameDistance": "unknown",
            "sameImpactCount": "unknown",
            "coating": "none",
            "shotLevelControl": "same_C3_level" if common["sameC3Level"] else "requires_matching_level_or_separate_effect",
            "attribution": "weapon_statistics_only_if_all_controls_pass",
        })
        equivalent.append({
            **common,
            "comparisonType": "equivalent_builds",
            "agreedTargetVectorJson": "",
            "elementalCandidateVectorJson": equivalence["elementalActiveSkillsJson"],
            "rawCandidateVectorJson": equivalence["rawActiveSkillsJson"],
            "elementalVectorSha256": equivalence["elementalVectorSha256"],
            "rawVectorSha256": equivalence["rawVectorSha256"],
            "exactVectorEquivalent": equivalence["fullVectorEquivalent"],
            "optimizerSearchStatus": "not_run",
            "optimalityProven": False,
            "noEquivalentBuildAvailable": "not_claimed",
            "coating": "none",
            "attribution": "weapon_plus_any_uncontrolled_residual",
        })
        practical.append({
            **common,
            "comparisonType": "best_practical_builds",
            "elementalBuildId": equivalence["elementalBuildId"],
            "rawBuildId": equivalence["rawBuildId"],
            "elementalActiveSkillsJson": equivalence["elementalActiveSkillsJson"],
            "rawActiveSkillsJson": equivalence["rawActiveSkillsJson"],
            "elementalVectorSha256": equivalence["elementalVectorSha256"],
            "rawVectorSha256": equivalence["rawVectorSha256"],
            "buildOptimizationStatus": "heuristic_i05_reference_not_reoptimized",
            "optimalityProven": False,
            "i05FixedElementVsRawPct": fixed["elementVsRawPct"],
            "i05RouteElementVsRawPct": route["elementVsRawPct"],
            "i05RouteUsable": route["weaknessBand"] in FAVORABLE,
            "coating": "separate_after_intrinsic_comparison",
            "attribution": "practical_specialization_not_exclusive_weapon_effect",
        })
    return isolated, equivalent, practical


def make_case(
    sources: dict[str, Any],
    test_id: str,
    mechanic: str,
    hypothesis: str,
    bow_id: int,
    charge: int,
    *,
    variant: str = "baseline",
    monster_id: int = 65,
    hitzone_id: int = 240,
    coating: str = "none",
    power_shot: bool = False,
    build_requirement: str = "sin_habilidades_no_modeladas_build_controlada",
    distance_control: str = "critical",
    releases: int = 10,
    repetitions: int = 3,
    attack_kind: str = "single_shot",
    notes: str = "",
) -> dict[str, Any]:
    bow = sources["curveById"][bow_id]
    model_bow = dict(bow)
    for charge_index in range(1, 5):
        model_bow[f"carga{charge_index}_tipo"] = bow[f"charge{charge_index}Type"]
        model_bow[f"carga{charge_index}_nivel"] = bow[f"charge{charge_index}Level"]
    record = sources["model"]._shot_record(model_bow, charge, "original", None)
    if record is None:
        raise ValueError(f"Sin carga {charge} para {bow_id}")
    zone = sources["zoneById"][hitzone_id]
    element_column = {
        "Fuego": "fuego", "Agua": "agua", "Hielo": "hielo",
        "Trueno": "trueno", "Dragon": "dragon", "Dragón": "dragon",
    }.get(bow["element"])
    element_hitzone = zone[element_column] if element_column else 0
    return {
        "testId": test_id,
        "mechanic": mechanic,
        "variant": variant,
        "hypothesis": hypothesis,
        "controlVariable": mechanic,
        "recompVersion": "",
        "recompBuildHash": "",
        "platform": "",
        "region": "",
        "gameUnmodified": "",
        "runtimeIdentityStatus": "not_verified",
        "bowLevelId": bow_id,
        "bowNameEs": bow["weaponNameEs"],
        "branchId": bow["branchId"],
        "upgradeLevel": bow["upgradeLevel"],
        "displayedRaw": bow["raw"],
        "displayedElement": bow["elementValue"],
        "element": bow["element"],
        "affinity": bow["affinity"],
        "buildId": "",
        "buildRequirement": build_requirement,
        "armorIdsJson": "",
        "charmId": "",
        "jewelsJson": "",
        "activeSkillsJson": "",
        "skillsVerified": "",
        "monsterId": monster_id,
        "monster": next(row["monster"] for row in sources["exposure"] if int(row["monsterId"]) == monster_id),
        "hitzoneId": hitzone_id,
        "part": zone["nombre_parte_es"],
        "shotHitzone": zone["disparo"],
        "elementHitzone": element_hitzone,
        "monsterState": zone["estado_tabla"],
        "monsterCondition": zone["condicion_estado_es"],
        "charge": charge,
        "shotTypeStored": record["shotType"],
        "shotLevelStored": record["shotLevel"],
        "c3Type": bow["charge3Type"],
        "c4TypeStored": bow["charge4Type"],
        "c4RetypeHypothesis": charge == 4 and bow["charge4Type"] != bow["charge3Type"],
        "powerShot": power_shot,
        "coating": coating,
        "coatingCapacityBefore": "",
        "distanceControl": distance_control,
        "distance": "",
        "attackKind": attack_kind,
        "releasesPerTest": releases,
        "repetitionsPlanned": repetitions,
        "impactsExpectedPerRelease": len(record["mvs"]),
        "modelMotionValuesAssumedJson": canonical(record["mvs"]),
        "motionValueEvidenceStatus": "model_assumption_not_runtime_confirmed",
        "predictionPhysical": "",
        "predictionElemental": "",
        "predictionTotal": "",
        "predictionSource": "damage_model_v5_pending_controlled_build",
        "predictionConfigSha256": "",
        "observedPhysical": "",
        "observedElemental": "",
        "observedTotal": "",
        "evidencePath": "",
        "status": "not_tested",
        "conclusion": "procedimiento_preparado_no_ejecutado",
        "notes": notes,
    }


def test_cases(sources: dict[str, Any]) -> list[dict[str, Any]]:
    cases = []
    add = lambda *args, **kwargs: cases.append(make_case(sources, *args, **kwargs))
    add("I06-R01", "raw_true_and_distance", "El Raw usado se relaciona con el mostrado y la distancia mediante una regla reproducible.", 214, 3, variant="distancia_critica", distance_control="critical")
    add("I06-R02", "raw_true_and_distance", "Fuera de distancia crítica cambia solo el factor físico aplicado.", 214, 3, variant="fuera_distancia", distance_control="outside")
    add("I06-R03", "shot_hitzone", "La hitzone física multiplica el componente físico por impacto.", 214, 3, variant="cabeza", hitzone_id=240)
    add("I06-R04", "shot_hitzone", "La hitzone física multiplica el componente físico por impacto.", 214, 3, variant="cuerpo", hitzone_id=242)
    add("I06-R05", "positive_affinity", "La afinidad positiva produce críticos con daño físico crítico reproducible.", 143, 3, variant="affinity_plus_15", releases=30)
    add("I06-R06", "zero_affinity", "La afinidad cero no produce críticos físicos.", 214, 3, variant="affinity_zero", releases=30)
    add("I06-R07", "negative_affinity", "La afinidad negativa reduce el daño físico medio por debajo del no crítico.", 142, 3, variant="affinity_minus_25", releases=30)
    add("I06-R08", "critical_boost", "Critical Boost modifica el crítico físico, no el golpe no crítico.", 143, 3, variant="sin_Critical_Boost", releases=30)
    add("I06-R09", "critical_boost", "Critical Boost modifica el crítico físico, no el golpe no crítico.", 143, 3, variant="con_Critical_Boost", releases=30, build_requirement="misma_build_que_I06-R08_mas_Critical_Boost")
    add("I06-R10", "rounding_and_truncation", "Impactos idénticos revelan el orden de redondeo/truncamiento físico.", 214, 3, variant="repeticion_impactos_identicos", releases=20, repetitions=2)
    add("I06-E01", "element_display_and_conversion", "El elemento mostrado no es necesariamente el valor elemental usado.", 326, 3, variant="elemento_15", monster_id=67, hitzone_id=266)
    add("I06-E02", "element_display_and_conversion", "El elemento mostrado no es necesariamente el valor elemental usado.", 314, 3, variant="elemento_26")
    add("I06-E03", "element_display_and_conversion", "El elemento mostrado no es necesariamente el valor elemental usado.", 307, 3, variant="elemento_32", monster_id=96, hitzone_id=644)
    add("I06-E04", "element_display_and_conversion", "El elemento mostrado no es necesariamente el valor elemental usado.", 180, 3, variant="elemento_60", monster_id=113, hitzone_id=877)
    add("I06-E05", "element_hitzone", "La hitzone elemental modifica el componente elemental por impacto.", 314, 3, variant="fuego_30", hitzone_id=240)
    add("I06-E06", "element_hitzone", "La hitzone elemental modifica el componente elemental por impacto.", 314, 3, variant="fuego_25", hitzone_id=242)
    add("I06-E07", "critical_element", "Critical Element modifica el crítico elemental sin alterar el componente físico.", 326, 3, variant="sin_Critical_Element", monster_id=67, hitzone_id=266, releases=30)
    add("I06-E08", "critical_element", "Critical Element modifica el crítico elemental sin alterar el componente físico.", 326, 3, variant="con_Critical_Element", monster_id=67, hitzone_id=266, releases=30, build_requirement="misma_build_que_I06-E07_mas_Critical_Element")
    add("I06-E09", "element_attack", "Element Attack modifica el componente elemental y no el físico.", 314, 3, variant="sin_Element_Attack")
    add("I06-E10", "element_attack", "Element Attack modifica el componente elemental y no el físico.", 314, 3, variant="con_Element_Attack", build_requirement="misma_build_que_I06-E09_mas_Element_Attack")
    add("I06-E11", "element_rounding_and_truncation", "Impactos elementales idénticos revelan redondeo/truncamiento.", 314, 3, variant="repeticion_impactos_identicos", releases=20, repetitions=2)
    for family, bow_id, prefix in (("Rapid", 314, "C"), ("Spread", 222, "S"), ("Pierce", 121, "P")):
        for charge in range(1, 5):
            add(f"I06-{prefix}{charge}", "charge_type_level_impacts", "Se confirman tipo, nivel, impactos y daño por impacto de la carga.", bow_id, charge, variant=f"{family}_C{charge}")
    add("I06-H3", "heavy_bow", "Heavy usa su propia secuencia, impactos y motion values.", 92, 3, variant="Heavy_C3")
    add("I06-C4A", "c4_retype", "C4 conserva el nivel numérico de C4 aunque adopte el tipo de C3.", 314, 3, variant="C3_referencia_Rapid_nivel_4")
    add("I06-C4B", "c4_retype", "C4 conserva el nivel numérico de C4 aunque adopte el tipo de C3.", 314, 4, variant="C4_almacenado_Heavy_nivel_5_hipotesis_Rapid_nivel_5", notes="No cambiar el tipo almacenado del arma antes de medir.")
    add("I06-PS01", "power_shot_physical", "Power Shot modifica el componente físico con regla propia.", 214, 3, variant="sin_Power_Shot", attack_kind="single_shot")
    add("I06-PS02", "power_shot_physical", "Power Shot modifica el componente físico con regla propia.", 214, 3, variant="con_Power_Shot", power_shot=True, attack_kind="power_shot")
    add("I06-PS03", "power_shot_elemental", "Power Shot no recibe bonificación elemental salvo evidencia explícita.", 314, 3, variant="sin_Power_Shot", attack_kind="single_shot")
    add("I06-PS04", "power_shot_elemental", "Power Shot no recibe bonificación elemental salvo evidencia explícita.", 314, 3, variant="con_Power_Shot", power_shot=True, attack_kind="power_shot")
    add("I06-SU01", "shot_up_physical", "Shot Up afecta el componente físico en el nivel y disparo observados.", 214, 3, variant="sin_Shot_Up")
    add("I06-SU02", "shot_up_physical", "Shot Up afecta el componente físico en el nivel y disparo observados.", 214, 3, variant="con_Shot_Up", build_requirement="misma_build_que_I06-SU01_mas_Shot_Up")
    add("I06-SU03", "shot_up_elemental", "Shot Up no modifica el elemento salvo evidencia explícita.", 314, 3, variant="sin_Shot_Up")
    add("I06-SU04", "shot_up_elemental", "Shot Up no modifica el elemento salvo evidencia explícita.", 314, 3, variant="con_Shot_Up", build_requirement="misma_build_que_I06-SU03_mas_Shot_Up")
    add("I06-AU01", "attack_up", "Attack Up modifica Raw efectivo y no el elemento.", 214, 3, variant="sin_Attack_Up")
    add("I06-AU02", "attack_up", "Attack Up modifica Raw efectivo y no el elemento.", 214, 3, variant="con_Attack_Up", build_requirement="misma_build_que_I06-AU01_mas_Attack_Up")
    for coating in ("none", "element1", "element2"):
        add(f"I06-EC-{coating}", "element_coating", "Element Coating modifica solo el componente elemental y tiene multiplicador propio.", 314, 3, variant=coating, coating=coating)
    for coating in ("none", "power1", "power2"):
        add(f"I06-PC-{coating}", "power_coating", "Power Coating modifica solo el componente físico y no el elemento.", 214, 3, variant=coating, coating=coating)
    add("I06-CC01", "coating_compatibility_capacity", "La compatibilidad y capacidad se leen del inventario sin modificar el arma.", 314, 3, variant="inspeccion_inventario", coating="element2", releases=1, attack_kind="inventory_observation")
    add("I06-CC02", "coating_consumption", "El consumo se mide por liberación e impacto antes y después de cada ataque.", 314, 3, variant="secuencia_consumo", coating="element2", releases=10, attack_kind="coating_sequence")
    add("I06-CC03", "coating_exhaustion", "El daño cambia exactamente al agotarse el recubrimiento.", 314, 3, variant="secuencia_hasta_agotamiento", coating="element2", releases=60, attack_kind="coating_sequence")
    return cases


def recipe_rows(sources: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    recipes_by_weapon: dict[int, list[dict[str, str]]] = defaultdict(list)
    for row in sources["recipes"]:
        recipes_by_weapon[int(row["weaponLevelId"])].append(row)
    verified = []
    progression = []
    for index, exception in enumerate(sources["exceptions"], start=1):
        weapon_id = int(exception["weaponLevelId"])
        bow = sources["curveById"][weapon_id]
        related = recipes_by_weapon[weapon_id]
        def materials(source: str, candidate: bool = False) -> list[dict[str, Any]]:
            result = []
            for row in related:
                if row["source"] != source or row["materialNameEn"] in {"", "unknown"}:
                    continue
                if candidate and not row["recordType"].endswith("_candidate"):
                    continue
                if not candidate and row["recordType"] != "recipe_material":
                    continue
                result.append({
                    "operation": row["operation"], "materialId": row["materialId"],
                    "materialNameEn": row["materialNameEn"], "quantity": row["quantity"],
                    "sourceVersion": row["sourceVersion"],
                })
            return result
        def prices(source: str, candidate: bool = False) -> list[dict[str, Any]]:
            result = []
            for row in related:
                if row["source"] != source:
                    continue
                if candidate and not row["recordType"].endswith("_candidate"):
                    continue
                if not candidate and row["recordType"] != "price":
                    continue
                result.append({"price": row["price"], "sourceVersion": row["sourceVersion"]})
            return result
        kiranico = materials("Kiranico MHGU")
        mhxx = materials("Local MHXX v5 reference database", candidate=True)
        kiranico_prices = prices("Kiranico MHGU")
        mhxx_prices = prices("Local MHXX v5 reference database", candidate=True)
        k_keys = {(row["operation"], row["materialNameEn"], row["quantity"]) for row in kiranico}
        m_keys = {(row["operation"], row["materialNameEn"], row["quantity"]) for row in mhxx}
        shared = len(k_keys & m_keys)
        arena_ids = sorted({
            row["arenaId"] for row in related
            if row["recordType"] == "arena_association_candidate" and row["arenaId"] != "unknown"
        })
        hyper = bow["kiranicoHyperReferencePresent"] == "True"
        verified.append({
            "exceptionRank": index,
            "weaponLevelId": weapon_id,
            "branchId": exception["branchId"],
            "weaponNameEs": exception["weaponNameEs"],
            "upgradeLevel": bow["upgradeLevel"],
            "stage": exception["stage"],
            "profile": exception["profile"],
            "canonicalStatsStatus": "corroborated_local_sources_not_runtime",
            "kiranicoUrl": bow["kiranicoUrl"],
            "kiranicoHyperReferencePresent": hyper,
            "kiranicoEvidenceStatus": "candidate_hyper" if hyper else "single_source",
            "mhxxEvidenceStatus": "candidate_mhxx" if mhxx else "unknown",
            "kiranicoMaterialsCandidateJson": canonical(kiranico),
            "mhxxMaterialsCandidateJson": canonical(mhxx),
            "sharedQuantityEqualKeys": shared,
            "kiranicoPriceCandidateJson": canonical(kiranico_prices),
            "mhxxPriceCandidateJson": canonical(mhxx_prices),
            "arenaAssociationCandidateIdsJson": canonical(arena_ids),
            "mhguRecipeStatus": "unknown",
            "overallEvidenceStatus": "candidate_mhxx" if mhxx else "unknown",
            "verifiedMhgu": False,
            "versionRegionConflict": bow["kiranicoConfidence"],
            "manualBlacksmithEvidencePath": "",
            "conclusion": "ninguna_receta_MHGU_verificada",
        })
        status_row = next((row for row in related if row["recordType"] == "weapon_level_status"), {})
        progression.append({
            "exceptionRank": index,
            "weaponLevelId": weapon_id,
            "branchId": exception["branchId"],
            "weaponNameEs": exception["weaponNameEs"],
            "upgradeLevel": bow["upgradeLevel"],
            "isFinalUpgrade": bow["isFinalUpgrade"],
            "predecessorWeaponLevelId": bow["predecessorWeaponLevelId"],
            "rarity": bow["rarity"],
            "stageProxy": bow["stageProxy"],
            "stageEvidence": bow["stageEvidence"],
            "raw": bow["raw"],
            "element": bow["element"],
            "elementValue": bow["elementValue"],
            "affinity": bow["affinity"],
            "branchSlug": bow["branchSlug"],
            "kiranicoUrl": bow["kiranicoUrl"],
            "recipeStatus": "unknown",
            "unlockRequirement": status_row.get("unlockRequirement", "unknown"),
            "unlockRangeOrMission": status_row.get("unlockRangeOrMission", "unknown"),
            "requiredRank": "unknown",
            "reachableDuringProgression": "unknown",
            "runtimeVersionRegion": "",
            "blacksmithCapturePath": "",
            "materialsObservedJson": "",
            "improvementObserved": "",
            "verificationStatus": "unknown",
            "conclusion": "no_afirmar_fabricabilidad_sin_evidencia_MHGU",
        })
    return verified, progression


def exposure_rows(sources: dict[str, Any]) -> list[dict[str, Any]]:
    favorable: dict[int, dict[str, Any]] = defaultdict(lambda: {
        "favorableAPairs": 0, "favorableBCPairs": 0, "favorableBCZoneIds": set(),
    })
    for zone in sources["hitzones"]:
        if zone["nombre_resuelto"] != "1" or zone["es_slot_interno"] != "0":
            continue
        if int(zone["disparo"]) < 45:
            continue
        pair_count = sum(
            int(zone[column]) >= 15
            for column in ("fuego", "agua", "hielo", "trueno", "dragon")
        )
        if not pair_count:
            continue
        monster_id = int(zone["id_monstruo"])
        if zone["estado_tabla"] == "A":
            favorable[monster_id]["favorableAPairs"] += pair_count
        elif zone["estado_tabla"] in {"B", "C"}:
            favorable[monster_id]["favorableBCPairs"] += pair_count
            favorable[monster_id]["favorableBCZoneIds"].add(int(zone["id_hitzona"]))
    rows = []
    for source in sources["exposure"]:
        monster_id = int(source["monsterId"])
        counts = favorable[monster_id]
        eligible = source["i05Split"] in {"calibration", "validation"}
        unexposed = source["historicalExposureStatus"] == "unexposed"
        new_candidate = eligible and unexposed and counts["favorableBCPairs"] > 0
        priority = monster_id in {72, 105}
        rows.append({
            "monsterId": monster_id,
            "monster": source["monster"],
            "i04Eligible": eligible,
            "i05Split": source["i05Split"],
            "historicalExposureStatus": source["historicalExposureStatus"],
            "historicalExposureRows": source["i03ExposureRows"],
            "usedInI05FavorableValidation": monster_id == 67,
            "canonicalFavorableAPairs": counts["favorableAPairs"],
            "canonicalFavorableBCPairs": counts["favorableBCPairs"],
            "favorableBCZoneIdsJson": canonical(sorted(counts["favorableBCZoneIds"])),
            "newUnexposedFavorableCandidate": new_candidate,
            "predeclaredPriorityCandidate": priority,
            "prospectiveStatus": "predeclared_pending_gates" if priority else ("candidate_not_selected" if new_candidate else "not_candidate"),
            "independentValidationExecuted": False,
            "notes": "Estados B/C requieren condicion exacta y no fueron usados por el filtro A de I05.",
        })
    return rows


def predeclaration(sources: dict[str, Any], exposure: list[dict[str, Any]]) -> dict[str, Any]:
    parameters = I05 / "PARAMETROS_ETAPA_FAMILIA.json"
    candidates = []
    for monster_id, hitzone_id, element, element_column in (
        (72, 338, "Dragon", "dragon"),
        (105, 785, "Agua", "agua"),
    ):
        zone = sources["zoneById"][hitzone_id]
        value = int(zone[element_column])
        band = weakness_band(value)
        low, high = TARGETS[band]
        candidates.append({
            "monsterId": monster_id,
            "monster": next(row["monster"] for row in exposure if int(row["monsterId"]) == monster_id),
            "i05Split": next(row["i05Split"] for row in exposure if int(row["monsterId"]) == monster_id),
            "historicallyExposed": False,
            "state": zone["estado_tabla"],
            "condition": zone["condicion_estado_es"],
            "hitzoneId": hitzone_id,
            "part": zone["nombre_parte_es"],
            "shotHitzone": int(zone["disparo"]),
            "element": element,
            "elementHitzone": value,
            "weaknessBand": band,
            "targetAdvantagePct": [low, high],
        })
    document = {
        "schemaVersion": 1,
        "status": "predeclared_not_executed",
        "declarationDate": "2026-11-28",
        "purpose": "validacion_prospectiva_favorable_no_expuesta_sin_ajustar_parametros",
        "frozenParameters": {
            "path": "analysis/v03-audit/iteration-05/PARAMETROS_ETAPA_FAMILIA.json",
            "sha256": sha256(parameters),
            "approvalStatus": "not_approved_no_implementation",
        },
        "frozenModel": {
            "path": "analysis/v03-audit/iteration-05/scripts/damage_model_v5.py",
            "sha256": sha256(I05 / "scripts" / "damage_model_v5.py"),
        },
        "admissionRule": {
            "states": ["B"],
            "requiresResolvedVisibleHitzone": True,
            "minimumShotHitzone": 45,
            "minimumElementHitzone": 15,
            "requiresEquivalentBuildVector": True,
            "requiresRuntimeMechanicsConfirmed": True,
            "requiresVerifiedMhguRecipeAndUnlock": True,
        },
        "candidates": candidates,
        "primaryOutcomes": [
            "elemental_minus_raw_total_damage_pct_fixed_sequence",
            "physical_component_absolute_and_percent_error",
            "elemental_component_absolute_and_percent_error",
            "wins_losses_p10_minimum_maximum",
            "impact_distribution_and_invalid_repetitions",
        ],
        "executionRule": {
            "pilotSequencesPerCondition": 3,
            "sequenceLengthReleases": 60,
            "finalRepetitions": "predeclared_after_pilot_before_final_observation",
            "evaluationCountAllowed": 1,
            "parameterTuningAllowed": False,
            "ifGateFails": "do_not_evaluate",
            "ifMismatch": "record_once_then_new_versioned_protocol_required",
        },
        "currentValidationStatus": "no_independent_favorable_result_executed",
        "prospectiveCandidateStatus": "available_pending_runtime_build_and_progression_gates",
    }
    document["planSha256"] = canonical_hash(document)
    return document


OBSERVATION_FIELDS = [
    "observationId", "testId", "observationGranularity", "repetition", "releaseIndex",
    "impactIndex", "impactCount", "releasesRepresented", "observedAtUtc", "recompVersion",
    "recompBuildHash", "platform", "region", "gameUnmodified", "bowLevelId", "bowName",
    "branchId", "upgradeLevel", "displayedRaw", "displayedElement", "affinity", "buildId",
    "armorIdsJson", "charmId", "jewelsJson", "activeSkillsJson", "skillsVerified", "monsterId",
    "monster", "hitzoneId", "part", "monsterState", "charge", "shotType", "shotLevel",
    "powerShot", "coating", "coatingCapacityBefore", "distance", "attackKind", "predictionId",
    "predictionSource", "predictionConfigSha256", "predictedPhysical", "predictedElemental",
    "predictedTotal", "observedPhysical", "observedElemental", "observedTotal", "evidencePath",
    "observationStatus", "notes",
]

CASE_FIELDS = [
    "testId", "mechanic", "variant", "hypothesis", "controlVariable", "recompVersion",
    "recompBuildHash", "platform", "region", "gameUnmodified", "runtimeIdentityStatus",
    "bowLevelId", "bowNameEs", "branchId", "upgradeLevel", "displayedRaw", "displayedElement",
    "element", "affinity", "buildId", "buildRequirement", "armorIdsJson", "charmId", "jewelsJson",
    "activeSkillsJson", "skillsVerified", "monsterId", "monster", "hitzoneId", "part",
    "shotHitzone", "elementHitzone", "monsterState", "monsterCondition", "charge",
    "shotTypeStored", "shotLevelStored", "c3Type", "c4TypeStored", "c4RetypeHypothesis",
    "powerShot", "coating", "coatingCapacityBefore", "distanceControl", "distance", "attackKind",
    "releasesPerTest", "repetitionsPlanned", "impactsExpectedPerRelease",
    "modelMotionValuesAssumedJson", "motionValueEvidenceStatus", "predictionPhysical",
    "predictionElemental", "predictionTotal", "predictionSource", "predictionConfigSha256",
    "observedPhysical", "observedElemental", "observedTotal", "evidencePath", "status",
    "conclusion", "notes",
]

RESULT_FIELDS = [
    "testId", "mechanic", "variant", "recompVersion", "bowLevelId", "buildId", "activeSkillsJson",
    "monsterId", "hitzoneId", "charge", "shotType", "shotLevel", "coating", "repetitionsPlanned",
    "repetitionsExecuted", "impactsObserved", "predictedPhysical", "predictedElemental",
    "predictedTotal", "observedPhysical", "observedElemental", "observedTotal",
    "absoluteDifference", "percentDifference", "physicalError", "elementalError", "evidencePath",
    "status", "conclusion",
]

MATRIX_FIELDS = [
    "pairId", "stage", "profile", "elementalWeaponLevelId", "rawWeaponLevelId", "monsterId",
    "hitzoneId", "elementalBuildId", "rawBuildId", "elementalActiveSkillsJson",
    "rawActiveSkillsJson", "elementalVectorSha256", "rawVectorSha256", "sameJewelSlotSpend",
    "elementalSkillsFulfilled", "rawSkillsFulfilled", "equivalentRoleCountI05", "roleCountI05",
    "fullVectorEquivalent", "vectorDifferenceJson", "equivalenceStatusI06", "agreedTargetVectorJson",
    "legalTargetVectorAvailable", "searchStatus", "noEquivalentBuildAvailableClaimed",
    "optimizerLimitsJson", "talismanUsedI05", "conclusion",
]

COMPARISON_FIELDS = [
    "pairId", "comparisonType", "stage", "profile", "elementalWeaponLevelId", "rawWeaponLevelId",
    "elementalWeaponNameEs", "rawWeaponNameEs", "elementalC3Type", "rawC3Type", "elementalC3Level",
    "rawC3Level", "sameC3Type", "sameC3Level", "monsterId", "hitzoneId", "equivalenceStatusI05",
    "fullVectorEquivalentI05", "commonBuildId", "commonArmorIdsJson", "commonCharmId",
    "commonJewelsJson", "commonActiveSkillsJson", "commonBuildLegalBoth", "sameBuffs",
    "sameDistance", "sameImpactCount", "shotLevelControl", "agreedTargetVectorJson",
    "elementalCandidateVectorJson", "rawCandidateVectorJson", "elementalVectorSha256",
    "rawVectorSha256", "exactVectorEquivalent", "optimizerSearchStatus", "optimalityProven",
    "noEquivalentBuildAvailable", "elementalBuildId", "rawBuildId", "elementalActiveSkillsJson",
    "rawActiveSkillsJson", "buildOptimizationStatus", "i05FixedElementVsRawPct",
    "i05RouteElementVsRawPct", "i05RouteUsable", "coating", "attribution", "status",
    "observedElementalTotal", "observedRawTotal", "elementVsRawPct", "evidencePath", "conclusion",
]

RECIPE_FIELDS = [
    "exceptionRank", "weaponLevelId", "branchId", "weaponNameEs", "upgradeLevel", "stage", "profile",
    "canonicalStatsStatus", "kiranicoUrl", "kiranicoHyperReferencePresent", "kiranicoEvidenceStatus",
    "mhxxEvidenceStatus", "kiranicoMaterialsCandidateJson", "mhxxMaterialsCandidateJson",
    "sharedQuantityEqualKeys", "kiranicoPriceCandidateJson", "mhxxPriceCandidateJson",
    "arenaAssociationCandidateIdsJson", "mhguRecipeStatus", "overallEvidenceStatus", "verifiedMhgu",
    "versionRegionConflict", "manualBlacksmithEvidencePath", "conclusion",
]

PROGRESSION_FIELDS = [
    "exceptionRank", "weaponLevelId", "branchId", "weaponNameEs", "upgradeLevel", "isFinalUpgrade",
    "predecessorWeaponLevelId", "rarity", "stageProxy", "stageEvidence", "raw", "element",
    "elementValue", "affinity", "branchSlug", "kiranicoUrl", "recipeStatus", "unlockRequirement",
    "unlockRangeOrMission", "requiredRank", "reachableDuringProgression", "runtimeVersionRegion",
    "blacksmithCapturePath", "materialsObservedJson", "improvementObserved", "verificationStatus",
    "conclusion",
]

EXPOSURE_FIELDS = [
    "monsterId", "monster", "i04Eligible", "i05Split", "historicalExposureStatus",
    "historicalExposureRows", "usedInI05FavorableValidation", "canonicalFavorableAPairs",
    "canonicalFavorableBCPairs", "favorableBCZoneIdsJson", "newUnexposedFavorableCandidate",
    "predeclaredPriorityCandidate", "prospectiveStatus", "independentValidationExecuted", "notes",
]

CALIBRATION_FIELDS = [
    "component", "modelVersion", "plannedTestIds", "executedTestIds", "observationCount",
    "absoluteErrorMAE", "percentErrorMAPE", "meanSignedError", "matchCount", "mismatchCount",
    "inconclusiveCount", "status", "conclusion",
]


def protocol_doc(cases: list[dict[str, Any]]) -> str:
    counts = Counter(row["mechanic"] for row in cases)
    return f"""# Protocolo de validación en MHGU Recomp — Iteración 06

Fecha: 2026-11-28.
Estado: **procedimiento preparado; ninguna prueba ejecutada**. No confirma mecánicas ni autoriza cambios.

## 1. Objeto y límites

Este protocolo amplía `iteration-05/PROTOCOLO_RECOMP.md`. Su finalidad es medir el comportamiento del juego sin modificar Recomp, el juego ni las armas. No implementa el balance, no aprueba I05 y no cambia bandas, Raw, elemento, afinidad, motion values, cargas, C4, recubrimientos, habilidades ni hitzones.

No se ha ejecutado ninguna prueba desde este entorno. Todos los casos quedan en `not_tested`. Una predicción del simulador no es una observación de Recomp.

## 2. Preparación obligatoria

1. Registrar versión exacta de MHGU, build de Recomp, plataforma, región y que el juego está sin modificar.
2. Verificar en la herrería la identidad y disponibilidad del arco candidato; el ID canónico no prueba acceso en la partida del usuario.
3. Elegir una build controlada y registrar piezas, amuleto, joyas, habilidades activas y niveles. Una build vacía es legal, pero debe declararse como tal.
4. Fijar monstruo, estado, hitzone, distancia, carga, tipo, nivel, recubrimiento y secuencia.
5. Calcular y sellar la predicción antes de observar el resultado: modelo, configuración, hash y componentes.
6. Preparar captura de pantalla o vídeo y un método para contar impactos, críticos, rebotes y fallos.
7. No cambiar una variable entre la línea base y su tratamiento.

## 3. Registro y granularidad

`REGISTRO_OBSERVACIONES_RECOMP.csv` admite una fila por impacto, por grupo homogéneo de impactos o por secuencia. `impactCount` y `releasesRepresented` deben describir exactamente los daños observados y predichos de esa fila. No es necesario cientos de golpes: las pruebas de redondeo usan 20 impactos y las comparaciones de habilidades se repiten solo hasta observar suficientes críticos y no críticos.

Cada repetición conserva captura, versión, build, condiciones y daño por componente. Si el juego no permite separar físico y elemental, se registra el total y se marca el componente como no observable; no se estima como observado.

## 4. Batería preparada

| Mecánica | Casos preparados | Qué aíslan |
|---|---:|---|
| Raw, distancia, hitzone, afinidad, Critical Boost, redondeo | {counts['raw_true_and_distance'] + counts['shot_hitzone'] + counts['positive_affinity'] + counts['zero_affinity'] + counts['negative_affinity'] + counts['critical_boost'] + counts['rounding_and_truncation']} | Factor físico, críticos y truncamiento |
| Elemento, conversión, hitzone, afinidad, Critical Element, Element Attack, redondeo | {counts['element_display_and_conversion'] + counts['element_hitzone'] + counts['critical_element'] + counts['element_attack'] + counts['element_rounding_and_truncation']} | Componente elemental sin asumir bandas v0.3 |
| C1–C4 Rapid/Spread/Pierce y Heavy | {counts['charge_type_level_impacts'] + counts['heavy_bow']} | Tipo, nivel, impactos, daño por impacto y total |
| Retipificación C4 | {counts['c4_retype']} | Si C4 adopta C3 conservando nivel C4 |
| Power Shot, Shot Up y Attack Up | {counts['power_shot_physical'] + counts['power_shot_elemental'] + counts['shot_up_physical'] + counts['shot_up_elemental'] + counts['attack_up']} | Separación física/elemental |
| Recubrimientos | {counts['element_coating'] + counts['power_coating'] + counts['coating_compatibility_capacity'] + counts['coating_consumption'] + counts['coating_exhaustion']} | Compatibilidad, capacidad, consumo, agotamiento y componentes |

Los motion values incluidos en los casos son **supuestos del modelo**, no valores confirmados. Deben sustituirse por evidencia observada solo en una decisión futura registrada.

## 5. Pruebas físicas

- `I06-R01/R02`: mismo arco y ataque dentro/fuera de distancia crítica.
- `I06-R03/R04`: mismo arco y ataque contra dos hitzones físicas distintas.
- `I06-R05/R06/R07`: afinidad positiva, cero y negativa; normalizar por Raw mostrado y contar críticos.
- `I06-R08/R09`: mismos golpes con y sin Critical Boost; separar críticos de no críticos.
- `I06-R10`: impactos nominalmente idénticos para inferir redondeo y truncamiento.

No combinar distancia, afinidad y hitzone en una misma comparación causal.

## 6. Pruebas elementales

- `I06-E01–E04`: cubrir elemento mostrado ≤20, 21–30, 31–40 y >40. No asumir la conversión v0.3.
- `I06-E05/E06`: medir el componente elemental en dos hitzones; la diferencia física se registra, no se atribuye al elemento.
- `I06-E07/E08`: Critical Element con suficientes críticos elementales.
- `I06-E09/E10`: Element Attack frente a la misma build sin la habilidad.
- `I06-E11`: impactos idénticos para redondeo/truncamiento elemental.

Una banda v0.3 solo puede marcarse `hypothesis_supported` si varias repeticiones la respaldan. No se cambia durante I06.

## 7. Cargas y C4

Medir C1, C2, C3 y C4 en las tres familias y Heavy. Registrar tipo y nivel mostrados, número de impactos, daño de cada impacto y total. Para C4:

1. Medir C3 y C4 sin modificar el arma.
2. Comparar el tipo observado de C4 con su tipo almacenado y con C3.
3. Si C4 se comporta como C3, comprobar que conserva el nivel numérico de C4.
4. No aplicar `retypeC4` como mecánica confirmada hasta completar `I06-C4A/C4B`.

## 8. Habilidades y recubrimientos

Power Shot físico y elemental se prueban por separado. Shot Up, Critical Boost, Critical Element, Attack Up y Element Attack requieren builds que difieran solo en la habilidad investigada.

Para recubrimientos registrar compatibilidad, capacidad inicial, consumo por liberación e impacto, daño activo y primer impacto sin recubrimiento. Las capacidades 20 y multiplicadores ×1,35/×1,50 de I05 siguen siendo hipótesis.

## 9. Estados permitidos

| Estado | Uso |
|---|---|
| `confirmed_runtime` | Reproducido en Recomp con variables controladas y evidencia suficiente |
| `partially_confirmed` | Una parte queda demostrada y otra sigue sin resolver |
| `hypothesis_supported` | Compatible con observaciones, pero no prueba la mecánica completa |
| `hypothesis_rejected` | Contradice la hipótesis de forma reproducible |
| `inconclusive` | Faltan controles, componentes o repeticiones |
| `not_tested` | Solo existe procedimiento; no se ejecutó |

Nunca usar `confirmed_runtime` para una prueba preparada, una simulación o una única captura ambigua.

## 10. Criterio de salida

Una mecánica queda confirmada solo con identidad, build, versión, monstruo, zona, secuencia, repeticiones y evidencia registradas. El error del modelo se descompone por componente solo cuando físico y elemental son observables. Cualquier ajuste posterior exige una decisión explícita, una versión nueva del modelo y una validación nueva; el importador nunca modifica parámetros.
"""


def ingestion_doc() -> str:
    return """# Ingesta de observaciones manuales — Iteración 06

## 1. Qué hace

El script `scripts/import_observations_i06.py` valida filas manuales, compara predicción y observación, y produce errores por componente, carga, arma y recubrimiento. No carga ni modifica el modelo, no cambia parámetros y no sobrescribe entregables publicados.

## 2. Flujo

1. Copiar `REGISTRO_OBSERVACIONES_RECOMP.csv` a una carpeta de trabajo del usuario.
2. Rellenar una fila por impacto, grupo homogéneo de impactos o secuencia completa.
3. Usar `impactCount` y `releasesRepresented` para indicar exactamente qué daño agregado contiene la fila.
4. Registrar la predicción sellada y su hash antes de introducir el resultado observado.
5. Ejecutar:

```bash
python analysis/v03-audit/iteration-06/scripts/import_observaciones_i06.py --input ruta/al/registro.csv --output-dir analysis/v03-audit/iteration-06/results/ingesta_001
```

El directorio de salida debe estar vacío o no existir. El script no lo sobrescribe.

## 3. Campos obligatorios

- Identidad: `observationId`, `testId`, `repetition`, `observationGranularity`.
- Versión: `recompVersion`, `recompBuildHash`, `platform`, `region`, `gameUnmodified=true`.
- Arco: `bowLevelId`, `bowName`, `branchId`, `upgradeLevel`, Raw, elemento y afinidad mostrados.
- Build: `buildId`, `armorIdsJson`, `jewelsJson`, `activeSkillsJson`, `skillsVerified=true`.
- Objetivo: `monsterId`, `monster`, `hitzoneId`, `part`, `monsterState`.
- Ataque: `charge`, `shotType`, `shotLevel`, `coating`, `impactCount`, `releasesRepresented`.
- Predicción: `predictionId`, `predictionSource`, `predictionConfigSha256`, total predicho.
- Observación: total observado y `evidencePath` existente.
- Estado: `observationStatus=valid` para filas que entran en el cálculo.

Los JSON deben ser listas/objetos válidos. Una build sin habilidades se representa con `activeSkillsJson=[]`; no se deja vacío si `skillsVerified=true`.

## 4. Componentes y diferencias

Si ambos componentes están disponibles, se calculan error absoluto y porcentual para físico, elemental y total. Si faltan, el total se compara y el componente queda `component_unavailable`; no se inventa.

- Diferencia absoluta: `observado − predicho`.
- Diferencia porcentual: `(observado − predicho) / predicho × 100`; es `null` si la predicción es cero.
- Coincidencia: `match_within_tolerance`, `mismatch` o `prediction_zero`.
- Tolerancias por defecto: 1 punto de daño absoluto o 1% relativo; configurables con `--absolute-tolerance` y `--relative-tolerance`.

Una fila es inválida si faltan campos, los JSON no parsean, los daños son negativos/no finitos, los componentes no suman al total dentro de tolerancia, el hash de predicción no es SHA-256 o no existe la evidencia. Las filas inválidas se conservan en la salida con motivos; no se eliminan silenciosamente.

## 5. Salidas

- `OBSERVACIONES_VALIDADAS.csv`: una fila por observación con diferencias y estados.
- `RESUMEN_ERRORES.csv`: métricas globales.
- `ERROR_POR_COMPONENTE.csv`, `ERROR_POR_CARGA.csv`, `ERROR_POR_ARMA.csv`, `ERROR_POR_RECUBRIMIENTO.csv`: recuentos y errores agregados.
- `RESUMEN_INGESTA.json`: configuración, hashes, válidos/inválidos y estado general.

## 6. Decisión humana

El resultado de la ingesta es evidencia para una decisión, no una actualización automática. Toda hipótesis modificada debe registrarse con fecha, responsable, motivo, hash anterior/nuevo y consecuencia sobre la predeclaración. Si se ajustan parámetros, esos datos pasan a calibración y no pueden reutilizarse como validación independiente.
"""


def validation_doc(matrix: list[dict[str, Any]], recipes: list[dict[str, Any]], exposure: list[dict[str, Any]], cases: list[dict[str, Any]]) -> str:
    exact = sum(bool(row["fullVectorEquivalent"]) for row in matrix)
    verified = sum(bool(row["verifiedMhgu"]) for row in recipes)
    new_candidates = [row for row in exposure if row["newUnexposedFavorableCandidate"]]
    priority = [row for row in exposure if row["predeclaredPriorityCandidate"]]
    return f"""# Validación de resultados — Iteración 06

Fecha: 2026-11-28.
Estado: preparación completada; **ninguna prueba de Recomp ejecutada**.

## Respuestas al cierre de Iteración 06

1. **¿Qué mecanismos se han confirmado dentro de Recomp?** Ninguno. Hay {len(cases)} casos preparados, todos `not_tested`.
2. **¿Cuáles siguen siendo hipótesis?** Fórmula física y elemental, bandas de conversión, afinidad crítica, Critical Boost/Element, distancia, hitzones, redondeo, motion values, C1–C4, retipificación C4, Power Shot, Shot Up, Attack Up, Element Attack y recubrimientos.
3. **¿Qué parte del error procede de la fórmula física?** No estimable: no hay observaciones Runtime. Los casos `I06-R*` la aislarán cuando se ejecuten.
4. **¿Qué parte procede de la fórmula elemental?** No estimable: no hay observaciones Runtime. Los casos `I06-E*` la aislarán.
5. **¿Qué parte procede de cargas y motion values?** No estimable: los valores de los casos son supuestos del modelo, no mediciones.
6. **¿Qué parte procede de recubrimientos?** No estimable: capacidad 20 y ×1,35/×1,50 siguen sin aprobar.
7. **¿Cuántas comparaciones Raw/elemental son exactamente equivalentes?** **{exact} de {len(matrix)}** usando el vector completo de habilidades activadas. Las 29 parejas I05 siguen siendo no equivalentes.
8. **¿Qué comparaciones solo representan builds prácticas distintas?** Las {len(matrix)} filas de `COMPARACIONES_BUILDS_PRACTICAS_I06.csv`; su diferencia no se atribuye solo al arma.
9. **¿Qué recetas MHGU se han verificado?** **{verified}**. Las 20 excepciones conservan recetas y desbloqueos como desconocidos para MHGU.
10. **¿Qué armas son realmente alcanzables durante la progresión?** No se puede determinar todavía. Rareza y fuentes externas no prueban fabricabilidad, desbloqueo ni rango real.
11. **¿Existe un nuevo conjunto de matchups favorables no expuestos?** Sí como **candidato prospectivo**, no como validación ejecutada: {len(new_candidates)} monstruos inéditos tienen evidencia favorable B/C; se predeclaran 72 Rathalos Maldito y 105 Gravios. Están bloqueados hasta mecánicas, builds equivalentes y progresión verificada.
12. **¿Qué falta antes de una nueva calibración?** Ejecutar la batería Recomp, separar errores por componente, obtener builds de vector idéntico, verificar recetas/desbloqueos y completar una validación prospectiva una sola vez.

## Predeclaración prospectiva

`PREDECLARACION_VALIDACION_I06.json` sella los monstruos 72 y 105, la hitzone 338 (Dragon 25, banda clara) y la hitzone 785 (Agua 45, banda muy alta), los resultados primarios y los parámetros I05 congelados. No se ha evaluado ninguna de esas matchups.

El estado actual es `no_independent_favorable_result_executed`, no un holdout inédito ya validado. Si se ejecuta después de ajustar parámetros, deja de ser validación independiente.

## Dictamen

I06 ha convertido las hipótesis en un plan ejecutable y ha auditado la base numérica, pero **no ha calibrado el modelo contra Recomp**. La implementación del rebalance permanece bloqueada.
"""


def limitations_doc() -> str:
    return """# Limitaciones y bloqueos — Iteración 06

## Bloqueos de evidencia

| Bloqueo | Estado | Consecuencia |
|---|---|---|
| Mecánicas Recomp | `not_tested` | No se puede atribuir error a física, elemento, cargas o recubrimientos |
| Versión/región de Recomp | Desconocida | Ningún resultado sería comparable entre ejecuciones |
| Builds equivalentes | 0/29 | Las comparaciones guardadas no aíslan el arco |
| Búsqueda de builds | No ejecutada en I06 | No se puede afirmar `no_equivalent_build_available` |
| Optimizador | Heurístico 300/4/16 | No se puede afirmar optimalidad |
| Talismán | I05 lo omite | Las builds prácticas están limitadas |
| Ranuras | `slotsDelta/slotsOverride` no reoptimizan | No son palanca válida durante I06 |
| Recetas MHGU | 0 verificadas | Fabricabilidad y progresión real son desconocidas |
| Rareza | Proxy de etapa | No equivale a desbloqueo o rango |
| Validación favorable | Solo prospectiva | No existe resultado independiente ejecutado |
| Componentes no observables | Posible en Recomp | El error por componente puede quedar `component_unavailable` |

## Límites de los datos

- Las 172 referencias Hyper pendientes no se promueven a MHGU.
- MHXX y Kiranico corroboran candidatos, no recetas MHGU verificadas.
- Los estados B/C tienen condiciones que deben reproducirse; no son zonas A equivalentes.
- Los motion values de las plantillas proceden del modelo y no son evidencia.
- Las 29 parejas de progresión no se reconstruyeron ni recalibraron.
- Los checkpoints y resultados I05 no se modificaron.

## Decisiones que siguen prohibidas

No implementar el mod, no aprobar I05, no cambiar bandas/estadísticas/motion values/cargas/C4/recubrimientos/habilidades/hitzones y no modificar juego o Recomp. No hacer commit, push, merge ni PR sin autorización.
"""


def recommendation_doc() -> str:
    return """# Recomendación final — Iteración 06

## Decisión

**No aprobar ni implementar el rebalance.** I06 no contiene mediciones Recomp y conserva 0 comparaciones exactamente equivalentes y 0 recetas MHGU verificadas.

## Qué se ha conseguido

- Auditoría numérica I05 conforme: 29 parejas no equivalentes, 60 celdas, 128 resultados principales, 20 excepciones y 927 sensibilidades.
- Batería Recomp concreta con estados `not_tested` y separación física/elemental.
- Tres escenarios de comparación separados: arma aislada, builds equivalentes y builds prácticas.
- Verificación de equivalencia por vector completo de habilidades, no por ranuras ni siete roles parciales.
- Plantillas de recetas/progresión para las 20 excepciones, sin inventar materiales ni desbloqueos.
- Predeclaración prospectiva para Rathalos Maldito (72) y Gravios (105).
- Importador de observaciones con validación y errores por componente/carga/arco/recubrimiento, sin escritura automática del modelo.

## Siguiente decisión necesaria

Ejecutar primero un piloto pequeño de `I06-R01/R02`, `I06-E05/E06`, `I06-C4A/C4B`, `I06-PS03/PS04` y `I06-EC-none/EC-element2`. Solo con resultados reproducibles se podrá descomponer el error del modelo. Después deben construirse builds de vector idéntico y verificarse recetas/desbloqueos; solo entonces procede una evaluación prospectiva una única vez.
"""


def continuity_doc() -> str:
    return """# Continuidad de ejecución — Iteración 06

## Estado de entrada

- Rama: `iteration-06-recomp-validation`.
- Base: `iteration-05-stage-family` en `a0fdecdbea559d870cfb05a7d75cd7935fce66a7`.
- I05 permanece intacto.
- No se ha ejecutado ninguna prueba manual ni calibración I06.
- No se ha hecho commit, push, merge ni PR de I06.

## Orden recomendado

1. **Piloto Recomp:** ejecutar Raw/distancia, hitzone elemental, C4 y Power Shot elemental. Registrar versión, build y evidencia.
2. **Ingesta:** importar el piloto y revisar `RESUMEN_ERRORES.csv` y `ERROR_POR_COMPONENTE.csv`.
3. **Mecánicas:** completar solo los casos necesarios para explicar las desviaciones; no calibrar con la validación prospectiva.
4. **Builds:** buscar un vector objetivo común para cada pareja. Si no existe tras una búsqueda documentada, registrar `no_equivalent_build_available`; no usar ranuras como atajo.
5. **Progresión:** herrero de Recomp para las 20 excepciones; adjuntar captura, materiales y desbloqueo. Mantener `unknown` sin evidencia.
6. **Predeclaración:** verificar los gates de 72/105. Si se cumplen, evaluar una sola vez con parámetros congelados.
7. **Decisión:** actualizar hipótesis solo con registro explícito y nueva versión; no sobrescribir I05.

## Comandos de verificación

```bash
python analysis/v03-audit/iteration-06/scripts/audit_iteration_05_i06.py --check
python analysis/v03-audit/iteration-06/scripts/generate_i06_templates.py --check
python -m unittest discover -s analysis/v03-audit/iteration-06/tests -v
```

## Condición para una Iteración 07

No abrir otra ronda de balance hasta que exista error por componente explicado, builds equivalentes demostradas y progresión MHGU verificada. La validación 72/105 no puede reutilizarse para ajustar los mismos parámetros.
"""


def generate() -> dict[str, str]:
    sources = build_sources()
    matrix = build_equivalence_rows(sources)
    isolated, equivalent, practical = comparison_rows(sources, matrix)
    cases = test_cases(sources)
    results = [{
        "testId": row["testId"], "mechanic": row["mechanic"], "variant": row["variant"],
        "recompVersion": "", "bowLevelId": row["bowLevelId"], "buildId": "",
        "activeSkillsJson": "", "monsterId": row["monsterId"], "hitzoneId": row["hitzoneId"],
        "charge": row["charge"], "shotType": row["shotTypeStored"],
        "shotLevel": row["shotLevelStored"], "coating": row["coating"],
        "repetitionsPlanned": row["repetitionsPlanned"], "repetitionsExecuted": 0,
        "impactsObserved": 0, "status": "not_tested",
        "conclusion": "procedimiento_preparado_no_ejecutado",
    } for row in cases]
    recipes, progression = recipe_rows(sources)
    exposure = exposure_rows(sources)
    declaration = predeclaration(sources, exposure)
    calibration = [{
        "component": component,
        "modelVersion": "damage_model_v5",
        "plannedTestIds": planned,
        "executedTestIds": "",
        "observationCount": 0,
        "status": "not_tested",
        "conclusion": "sin_observaciones_runtime_no_se_calibra",
    } for component, planned in (
        ("physical_formula", "I06-R*"),
        ("elemental_formula", "I06-E*"),
        ("charge_motion_values", "I06-C*;I06-S*;I06-P*;I06-H*"),
        ("power_shot_and_skills", "I06-PS*;I06-SU*;I06-AU*"),
        ("coatings", "I06-EC*;I06-PC*;I06-CC*"),
    )]
    outputs = {
        "CASOS_PRUEBA_RECOMP_I06.csv": csv_text(cases, CASE_FIELDS),
        "REGISTRO_OBSERVACIONES_RECOMP.csv": csv_text([], OBSERVATION_FIELDS),
        "RESULTADOS_PRUEBAS_RECOMP_I06.csv": csv_text(results, RESULT_FIELDS),
        "MATRIZ_EQUIVALENCIA_BUILDS_I06.csv": csv_text(matrix, MATRIX_FIELDS),
        "COMPARACIONES_ARMA_AISLADA_I06.csv": csv_text(isolated, COMPARISON_FIELDS),
        "COMPARACIONES_BUILDS_EQUIVALENTES_I06.csv": csv_text(equivalent, COMPARISON_FIELDS),
        "COMPARACIONES_BUILDS_PRACTICAS_I06.csv": csv_text(practical, COMPARISON_FIELDS),
        "RECETAS_VERIFICADAS_I06.csv": csv_text(recipes, RECIPE_FIELDS),
        "PROGRESION_FABRICACION_I06.csv": csv_text(progression, PROGRESSION_FIELDS),
        "EXPOSICION_MONSTRUOS_I06.csv": csv_text(exposure, EXPOSURE_FIELDS),
        "RESULTADOS_CALIBRACION_MODELO_I06.csv": csv_text(calibration, CALIBRATION_FIELDS),
        "PROTOCOLO_RECOMP_I06.md": protocol_doc(cases),
        "INGESTA_OBSERVACIONES_I06.md": ingestion_doc(),
        "VALIDACION_RESULTADOS_I06.md": validation_doc(matrix, recipes, exposure, cases),
        "LIMITACIONES_Y_BLOQUEOS_I06.md": limitations_doc(),
        "RECOMENDACION_FINAL.md": recommendation_doc(),
        "CONTINUIDAD_EJECUCION.md": continuity_doc(),
        "PREDECLARACION_VALIDACION_I06.json": json.dumps(declaration, ensure_ascii=False, indent=2) + "\n",
    }
    for row in recipes:
        if row["overallEvidenceStatus"] not in RECIPE_STATES:
            raise ValueError(row["overallEvidenceStatus"])
    for row in cases + results:
        if row["status"] != "not_tested":
            raise ValueError("Una prueba preparada no puede aparecer ejecutada.")
    return outputs


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    outputs = generate()
    if args.write:
        for name, content in outputs.items():
            (ROOT / name).write_text(content, encoding="utf-8", newline="\n")
        print(f"Escritos {len(outputs)} artefactos I06.")
    elif args.check:
        mismatches = [name for name, content in outputs.items()
                      if not (ROOT / name).is_file() or (ROOT / name).read_text(encoding="utf-8") != content]
        if mismatches:
            raise SystemExit("Artefactos no reproducibles: " + ", ".join(mismatches))
        print(f"Reproducibles {len(outputs)} artefactos I06.")
    else:
        for name in outputs:
            print(name)


if __name__ == "__main__":
    main()
