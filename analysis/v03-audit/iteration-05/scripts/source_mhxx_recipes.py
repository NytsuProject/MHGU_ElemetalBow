from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sqlite3
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = Path("C:/Users/Mariana/Documents/SIMULADORELEMENTAL/DB/mhgu_elemental_bow.sqlite")
DEFAULT_ZIP = Path("C:/Users/Mariana/Downloads/MHXX_investigacion_v5.zip")
MEMBER = "MHXX_v5/referencia_mhxx_dex.sqlite"
EXPECTED_ZIP_SHA256 = "31491a85110ae921eacd44c80ac117859e8e54ad5f1a8c3f9cf0db629ed09057"
EXPECTED_MEMBER_SHA256 = "6d126b3db8b57f26dbc6277960f804a916d0397ffc183f50d7c248eebf311f6a"
EXPECTED_DB_SHA256 = "533fc6dc97007f9a66f8099108c9c23630fedd979269b46fe4f5ffdfa6afd868"
SOURCE_NAME = "Local MHXX v5 reference database"
VERSION_STATUS = "MHXX_candidate_not_verified_for_MHGU"
TYPE_STATUS = "P_creation_U_upgrade_is_a_hypothesis_without_local_dictionary"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def split_weapon_name(value: str) -> tuple[str, int] | None:
    match = re.fullmatch(r"\s*(.*?)\s*-\s*Lv\.(\d+)\s*", value)
    if not match or not match.group(1).strip():
        return None
    return match.group(1).strip(), int(match.group(2))


