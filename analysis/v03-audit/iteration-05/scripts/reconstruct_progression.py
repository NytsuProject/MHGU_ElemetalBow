from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sqlite3
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = Path("C:/Users/Mariana/Documents/SIMULADORELEMENTAL/DB/mhgu_elemental_bow.sqlite")
DEFAULT_KIRANICO = ROOT / "results" / "external_kiranico_v2"
DEFAULT_MHXX = ROOT / "results" / "external_mhxx"
DEFAULT_STAGES = ROOT.parent / "iteration-03" / "results" / "builds_progresion_v3.json"
EXPECTED_DB_SHA256 = "533fc6dc97007f9a66f8099108c9c23630fedd979269b46fe4f5ffdfa6afd868"
EXPECTED_STAGES_SHA256 = "6774b23ff70b179e08cd35be61223004988f950d5d0abf5fd985b31b3a1fb756"
NORMAL_ELEMENTS = ("Fuego", "Agua", "Hielo", "Trueno", "Dragon")
FAMILIES = ("Rapid", "Spread", "Pierce")
EQUIVALENCE_ROLE_COUNT = 7
STAGES = (
    {"key": "Bajo_rango_proxy", "label": "Bajo", "rarityMin": 1, "rarityMax": 3},
    {"key": "Alto_rango_proxy", "label": "Alto", "rarityMin": 4, "rarityMax": 6},
    {"key": "G_regular_proxy", "label": "G regular", "rarityMin": 7, "rarityMax": 10},
    {"key": "Desviante_rareza_11", "label": "Desviante", "rarityMin": 11, "rarityMax": 11},
)
COATING_FIELDS = (
    ("power_1", "power_1"), ("power_2", "power_2"),
    ("elemento_1", "element_1"), ("elemento_2", "element_2"),
    ("corto_alcance", "close_range"), ("veneno", "poison"),
    ("paralisis", "paralysis"), ("sueno", "sleep"), ("fatiga", "fatigue"),
    ("explosivo", "blast"), ("pintura", "paint"),
)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def json_cell(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def normalized_material(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", value.casefold()).strip()


def stage_for_rarity(rarity: int) -> dict[str, Any]:
    for stage in STAGES:
        if stage["rarityMin"] <= rarity <= stage["rarityMax"]:
            return stage
    raise ValueError(f"Rareza sin ventana de etapa: {rarity}")


def load_canonical(db_path: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    if sha256_file(db_path) != EXPECTED_DB_SHA256:
        raise RuntimeError("Hash de la base canónica no verificado.")
    connection = sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    try:
        branches = [dict(row) for row in connection.execute(
            "SELECT * FROM arcos_ramas ORDER BY id_arma"
        )]
        levels = [dict(row) for row in connection.execute(
            "SELECT * FROM arcos_niveles ORDER BY id_nivel"
        )]
    finally:
        connection.close()
    if len(branches) != 107 or len(levels) != 735:
        raise RuntimeError(f"Conteo canónico inesperado: {len(branches)} ramas, {len(levels)} niveles.")
    return branches, levels


def load_kiranico(directory: Path) -> tuple[dict[tuple[int, int], dict[str, Any]], dict[str, Any], str]:
    json_path = directory / "EVIDENCIA_KIRANICO_RAMAS.json"
    csv_path = directory / "EVIDENCIA_KIRANICO_NIVELES.csv"
    document = json.loads(json_path.read_text(encoding="utf-8"))
    if document.get("schemaVersion") != 2 or document.get("branchCount") != 107:
        raise RuntimeError("La evidencia Kiranico debe ser schemaVersion 2 con 107 ramas.")
    if document.get("okCount") != 107:
        raise RuntimeError("Kiranico no tiene las 107 ramas en estado ok.")
    indexed: dict[tuple[int, int], dict[str, Any]] = {}
    for branch_result in document["branches"]:
        branch_id = int(branch_result["branch"]["id_arma"])
        for level in branch_result.get("levels", []):
            key = (branch_id, int(level["level"]))
            if key in indexed:
                raise RuntimeError(f"Nivel Kiranico duplicado: {key}")
            indexed[key] = {"branch": branch_result, "level": level}
    if len(indexed) != 735:
        raise RuntimeError(f"Kiranico cubre {len(indexed)} niveles; se esperaban 735.")
    if not csv_path.exists():
        raise RuntimeError("Falta el CSV de niveles Kiranico.")
    return indexed, document, sha256_file(csv_path)


def load_mhxx(directory: Path) -> tuple[list[dict[str, str]], list[dict[str, str]], dict[str, Any], str]:
    manifest_path = directory / "MANIFIESTO_MHXX.json"
    recipes_path = directory / "EVIDENCIA_MHXX_RECETAS.csv"
    unlocks_path = directory / "EVIDENCIA_MHXX_DESBLOQUEOS.csv"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest["match"]["uniqueMatchedBowLevels"] != 735:
        raise RuntimeError("El cruce MHXX no cubre 735 niveles únicos.")
    with recipes_path.open(encoding="utf-8-sig", newline="") as handle:
        recipes = list(csv.DictReader(handle))
    with unlocks_path.open(encoding="utf-8-sig", newline="") as handle:
        unlocks = list(csv.DictReader(handle))
    return recipes, unlocks, manifest, sha256_file(recipes_path)


def load_stage_pairs(path: Path) -> tuple[dict[tuple[str, str], dict[str, Any]], dict[str, Any], str]:
    if sha256_file(path) != EXPECTED_STAGES_SHA256:
        raise RuntimeError("Hash del archivo de parejas de progresión I03 no verificado.")
    document = json.loads(path.read_text(encoding="utf-8"))
    pairs = document.get("pairs", [])
    if len(pairs) != 29:
        raise RuntimeError(f"Se esperaban 29 parejas de progresión, obtenidas {len(pairs)}.")
    indexed = {(str(pair["stage"]), str(pair["profile"])): pair for pair in pairs}
    if len(indexed) != len(pairs):
        raise RuntimeError("Parejas de progresión duplicadas por etapa/perfil.")
    return indexed, document, sha256_file(path)


def pair_equivalence(pair: dict[str, Any] | None) -> dict[str, Any]:
    if pair is None:
        return {"status": "no_saved_pair", "equivalentRoleCount": "unknown",
                "roleCount": "unknown", "evidence": "no_saved_pair"}
    explicit = pair.get("equivalenceStatus")
    role_count = pair.get("equivalentRoleCount")
    if role_count is None:
        if explicit in {"equivalent", "not_equivalent"}:
            return {"status": explicit, "equivalentRoleCount": "unknown",
                    "roleCount": EQUIVALENCE_ROLE_COUNT,
                    "evidence": "explicit_status_without_role_count"}
        return {"status": "unknown", "equivalentRoleCount": "unknown",
                "roleCount": EQUIVALENCE_ROLE_COUNT, "evidence": "missing_equivalence_evidence"}
    role_count = int(role_count)
    if not 0 <= role_count <= EQUIVALENCE_ROLE_COUNT:
        raise RuntimeError(f"Conteo de roles equivalente inválido: {role_count}")
    derived = "equivalent" if role_count == EQUIVALENCE_ROLE_COUNT else "not_equivalent"
    if explicit not in (None, derived):
        raise RuntimeError(f"Estado y conteo de equivalencia contradictorios: {explicit}, {role_count}")
    evidence = ("explicit_status_and_role_count" if explicit is not None else
                "derived_from_iteration_03_equivalentRoleCount")
    return {"status": derived, "equivalentRoleCount": role_count,
            "roleCount": EQUIVALENCE_ROLE_COUNT, "evidence": evidence}


def branch_ancestry(branch_id: int, branches: dict[int, dict[str, Any]]) -> list[int]:
    chain: list[int] = []
    seen: set[int] = set()
    current = branch_id
    while current is not None:
        if current in seen:
            raise RuntimeError(f"Ciclo de ramas en {branch_id}.")
        seen.add(current)
        chain.append(current)
        parent = branches[current]["id_arma_padre"]
        current = int(parent) if parent is not None else None
    return list(reversed(chain))


def comparison(canonical: Any, external: Any) -> str:
    if external in (None, "unknown", ""):
        return "unknown"
    return "match" if canonical == external else "different"


def coating_names(level: dict[str, Any]) -> list[str]:
    return [name for field, name in COATING_FIELDS if bool(level.get(field))]


def charge_records(level: dict[str, Any]) -> list[dict[str, Any]]:
    return [{"type": level[f"carga{i}_tipo"], "level": level[f"carga{i}_nivel"]}
            for i in range(1, 5)]


def build_curve_rows(branches: list[dict[str, Any]], levels: list[dict[str, Any]],
                     kiranico: dict[tuple[int, int], dict[str, Any]]) -> list[dict[str, Any]]:
    branch_by_id = {int(branch["id_arma"]): branch for branch in branches}
    level_by_id = {int(level["id_nivel"]): level for level in levels}
    level_by_branch_number = {(int(level["id_arma"]), int(level["nivel"])): level for level in levels}
    rows: list[dict[str, Any]] = []
    for level in levels:
        branch_id = int(level["id_arma"])
        branch = branch_by_id[branch_id]
        stage = stage_for_rarity(int(level["rareza"]))
        if int(level["nivel"]) > 1:
            predecessor = level_by_branch_number.get((branch_id, int(level["nivel"]) - 1))
        else:
            parent_id = branch["id_arma_padre"]
            parent_level = branch["nivel_ramificacion_padre"]
            predecessor = (level_by_branch_number.get((int(parent_id), int(parent_level)))
                           if parent_id is not None and parent_level is not None else None)
        external = kiranico.get((branch_id, int(level["nivel"])))
        if external:
            kir = external["level"]
            kir_element = kir["element"]
            canonical_element = level["elemento"]
            element_match = comparison(canonical_element, kir_element)
            charges_match = comparison(charge_records(level), kir.get("charges"))
            materials = kir.get("createMaterials", []) + kir.get("upgradeMaterials", [])
            kir_fields = {
                "kiranicoCoverage": "present", "kiranicoUrl": external["branch"]["url"],
                "kiranicoFetchedAtUtc": external["branch"]["fetchedAt"],
                "kiranicoHtmlSha256": external["branch"]["htmlSha256"],
                "kiranicoRawComparison": comparison(level["raw"], kir["raw"]),
                "kiranicoElementComparison": element_match,
                "kiranicoAffinityComparison": comparison(level["afinidad"], kir["affinity"]),
                "kiranicoRarityComparison": comparison(level["rareza"], kir["rarity"]),
                "kiranicoSlotsComparison": comparison(level["slots"], kir["slotCount"]),
                "kiranicoChargesComparison": charges_match,
                "kiranicoCreateMaterialCount": len(kir.get("createMaterials", [])),
                "kiranicoUpgradeMaterialCount": len(kir.get("upgradeMaterials", [])),
                "kiranicoHyperReferencePresent": any("Hyper" in material["name"] for material in materials),
                "kiranicoConfidence": external["branch"]["confidence"],
            }
        else:
            kir_fields = {"kiranicoCoverage": "missing", "kiranicoConfidence": "unknown"}
        family = level["carga3_tipo"]
        element = "Dragon" if level["elemento"] == "Dragón" else level["elemento"]
        profile = f"{family}/{element}" if family in FAMILIES and element in NORMAL_ELEMENTS else "unknown"
        ancestry = branch_ancestry(branch_id, branch_by_id)
        row = {
            "weaponLevelId": int(level["id_nivel"]), "mhguDbWeaponId": int(level["mhgu_db_id"]),
            "branchId": branch_id, "branchSlug": branch["kiranico_slug"],
            "branchPath": json_cell(ancestry), "branchDepth": len(ancestry),
            "parentBranchId": branch["id_arma_padre"] if branch["id_arma_padre"] is not None else "unknown",
            "parentUpgradeLevel": branch["nivel_ramificacion_padre"] if branch["nivel_ramificacion_padre"] is not None else "unknown",
            "weaponNameEs": level["nombre_es"], "weaponNameEn": level["nombre_en"],
            "branchBaseNameEn": branch["nombre_base_en"], "branchFinalNameEn": branch["nombre_final_en"],
            "upgradeLevel": int(level["nivel"]), "isFinalUpgrade": bool(level["es_mejora_final"]),
            "predecessorWeaponLevelId": int(predecessor["id_nivel"]) if predecessor else "unknown",
            "predecessorBranchId": int(predecessor["id_arma"]) if predecessor else "unknown",
            "predecessorUpgradeLevel": int(predecessor["nivel"]) if predecessor else "unknown",
            "raw": int(level["raw"]),
            "rawDeltaFromPredecessor": int(level["raw"] - predecessor["raw"]) if predecessor else "unknown",
            "element": element, "elementValue": int(level["elemento_valor"]),
            "elementDeltaFromPredecessor": int(level["elemento_valor"] - predecessor["elemento_valor"]) if predecessor else "unknown",
            "affinity": int(level["afinidad"]),
            "affinityDeltaFromPredecessor": int(level["afinidad"] - predecessor["afinidad"]) if predecessor else "unknown",
            "defense": int(level["defensa"]), "slots": int(level["slots"]),
            "slotsDeltaFromPredecessor": int(level["slots"] - predecessor["slots"]) if predecessor else "unknown",
            "familyOriginalC3": family, "profile": profile,
            "charge1Type": level["carga1_tipo"], "charge1Level": level["carga1_nivel"],
            "charge2Type": level["carga2_tipo"], "charge2Level": level["carga2_nivel"],
            "charge3Type": level["carga3_tipo"], "charge3Level": level["carga3_nivel"],
            "charge4Type": level["carga4_tipo"], "charge4Level": level["carga4_nivel"],
            "naturalChargeCount": int(level["num_cargas_naturales"]),
            "requiresLoadUp": bool(level["requiere_load_up"]),
            "compatibleCoatings": json_cell(coating_names(level)),
            "coatingMask": int(level["mascara_recubrimientos"]),
            "rarity": int(level["rareza"]), "stageProxy": stage["key"], "stageLabel": stage["label"],
            "stageEvidence": "rarity_proxy_only_not_unlock_verified",
            "curveSource": "canonical_sqlite", "curveConfidence": "verified_local_database",
            "canonicalDatabaseSha256": EXPECTED_DB_SHA256,
            **kir_fields,
        }
        rows.append(row)
    return rows


def build_recipe_rows(branches: list[dict[str, Any]], levels: list[dict[str, Any]],
                      kiranico: dict[tuple[int, int], dict[str, Any]],
                      mhxx_recipes: list[dict[str, str]], mhxx_unlocks: list[dict[str, str]],
                      mhxx_manifest: dict[str, Any]) -> list[dict[str, Any]]:
    branch_by_id = {int(branch["id_arma"]): branch for branch in branches}
    mhxx_materials = [row for row in mhxx_recipes if row["recordType"] == "recipe_material_candidate"]
    mhxx_prices = [row for row in mhxx_recipes if row["recordType"] == "price_candidate"]
    mhxx_by_level_material: dict[tuple[int, str], list[dict[str, str]]] = defaultdict(list)
    mhxx_by_level_all: dict[int, list[dict[str, str]]] = defaultdict(list)
    mhxx_unlocks_by_level: dict[int, list[dict[str, str]]] = defaultdict(list)
    for row in mhxx_materials:
        mhxx_by_level_material[(int(row["weaponLevelId"]), row["operationCandidate"])].append(row)
    for row in mhxx_recipes:
        mhxx_by_level_all[int(row["weaponLevelId"])].append(row)
    for row in mhxx_unlocks:
        mhxx_unlocks_by_level[int(row["weaponLevelId"])].append(row)
    mhxx_key_index: dict[tuple[int, int, str, str], dict[str, str]] = {}
    for row in mhxx_materials:
        key = (int(row["branchId"]), int(row["upgradeLevel"]), row["operationCandidate"],
               normalized_material(row["materialNameEn"]))
        if key in mhxx_key_index:
            raise RuntimeError(f"Material MHXX duplicado para comparación: {key}")
        mhxx_key_index[key] = row
    fields = [
        "weaponLevelId", "branchId", "branchSlug", "weaponNameEn", "weaponNameEs", "upgradeLevel",
        "stageProxy", "recordType", "operation", "source", "sourceVersion", "sourceUrl", "sourceLocator",
        "accessedAtUtc", "sourceArtifactSha256", "materialId", "materialNameEn", "materialNameEs",
        "quantity", "unit", "scrapReturn", "price", "keyRequired", "recipeTypeRaw",
        "kiranicoCreateMaterialCount", "kiranicoUpgradeMaterialCount", "mhxxCreateMaterialCount",
        "mhxxUpgradeMaterialCount", "arenaAssociationCount", "crossSourceStatus",
        "unlockRequirement", "unlockRangeOrMission", "unlockStatus", "arenaId",
        "arenaWeaponTierTypeRaw", "arenaMonsterIds", "confidence", "mhguVerificationStatus",
        "versionConflict", "notes",
    ]
    rows: list[dict[str, Any]] = []
    for level in levels:
        level_id = int(level["id_nivel"])
        branch_id = int(level["id_arma"])
        branch = branch_by_id[branch_id]
        external = kiranico.get((branch_id, int(level["nivel"])))
        kir = external["level"] if external else None
        base = {
            "weaponLevelId": level_id, "branchId": branch_id, "branchSlug": branch["kiranico_slug"],
            "weaponNameEn": level["nombre_en"], "weaponNameEs": level["nombre_es"],
            "upgradeLevel": int(level["nivel"]), "stageProxy": stage_for_rarity(int(level["rareza"]))["key"],
            "unlockRequirement": "unknown", "unlockRangeOrMission": "unknown",
            "unlockStatus": "unknown_no_general_MHGU_unlock_table",
            "arenaId": "unknown", "arenaWeaponTierTypeRaw": "unknown", "arenaMonsterIds": "unknown",
            "versionConflict": "unknown", "crossSourceStatus": "not_applicable",
        }
        rows.append({
            **base, "recordType": "weapon_level_status", "operation": "unknown",
            "source": "canonical_sqlite", "sourceVersion": "MHGU_canonical_audit",
            "sourceUrl": "unknown", "sourceLocator": "arcos_niveles", "accessedAtUtc": "unknown",
            "sourceArtifactSha256": EXPECTED_DB_SHA256, "materialId": "unknown",
            "materialNameEn": "unknown", "materialNameEs": "unknown", "quantity": "unknown",
            "unit": "unknown", "scrapReturn": "unknown", "price": "unknown", "keyRequired": "unknown",
            "recipeTypeRaw": "unknown",
            "kiranicoCreateMaterialCount": len(kir.get("createMaterials", [])) if kir else 0,
            "kiranicoUpgradeMaterialCount": len(kir.get("upgradeMaterials", [])) if kir else 0,
            "mhxxCreateMaterialCount": len(mhxx_by_level_material.get((level_id, "create"), [])),
            "mhxxUpgradeMaterialCount": len(mhxx_by_level_material.get((level_id, "upgrade"), [])),
            "arenaAssociationCount": len(mhxx_unlocks_by_level.get(level_id, [])),
            "confidence": "verified_for_stats_unknown_for_recipe_and_unlock",
            "mhguVerificationStatus": "recipe_and_unlock_not_verified",
            "notes": "All recipe sources remain candidates; no general MHGU weapon unlock table is available.",
        })
        if kir:
            for operation, column, key_field in (
                ("create", "createMaterials", "createKey"),
                ("upgrade", "upgradeMaterials", "upgradeKey"),
            ):
                for material in kir.get(column, []):
                    key = (branch_id, int(level["nivel"]), operation,
                           normalized_material(material["name"]))
                    mhxx_match = mhxx_key_index.get(key)
                    if mhxx_match is None:
                        agreement = "no_matching_MHXX_candidate"
                    elif int(mhxx_match["quantity"]) == int(material["quantity"]):
                        agreement = "quantity_corroborated_by_MHXX_candidate"
                    else:
                        agreement = "quantity_differs_from_MHXX_candidate"
                    rows.append({
                        **base, "recordType": "recipe_material", "operation": operation,
                        "source": "Kiranico MHGU", "sourceVersion": external["branch"]["versionStatus"],
                        "sourceUrl": external["branch"]["url"], "sourceLocator": external["branch"]["url"],
                        "accessedAtUtc": external["branch"]["fetchedAt"],
                        "sourceArtifactSha256": external["branch"]["htmlSha256"],
                        "materialId": material["href"], "materialNameEn": material["name"],
                        "materialNameEs": "unknown", "quantity": material["quantity"],
                        "unit": material["unit"], "scrapReturn": bool(material["scrap"]),
                        "price": kir.get("price", "unknown"), "keyRequired": kir.get(key_field, "unknown"),
                        "recipeTypeRaw": f"kiranico_{operation}_column",
                        "kiranicoCreateMaterialCount": len(kir.get("createMaterials", [])),
                        "kiranicoUpgradeMaterialCount": len(kir.get("upgradeMaterials", [])),
                        "mhxxCreateMaterialCount": len(mhxx_by_level_material.get((level_id, "create"), [])),
                        "mhxxUpgradeMaterialCount": len(mhxx_by_level_material.get((level_id, "upgrade"), [])),
                        "arenaAssociationCount": len(mhxx_unlocks_by_level.get(level_id, [])),
                        "crossSourceStatus": agreement,
                        "confidence": "source_unique_pending_version_check",
                        "mhguVerificationStatus": "pending_version_region_check",
                        "versionConflict": "requires_version_region_check",
                        "notes": "Kiranico MHGU-domain row; Hyper/MHXX references are not assumed version-compatible.",
                    })
            if kir.get("price", "unknown") != "unknown":
                rows.append({
                    **base, "recordType": "price", "operation": "unknown", "source": "Kiranico MHGU",
                    "sourceVersion": external["branch"]["versionStatus"], "sourceUrl": external["branch"]["url"],
                    "sourceLocator": external["branch"]["url"], "accessedAtUtc": external["branch"]["fetchedAt"],
                    "sourceArtifactSha256": external["branch"]["htmlSha256"], "materialId": "unknown",
                    "materialNameEn": "unknown", "materialNameEs": "unknown", "quantity": "unknown",
                    "unit": "zenny", "scrapReturn": "unknown", "price": kir["price"],
                    "keyRequired": "unknown", "recipeTypeRaw": "kiranico_price_column",
                    "kiranicoCreateMaterialCount": len(kir.get("createMaterials", [])),
                    "kiranicoUpgradeMaterialCount": len(kir.get("upgradeMaterials", [])),
                    "mhxxCreateMaterialCount": len(mhxx_by_level_material.get((level_id, "create"), [])),
                    "mhxxUpgradeMaterialCount": len(mhxx_by_level_material.get((level_id, "upgrade"), [])),
                    "arenaAssociationCount": len(mhxx_unlocks_by_level.get(level_id, [])),
                    "confidence": "source_unique_pending_version_check",
                    "mhguVerificationStatus": "pending_version_region_check",
                    "versionConflict": "requires_version_region_check",
                    "notes": "Displayed upgrade price; create/upgrade operation is not separately asserted.",
                })
        for mhxx in mhxx_by_level_all.get(level_id, []):
            rows.append({
                **base, "recordType": mhxx["recordType"], "operation": mhxx["operationCandidate"],
                "source": mhxx["source"], "sourceVersion": mhxx["sourceVersion"],
                "sourceUrl": mhxx["sourceUrl"], "sourceLocator": mhxx["sourceLocator"],
                "accessedAtUtc": mhxx["extractedAtUtc"],
                "sourceArtifactSha256": mhxx["sourceArtifactSha256"],
                "materialId": mhxx["materialId"], "materialNameEn": mhxx["materialNameEn"],
                "materialNameEs": mhxx["materialNameEs"], "quantity": mhxx["quantity"],
                "unit": mhxx["unit"], "scrapReturn": mhxx["scrapReturn"], "price": mhxx["price"],
                "keyRequired": "unknown", "recipeTypeRaw": mhxx["recipeTypeRaw"],
                "kiranicoCreateMaterialCount": len(kir.get("createMaterials", [])) if kir else 0,
                "kiranicoUpgradeMaterialCount": len(kir.get("upgradeMaterials", [])) if kir else 0,
                "mhxxCreateMaterialCount": len(mhxx_by_level_material.get((level_id, "create"), [])),
                "mhxxUpgradeMaterialCount": len(mhxx_by_level_material.get((level_id, "upgrade"), [])),
                "arenaAssociationCount": len(mhxx_unlocks_by_level.get(level_id, [])),
                "crossSourceStatus": "candidate_source_not_used_as_MHGU_verification",
                "confidence": mhxx["confidence"], "mhguVerificationStatus": mhxx["mhguVerificationStatus"],
                "versionConflict": "MHXX_version_differs", "notes": mhxx["notes"],
            })
        for arena in mhxx_unlocks_by_level.get(level_id, []):
            rows.append({
                **base, "recordType": "arena_association_candidate", "operation": "arena_unlock_association",
                "source": arena["source"], "sourceVersion": arena["sourceVersion"],
                "sourceUrl": arena["sourceUrl"], "sourceLocator": arena["sourceLocator"],
                "accessedAtUtc": arena["extractedAtUtc"],
                "sourceArtifactSha256": arena["sourceArtifactSha256"], "materialId": "unknown",
                "materialNameEn": "unknown", "materialNameEs": "unknown", "quantity": "unknown",
                "unit": "unknown", "scrapReturn": "unknown", "price": "unknown", "keyRequired": "unknown",
                "recipeTypeRaw": "unknown",
                "kiranicoCreateMaterialCount": len(kir.get("createMaterials", [])) if kir else 0,
                "kiranicoUpgradeMaterialCount": len(kir.get("upgradeMaterials", [])) if kir else 0,
                "mhxxCreateMaterialCount": len(mhxx_by_level_material.get((level_id, "create"), [])),
                "mhxxUpgradeMaterialCount": len(mhxx_by_level_material.get((level_id, "upgrade"), [])),
                "arenaAssociationCount": len(mhxx_unlocks_by_level.get(level_id, [])),
                "arenaId": arena["arenaId"], "arenaWeaponTierTypeRaw": arena["arenaWeaponTierTypeRaw"],
                "arenaMonsterIds": arena["arenaMonsterIds"], "confidence": "approximate",
                "mhguVerificationStatus": "not_verified", "versionConflict": "MHXX_version_differs",
                "notes": arena["notes"],
            })
    return rows


def candidate_summary(levels: list[dict[str, Any]]) -> dict[str, Any]:
    branch_levels: dict[int, list[int]] = defaultdict(list)
    for level in levels:
        branch_levels[int(level["id_arma"])].append(int(level["nivel"]))
    return {
        "levelCount": len(levels),
        "branchCount": len(branch_levels),
        "branchIds": sorted(branch_levels),
        "weaponLevelIds": sorted(int(level["id_nivel"]) for level in levels),
        "finalWeaponLevelIds": sorted(int(level["id_nivel"]) for level in levels if bool(level["es_mejora_final"])),
        "maxUpgradeByBranch": {str(branch): max(values) for branch, values in sorted(branch_levels.items())},
    }


def build_matrix(branches: list[dict[str, Any]], levels: list[dict[str, Any]],
                 stage_pairs: dict[tuple[str, str], dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for stage in STAGES:
        stage_levels = [level for level in levels
                        if stage["rarityMin"] <= int(level["rareza"]) <= stage["rarityMax"]]
        for family in FAMILIES:
            for element in NORMAL_ELEMENTS:
                profile = f"{family}/{element}"
                elemental = [level for level in stage_levels
                             if level["carga3_tipo"] == family
                             and ("Dragon" if level["elemento"] == "Dragón" else level["elemento"]) == element]
                raw = [level for level in stage_levels
                       if level["carga3_tipo"] == family and level["elemento"] == "Ninguno"]
                elemental_summary = candidate_summary(elemental)
                raw_summary = candidate_summary(raw)
                pair = stage_pairs.get((stage["key"], profile))
                equivalence = pair_equivalence(pair)
                if not elemental:
                    availability = "sin_arco_elemental_en_proxy"
                    absence = "No canonical bow with this C3 family/element exists inside the rarity proxy window."
                elif not raw:
                    availability = "sin_referencia_raw_en_proxy"
                    absence = "No no-element bow with this C3 family exists inside the rarity proxy window."
                else:
                    availability = "disponible_con_progresion_aproximada"
                    absence = "unknown"
                if not elemental or not raw:
                    comparison_status = "no_comparable_weapons_in_proxy"
                elif pair:
                    comparison_status = "pendiente_equivalencia_build"
                else:
                    comparison_status = "pendiente_pareja_build"
                rows.append({
                    "stageKey": stage["key"], "stageLabel": stage["label"],
                    "rarityWindow": json_cell([stage["rarityMin"], stage["rarityMax"]]),
                    "stageEvidence": "rarity_proxy_only_not_unlock_verified",
                    "family": family, "element": element, "profile": profile,
                    "availabilityStatus": availability, "absenceReason": absence,
                    "elementalBowAvailableByCanonical": bool(elemental),
                    "elementalLevelCount": elemental_summary["levelCount"],
                    "elementalBranchCount": elemental_summary["branchCount"],
                    "elementalBranchIds": json_cell(elemental_summary["branchIds"]),
                    "elementalWeaponLevelIds": json_cell(elemental_summary["weaponLevelIds"]),
                    "elementalFinalWeaponLevelIds": json_cell(elemental_summary["finalWeaponLevelIds"]),
                    "elementalMaxUpgradeByBranch": json_cell(elemental_summary["maxUpgradeByBranch"]),
                    "rawReferenceAvailableByCanonical": bool(raw),
                    "rawLevelCount": raw_summary["levelCount"], "rawBranchCount": raw_summary["branchCount"],
                    "rawBranchIds": json_cell(raw_summary["branchIds"]),
                    "rawWeaponLevelIds": json_cell(raw_summary["weaponLevelIds"]),
                    "rawFinalWeaponLevelIds": json_cell(raw_summary["finalWeaponLevelIds"]),
                    "rawMaxUpgradeByBranch": json_cell(raw_summary["maxUpgradeByBranch"]),
                    "recipeEvidenceStatus": "candidate_sources_only_no_MHGU_verified_recipe",
                    "unlockEvidenceStatus": "unknown_no_general_MHGU_unlock_table",
                    "i04PairAvailable": bool(pair),
                    "i04EquivalentRoleCount": equivalence["equivalentRoleCount"],
                    "i04RoleCount": equivalence["roleCount"],
                    "i04PairEquivalenceStatus": equivalence["status"],
                    "i04PairEquivalenceEvidence": equivalence["evidence"],
                    "i04ElementalWeaponLevelId": int(pair["elementalWeaponId"]) if pair else "unknown",
                    "i04RawWeaponLevelId": int(pair["rawWeaponId"]) if pair else "unknown",
                    "i04TargetMonsterId": int(pair["monsterId"]) if pair else "unknown",
                    "i04TargetHitzoneId": int(pair["hitzoneId"]) if pair else "unknown",
                    "buildEvidenceStatus": (
                        "saved_not_equivalent_pair" if equivalence["status"] == "not_equivalent" else
                        "saved_equivalent_pair" if equivalence["status"] == "equivalent" else
                        "saved_pair_equivalence_unknown" if pair else "no_saved_stage_pair"
                    ),
                    "comparisonStatus": comparison_status, "comparisonValid": False,
                    "notes": "Canonical existence and rarity proxy do not certify fabricability, unlock timing, or build equivalence.",
                })
    return rows


def validate_reconstruction(curves: list[dict[str, Any]], recipes: list[dict[str, Any]],
                            matrix: list[dict[str, Any]],
                            stage_pairs: dict[tuple[str, str], dict[str, Any]]) -> dict[str, Any]:
    if len(curves) != 735 or len({row["weaponLevelId"] for row in curves}) != 735:
        raise RuntimeError("Las curvas deben contener 735 identificadores únicos.")
    branch_levels = [(row["branchId"], row["upgradeLevel"]) for row in curves]
    if len(set(branch_levels)) != 735:
        raise RuntimeError("Hay pares rama/mejora duplicados en las curvas.")
    curve_by_id = {row["weaponLevelId"]: row for row in curves}
    for row in curves:
        if row["stageProxy"] != stage_for_rarity(int(row["rarity"]))["key"]:
            raise RuntimeError(f"Etapa incoherente para el arma {row['weaponLevelId']}.")
        predecessor_id = row["predecessorWeaponLevelId"]
        if predecessor_id == "unknown":
            continue
        predecessor = curve_by_id[int(predecessor_id)]
        for field, predecessor_field in (
            ("rawDeltaFromPredecessor", "raw"), ("elementDeltaFromPredecessor", "elementValue"),
            ("affinityDeltaFromPredecessor", "affinity"), ("slotsDeltaFromPredecessor", "slots"),
        ):
            expected = int(row[predecessor_field]) - int(predecessor[predecessor_field])
            if int(row[field]) != expected:
                raise RuntimeError(f"Delta incoherente en arma {row['weaponLevelId']}: {field}.")

    expected_cells = {(stage["key"], f"{family}/{element}")
                      for stage in STAGES for family in FAMILIES for element in NORMAL_ELEMENTS}
    actual_cells = {(row["stageKey"], row["profile"]) for row in matrix}
    if len(matrix) != 60 or actual_cells != expected_cells:
        raise RuntimeError("La matriz no contiene exactamente las 60 celdas etapa/perfil.")
    for row in matrix:
        if row["comparisonValid"] is not False:
            raise RuntimeError(f"Comparación marcada válida sin evidencia: {row['profile']}.")
        elemental = row["elementalBowAvailableByCanonical"]
        raw = row["rawReferenceAvailableByCanonical"]
        expected_availability = (
            "sin_arco_elemental_en_proxy" if not elemental else
            "sin_referencia_raw_en_proxy" if not raw else
            "disponible_con_progresion_aproximada"
        )
        if row["availabilityStatus"] != expected_availability:
            raise RuntimeError(f"Disponibilidad incoherente: {row['stageKey']}/{row['profile']}.")
        if row["i04PairAvailable"] != bool(elemental and raw):
            raise RuntimeError(f"Presencia de pareja incoherente: {row['stageKey']}/{row['profile']}.")
        if elemental and raw:
            pair = stage_pairs[(row["stageKey"], row["profile"])]
            equivalence = pair_equivalence(pair)
            if row["i04PairEquivalenceStatus"] != equivalence["status"]:
                raise RuntimeError(f"Equivalencia incoherente: {row['stageKey']}/{row['profile']}.")

    record_counts = Counter(row["recordType"] for row in recipes)
    expected_records = {
        "weapon_level_status": 735, "recipe_material": 2791,
        "recipe_material_candidate": 2280, "price_candidate": 766,
        "price": 700, "arena_association_candidate": 14,
    }
    if dict(record_counts) != expected_records:
        raise RuntimeError(f"Conteos de recetas inesperados: {dict(record_counts)}")
    if any(row["recordType"] in {"recipe_material", "recipe_material_candidate"}
           and row["mhguVerificationStatus"] == "verified" for row in recipes):
        raise RuntimeError("No puede haber recetas MHGU verificadas con la evidencia disponible.")
    pair_statuses = Counter(pair_equivalence(pair)["status"] for pair in stage_pairs.values())
    if sum(pair_statuses.values()) != 29 or pair_statuses != {"not_equivalent": 29}:
        raise RuntimeError(f"Estados de equivalencia inesperados: {dict(pair_statuses)}")
    return {"recordCounts": dict(sorted(record_counts.items())),
            "pairEquivalenceCounts": dict(sorted(pair_statuses.items()))}


def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str] | None = None) -> None:
    if fields is None:
        fields = list(dict.fromkeys(key for row in rows for key in row))
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def write_json(path: Path, document: dict[str, Any]) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(document, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                         encoding="utf-8")
    temporary.replace(path)


def run(args: argparse.Namespace) -> None:
    branches, levels = load_canonical(args.db)
    kiranico, kiranico_manifest, kiranico_csv_hash = load_kiranico(args.kiranico_dir)
    mhxx_recipes, mhxx_unlocks, mhxx_manifest, mhxx_csv_hash = load_mhxx(args.mhxx_dir)
    stage_pairs, stage_manifest, stages_hash = load_stage_pairs(args.stages_json)
    curves = build_curve_rows(branches, levels, kiranico)
    recipes = build_recipe_rows(branches, levels, kiranico, mhxx_recipes, mhxx_unlocks, mhxx_manifest)
    matrix = build_matrix(branches, levels, stage_pairs)
    integrity = validate_reconstruction(curves, recipes, matrix, stage_pairs)
    output_paths = [args.output_dir / "CURVAS_PROGRESION_ARCOS.csv",
                    args.output_dir / "RECETAS_Y_DESBLOQUEOS.csv",
                    args.output_dir / "MATRIZ_60_PERFILES.csv",
                    args.output_dir / "MANIFIESTO_RECONSTRUCCION.json"]
    if any(path.exists() for path in output_paths):
        raise FileExistsError("Ya existen entregables de reconstrucción; no se sobrescribirán.")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(output_paths[0], curves)
    write_csv(output_paths[1], recipes)
    write_csv(output_paths[2], matrix)
    kir_material_keys = set()
    hyper_levels = 0
    for (branch_id, upgrade), external in kiranico.items():
        level = external["level"]
        materials = level.get("createMaterials", []) + level.get("upgradeMaterials", [])
        hyper_levels += int(any("Hyper" in material["name"] for material in materials))
        for operation, column in (("create", "createMaterials"), ("upgrade", "upgradeMaterials")):
            for material in level.get(column, []):
                kir_material_keys.add((branch_id, upgrade, operation, normalized_material(material["name"])))
    mhxx_material_rows = [row for row in mhxx_recipes if row["recordType"] == "recipe_material_candidate"]
    mhxx_keys = {(int(row["branchId"]), int(row["upgradeLevel"]), row["operationCandidate"],
                  normalized_material(row["materialNameEn"])): row for row in mhxx_material_rows}
    shared = kir_material_keys & set(mhxx_keys)
    kir_quantities = {}
    for (branch_id, upgrade), external in kiranico.items():
        for operation, column in (("create", "createMaterials"), ("upgrade", "upgradeMaterials")):
            for material in external["level"].get(column, []):
                kir_quantities[(branch_id, upgrade, operation, normalized_material(material["name"]))] = material["quantity"]
    manifest = {
        "schemaVersion": 1, "generatedAtUtc": datetime.now(timezone.utc).isoformat(),
        "status": "reconstructed_local_estimates_not_Recomp_measurements",
        "inputs": {
            "canonicalDatabase": {"path": args.db.name, "sha256": EXPECTED_DB_SHA256},
            "kiranicoJson": {"path": str(args.kiranico_dir / "EVIDENCIA_KIRANICO_RAMAS.json"),
                             "sha256": sha256_file(args.kiranico_dir / "EVIDENCIA_KIRANICO_RAMAS.json")},
            "kiranicoCsv": {"path": str(args.kiranico_dir / "EVIDENCIA_KIRANICO_NIVELES.csv"),
                            "sha256": kiranico_csv_hash},
            "mhxxManifest": {"path": str(args.mhxx_dir / "MANIFIESTO_MHXX.json"),
                             "sha256": sha256_file(args.mhxx_dir / "MANIFIESTO_MHXX.json")},
            "mhxxRecipesCsv": {"path": str(args.mhxx_dir / "EVIDENCIA_MHXX_RECETAS.csv"),
                               "sha256": mhxx_csv_hash},
            "stagePairs": {"path": args.stages_json.name, "sha256": stages_hash},
        },
        "counts": {
            "branches": len(branches), "weaponLevels": len(curves), "matrixCells": len(matrix),
            "recipeAndUnlockRows": len(recipes), "savedStagePairs": len(stage_pairs),
            "kiranicoCoveredLevels": len(kiranico), "kiranicoHyperReferenceLevels": hyper_levels,
            "mhxxRecipeMaterialCandidateRows": len(mhxx_material_rows),
            "mhxxArenaAssociationCandidateRows": len(mhxx_unlocks),
        },
        "matrixAvailabilityCounts": dict(sorted(Counter(row["availabilityStatus"] for row in matrix).items())),
        "matrixComparisonCounts": dict(sorted(Counter(row["comparisonStatus"] for row in matrix).items())),
        "integrity": integrity,
        "recipeCrossSource": {
            "matchRule": "branchId + upgradeLevel + create/upgrade column + normalized English material name",
            "kiranicoMaterialKeys": len(kir_material_keys), "mhxxMaterialKeys": len(mhxx_keys),
            "sharedKeys": len(shared),
            "sharedQuantityEqual": sum(int(kir_quantities[key]) == int(mhxx_keys[key]["quantity"]) for key in shared),
            "sharedQuantityDifferent": sum(int(kir_quantities[key]) != int(mhxx_keys[key]["quantity"]) for key in shared),
            "verifiedMhguRecipeRows": 0,
            "interpretation": "Agreement corroborates candidate quantities only; it does not convert MHXX into verified MHGU.",
        },
        "mhxxStatisticsComparison": mhxx_manifest["match"]["statisticsComparison"],
        "stagePairs": {
            "source": "iteration-03/results/builds_progresion_v3.json", "pairCount": len(stage_pairs),
            "equivalenceRule": "all seven role objectives must reach exactly their requested activation tier on both builds",
            "equivalenceEvidence": "equivalentRoleCount recorded by iteration-03 after iteration-02 tier-aware matching",
            "equivalentPairCount": sum(pair_equivalence(pair)["status"] == "equivalent"
                                       for pair in stage_pairs.values()),
            "notEquivalentPairCount": sum(pair_equivalence(pair)["status"] == "not_equivalent"
                                          for pair in stage_pairs.values()),
            "unknownPairCount": sum(pair_equivalence(pair)["status"] == "unknown"
                                    for pair in stage_pairs.values()),
            "allPairsNotEquivalent": all(pair_equivalence(pair)["status"] == "not_equivalent"
                                         for pair in stage_pairs.values()),
            "optimizerLimits": stage_manifest.get("optimizerLimits", {}),
        },
        "stageDefinitions": list(STAGES),
        "limitations": [
            "Rarity windows are a secondary progression proxy, not verified unlock timing.",
            "No general MHGU weapon recipe/unlock table is available; every recipe remains a candidate.",
            "Kiranico has MHGU domain labeling but includes Hyper/MHXX references requiring region/version checks.",
            "MHXX raw/rarity/slots match all 735 canonical levels, but 252 affinity values differ.",
            "The 29 saved progression pairs are all not_equivalent; no matrix cell is a validated build comparison.",
            "No SQLite database is copied into the repository; source databases are read locally or in memory.",
        ],
    }
    write_json(output_paths[3], manifest)
    print(json.dumps({"curves": len(curves), "recipeRows": len(recipes), "matrixCells": len(matrix),
                      "availability": manifest["matrixAvailabilityCounts"],
                      "comparison": manifest["matrixComparisonCounts"]}, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--kiranico-dir", type=Path, default=DEFAULT_KIRANICO)
    parser.add_argument("--mhxx-dir", type=Path, default=DEFAULT_MHXX)
    parser.add_argument("--stages-json", type=Path, default=DEFAULT_STAGES)
    parser.add_argument("--output-dir", type=Path, default=ROOT)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