def load_canonical(db_path: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    if sha256_bytes(db_path.read_bytes()) != EXPECTED_DB_SHA256:
        raise RuntimeError("La base canónica no coincide con el hash auditado de Iteración 04.")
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
    return branches, levels


def load_mhxx(zip_path: Path) -> tuple[sqlite3.Connection, bytes, str]:
    zip_bytes = zip_path.read_bytes()
    zip_hash = sha256_bytes(zip_bytes)
    if zip_hash != EXPECTED_ZIP_SHA256:
        raise RuntimeError(f"Hash del ZIP MHXX no verificado: {zip_hash}")
    with zipfile.ZipFile(zip_path) as archive:
        if MEMBER not in archive.namelist():
            raise RuntimeError(f"No existe el miembro SQLite esperado: {MEMBER}")
        member_bytes = archive.read(MEMBER)
    member_hash = sha256_bytes(member_bytes)
    if member_hash != EXPECTED_MEMBER_SHA256:
        raise RuntimeError(f"Hash del SQLite MHXX no verificado: {member_hash}")
    connection = sqlite3.connect(":memory:")
    connection.deserialize(member_bytes)
    connection.row_factory = sqlite3.Row
    return connection, zip_bytes, zip_hash


def match_mhxx_weapons(connection: sqlite3.Connection,
                       levels: list[dict[str, Any]]) -> tuple[dict[int, dict[str, Any]], dict[str, Any]]:
    rows = connection.execute("""
        SELECT w.*, n.Wpn_Name_0 AS name_en, n.Wpn_Name_8 AS name_es
        FROM DB_Wpn AS w
        JOIN ID_Wpn_Name AS n ON n.Wpn_ID = w.Wpn_ID
        WHERE w.Wpn_Type_ID = 14
        ORDER BY w.Wpn_ID
    """).fetchall()
    indexed: dict[tuple[str, int], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        key = split_weapon_name(str(row["name_en"]))
        if key is None:
            raise RuntimeError(f"Nombre MHXX sin nivel reconocible: {row['name_en']!r}")
        indexed[key].append(dict(row))
    matches: dict[int, dict[str, Any]] = {}
    ambiguous: list[dict[str, Any]] = []
    unmatched: list[dict[str, Any]] = []
    for level in levels:
        key = (str(level["nombre_en"]), int(level["nivel"]))
        candidates = indexed.get(key, [])
        if len(candidates) != 1:
            item = {"weaponLevelId": level["id_nivel"], "nameEn": key[0],
                    "level": key[1], "candidateCount": len(candidates),
                    "mhxxWeaponIds": [int(row["Wpn_ID"]) for row in candidates]}
            (ambiguous if candidates else unmatched).append(item)
            continue
        matches[int(level["id_nivel"])] = candidates[0]
    if ambiguous or unmatched:
        raise RuntimeError(f"Cruce MHXX no único: ambiguos={ambiguous}, ausentes={unmatched}")
    canonical_keys = {(str(level["nombre_en"]), int(level["nivel"])) for level in levels}
    unused = [{"nameEn": key[0], "level": key[1],
               "mhxxWeaponIds": [int(row["Wpn_ID"]) for row in values]}
              for key, values in indexed.items() if key not in canonical_keys]
    if unused:
        raise RuntimeError(f"El cruce dejó armas MHXX sin usar: {unused}")
    comparison: Counter[str] = Counter()
    for level in levels:
        mhxx = matches[int(level["id_nivel"])]
        for field, canonical, external in (
            ("raw", level["raw"], mhxx["Atk"]),
            ("rarity", level["rareza"], mhxx["Rare"]),
            ("slots", level["slots"], mhxx["Slot"]),
            ("affinity", level["afinidad"], mhxx["Affinity"]),
        ):
            comparison[f"{field}_equal"] += int(int(canonical) == int(external))
            comparison[f"{field}_different"] += int(int(canonical) != int(external))
    summary = {
        "canonicalBowLevels": len(levels),
        "mhxxBowLevels": len(rows),
        "uniqueMatchedBowLevels": len(matches),
        "unmatchedCanonical": unmatched,
        "ambiguousCanonical": ambiguous,
        "unusedMhxx": unused,
        "statisticsComparison": dict(sorted(comparison.items())),
        "matchRule": "exact English base name plus explicit Lv.N; all 735 pairs must be unique",
    }
    return matches, summary


def recipe_rows(connection: sqlite3.Connection, levels: list[dict[str, Any]],
                branches: dict[int, dict[str, Any]], matches: dict[int, dict[str, Any]],
                extracted_at: str, zip_hash: str, source_locator: str) -> list[dict[str, Any]]:
    names = {int(row["Itm_ID"]): dict(row) for row in connection.execute(
        "SELECT Itm_ID, Itm_Name_0 AS name_en, Itm_Name_8 AS name_es FROM ID_Itm_Name"
    )}
    rows: list[dict[str, Any]] = []
    for relation in connection.execute("""
        SELECT r.Wpn_ID, r.Itm_ID, r.Qty, r.Type
        FROM DB_ItmtoWpn AS r
        JOIN DB_Wpn AS w ON w.Wpn_ID = r.Wpn_ID
        WHERE w.Wpn_Type_ID = 14
        ORDER BY r.Wpn_ID, r.Type, r.ID
    """):
        match = next((level for level, weapon in matches.items()
                      if int(weapon["Wpn_ID"]) == int(relation["Wpn_ID"])), None)
        if match is None:
            raise RuntimeError(f"Receta para arco MHXX sin cruce canónico: {relation['Wpn_ID']}")
        level = next(level for level in levels if int(level["id_nivel"]) == match)
        branch = branches[int(level["id_arma"])]
        item_names = names.get(int(relation["Itm_ID"]), {})
        raw_type = str(relation["Type"])
        rows.append({
            "weaponLevelId": int(level["id_nivel"]),
            "branchId": int(level["id_arma"]),
            "branchSlug": branch["kiranico_slug"],
            "weaponNameEn": level["nombre_en"],
            "weaponNameEs": level["nombre_es"],
            "upgradeLevel": int(level["nivel"]),
            "mhxxWeaponId": int(relation["Wpn_ID"]),
            "recordType": "recipe_material_candidate",
            "recipeTypeRaw": raw_type,
            "operationCandidate": {"P": "create", "U": "upgrade"}.get(raw_type, "unknown"),
            "materialId": int(relation["Itm_ID"]),
            "materialNameEn": item_names.get("name_en", "unknown"),
            "materialNameEs": item_names.get("name_es", "unknown"),
            "quantity": int(relation["Qty"]),
            "unit": "item",
            "scrapReturn": "unknown",
            "price": "unknown",
            "source": SOURCE_NAME,
            "sourceVersion": VERSION_STATUS,
            "sourceLocator": source_locator,
            "sourceUrl": "unknown",
            "extractedAtUtc": extracted_at,
            "sourceArtifactSha256": zip_hash,
            "confidence": "approximate",
            "mhguVerificationStatus": "not_verified",
            "versionConflict": True,
            "typeDictionaryStatus": TYPE_STATUS,
            "notes": "MHXX row matched uniquely to MHGU canonical name/level; recipe is not promoted to MHGU.",
        })
    return rows


def price_rows(levels: list[dict[str, Any]], branches: dict[int, dict[str, Any]],
               matches: dict[int, dict[str, Any]], extracted_at: str,
               zip_hash: str, source_locator: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for level in levels:
        weapon = matches[int(level["id_nivel"])]
        branch = branches[int(level["id_arma"])]
        for field, operation in (("ProPx", "create"), ("LvUpPx", "upgrade")):
            price = int(weapon[field])
            if price <= 0:
                continue
            rows.append({
                "weaponLevelId": int(level["id_nivel"]), "branchId": int(level["id_arma"]),
                "branchSlug": branch["kiranico_slug"], "weaponNameEn": level["nombre_en"],
                "weaponNameEs": level["nombre_es"], "upgradeLevel": int(level["nivel"]),
                "mhxxWeaponId": int(weapon["Wpn_ID"]), "recordType": "price_candidate",
                "recipeTypeRaw": "unknown", "operationCandidate": operation,
                "materialId": "unknown", "materialNameEn": "unknown", "materialNameEs": "unknown",
                "quantity": "unknown", "unit": "zenny", "scrapReturn": "unknown", "price": price,
                "source": SOURCE_NAME, "sourceVersion": VERSION_STATUS,
                "sourceLocator": source_locator, "sourceUrl": "unknown", "extractedAtUtc": extracted_at,
                "sourceArtifactSha256": zip_hash, "confidence": "approximate",
                "mhguVerificationStatus": "not_verified", "versionConflict": True,
                "typeDictionaryStatus": "ProPx_create_LvUpPx_upgrade_hypothesis",
                "notes": f"DB_Wpn.{field}; operation meaning remains provisional.",
            })
    return rows


def unlock_rows(connection: sqlite3.Connection, levels: list[dict[str, Any]],
                branches: dict[int, dict[str, Any]], matches: dict[int, dict[str, Any]],
                extracted_at: str, zip_hash: str, source_locator: str) -> list[dict[str, Any]]:
    by_weapon = {int(weapon["Wpn_ID"]): int(level_id)
                 for level_id, weapon in matches.items()}
    arenas = {int(row["Ara_ID"]): dict(row) for row in connection.execute("SELECT * FROM DB_Ara")}
    rows: list[dict[str, Any]] = []
    for relation in connection.execute("""
        SELECT a.Wpn_ID, a.Ara_ID, a.Type
        FROM DB_Ara_Wpn AS a
        JOIN DB_Wpn AS w ON w.Wpn_ID = a.Wpn_ID
        WHERE w.Wpn_Type_ID = 14
        ORDER BY a.Ara_ID, a.Wpn_ID, a.ID
    """):
        level_id = by_weapon[int(relation["Wpn_ID"])]
        level = next(level for level in levels if int(level["id_nivel"]) == level_id)
        branch = branches[int(level["id_arma"])]
        arena = arenas[int(relation["Ara_ID"])]
        rows.append({
            "weaponLevelId": level_id, "branchId": int(level["id_arma"]),
            "branchSlug": branch["kiranico_slug"], "weaponNameEn": level["nombre_en"],
            "weaponNameEs": level["nombre_es"], "upgradeLevel": int(level["nivel"]),
            "mhxxWeaponId": int(relation["Wpn_ID"]), "recordType": "arena_association_candidate",
            "recipeTypeRaw": "unknown", "operationCandidate": "arena_unlock_association",
            "materialId": "unknown", "materialNameEn": "unknown", "materialNameEs": "unknown",
            "quantity": "unknown", "unit": "unknown", "scrapReturn": "unknown", "price": "unknown",
            "arenaId": int(relation["Ara_ID"]), "arenaWeaponTierTypeRaw": str(relation["Type"]),
            "arenaLocationId": int(arena["Loc_ID"]), "arenaPlayerCount": int(arena["Player"]),
            "arenaTimeS": arena["TimeS"], "arenaTimeA": arena["TimeA"], "arenaTimeB": arena["TimeB"],
            "arenaMonsterIds": [int(arena[f"Mon{i}_ID"]) for i in range(1, 6)
                                if int(arena[f"Mon{i}_ID"]) >= 0],
            "source": SOURCE_NAME, "sourceVersion": VERSION_STATUS,
            "sourceLocator": source_locator, "sourceUrl": "unknown",
            "extractedAtUtc": extracted_at, "sourceArtifactSha256": zip_hash,
            "confidence": "approximate", "mhguVerificationStatus": "not_verified",
            "versionConflict": True, "typeDictionaryStatus": "arena_association_not_general_unlock_table",
            "notes": "Arena IDs and raw tier codes are retained; MHGU mission/rank/village unlock is unknown.",
        })
    return rows


def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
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
    extracted_at = datetime.now(timezone.utc).isoformat()
    source_locator = f"{args.zip.name}!{MEMBER}"
    branches_list, levels = load_canonical(args.db)
    branches = {int(branch["id_arma"]): branch for branch in branches_list}
    connection, _, zip_hash = load_mhxx(args.zip)
    try:
        matches, match_summary = match_mhxx_weapons(connection, levels)
        recipes = recipe_rows(connection, levels, branches, matches, extracted_at, zip_hash, source_locator)
        prices = price_rows(levels, branches, matches, extracted_at, zip_hash, source_locator)
        unlocks = unlock_rows(connection, levels, branches, matches, extracted_at, zip_hash, source_locator)
    finally:
        connection.close()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    paths = [args.output_dir / "EVIDENCIA_MHXX_RECETAS.csv",
             args.output_dir / "EVIDENCIA_MHXX_DESBLOQUEOS.csv",
             args.output_dir / "MANIFIESTO_MHXX.json"]
    if any(path.exists() for path in paths):
        raise FileExistsError("Las salidas MHXX ya existen; conserva la evidencia previa y usa otro directorio.")
    evidence_fields = [
        "weaponLevelId", "branchId", "branchSlug", "weaponNameEn", "weaponNameEs", "upgradeLevel",
        "mhxxWeaponId", "recordType", "recipeTypeRaw", "operationCandidate", "materialId",
        "materialNameEn", "materialNameEs", "quantity", "unit", "scrapReturn", "price",
        "arenaId", "arenaWeaponTierTypeRaw", "arenaLocationId", "arenaPlayerCount",
        "arenaTimeS", "arenaTimeA", "arenaTimeB", "arenaMonsterIds", "source", "sourceVersion",
        "sourceLocator", "sourceUrl", "extractedAtUtc", "sourceArtifactSha256", "confidence",
        "mhguVerificationStatus", "versionConflict", "typeDictionaryStatus", "notes",
    ]
    write_csv(paths[0], recipes + prices, evidence_fields)
    write_csv(paths[1], unlocks, evidence_fields)
    write_json(paths[2], {
        "schemaVersion": 1, "generatedAtUtc": extracted_at,
        "canonicalDatabaseSha256": EXPECTED_DB_SHA256,
        "zipSha256": zip_hash, "member": MEMBER, "memberSha256": EXPECTED_MEMBER_SHA256,
        "source": SOURCE_NAME, "sourceVersion": VERSION_STATUS,
        "typeDictionaryStatus": TYPE_STATUS, "match": match_summary,
        "recipeMaterialCandidateRows": len(recipes),
        "recipeTypeCounts": dict(sorted(Counter(row["recipeTypeRaw"] for row in recipes).items())),
        "priceCandidateRows": len(prices), "arenaAssociationCandidateRows": len(unlocks),
        "limitations": [
            "MHXX is a different game version; no row is marked as verified MHGU recipe or unlock.",
            "P/U operation labels and ProPx/LvUpPx price labels are hypotheses without a formal local dictionary.",
            "Arena associations do not provide a general weapon-to-mission/village/guild unlock map.",
            "Only aggregate evidence is exported; the local SQLite is read in memory and is not copied into the repository.",
        ],
    })
    print(json.dumps({"matched": match_summary["uniqueMatchedBowLevels"],
                      "recipeRows": len(recipes), "priceRows": len(prices),
                      "arenaRows": len(unlocks), "outputDir": str(args.output_dir)}, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--zip", type=Path, default=DEFAULT_ZIP)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results" / "external_mhxx")
    run(parser.parse_args())


if __name__ == "__main__":
    main()
