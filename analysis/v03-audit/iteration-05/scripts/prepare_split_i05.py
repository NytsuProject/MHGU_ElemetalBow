from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sqlite3
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parents[3]
AUDIT = PROJECT / "analysis" / "v03-audit"
I03 = AUDIT / "iteration-03"
I04 = AUDIT / "iteration-04"
DEFAULT_DB = Path("C:/Users/Mariana/Documents/SIMULADORELEMENTAL/DB/mhgu_elemental_bow.sqlite")
DEFAULT_OUTPUT_DIR = ROOT / "results"
SALT = "MHGU-I05-holdout-v1"
ELEMENTS = ("fuego", "agua", "hielo", "trueno", "dragon")
EXPECTED_UNEXPOSED = [43, 51, 61, 69, 72, 81, 85, 92, 93, 98, 105, 117, 125, 130]
EXPECTED_HASHES = {
    DEFAULT_DB: "533fc6dc97007f9a66f8099108c9c23630fedd979269b46fe4f5ffdfa6afd868",
    I03 / "results" / "comparaciones_paquetes_v3.csv":
        "5b18698800174798798813abb0534396cf47485b4b7db74007162b236d82a2d2",
    I04 / "results" / "RESULTADOS_PAQUETES_EFG.csv":
        "9a31ed7e5e7285a269c921300be3b427dbc60039a633c205d6b990f06e352239",
    I04 / "results" / "PARAMETROS_PAQUETES_EFG.json":
        "250ba92d2ffec5d5812a25143f8e9ba625eb7806a0a7e55d8596f83115a4b362",
}
EXPOSURE_FILES = (
    I03 / "results" / "comparaciones_paquetes_v3.csv",
    I03 / "results" / "comparacion_builds_progresion_v3.csv",
    I04 / "results" / "RESULTADOS_PAQUETES_EFG.csv",
    I04 / "results" / "ABLACIONES_DIAGNOSTICO_I04.csv",
    I04 / "results" / "ABLACIONES_I04.csv",
)
I04_PARAMETERS = I04 / "results" / "PARAMETROS_PAQUETES_EFG.json"
I04_CATALOG = I04 / "checkpoints" / "20261128T212235843522Z" / "PACKAGE_v03_baseline_catalog.csv"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def relative_path(path: Path) -> str:
    return path.resolve().relative_to(PROJECT.resolve()).as_posix()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_json(path: Path, document: dict[str, Any]) -> None:
    path.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def split_assignment(monster_id: int) -> tuple[str, int]:
    digest = hashlib.sha256(f"{SALT}:{monster_id}".encode("utf-8")).hexdigest()
    bucket = int(digest[:8], 16) % 5
    return ("validation" if bucket == 0 else "calibration"), bucket


def weakness_band(value: int) -> str:
    if value >= 30:
        return "muy_alta"
    if value >= 20:
        return "clara"
    if value >= 15:
        return "moderada"
    return "fuera_de_favorable"


def load_canonical_monsters(db_path: Path) -> tuple[list[dict[str, Any]], dict[int, int], dict[int, int]]:
    connection = sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    try:
        monsters = [dict(row) for row in connection.execute(
            "SELECT * FROM monstruos ORDER BY id_monstruo"
        )]
        favorable_counts: Counter[int] = Counter()
        visible_counts: Counter[int] = Counter()
        for zone in connection.execute(
            "SELECT id_monstruo,disparo,fuego,agua,hielo,trueno,dragon FROM monstruo_hitzonas "
            "WHERE estado_tabla='A' AND nombre_resuelto=1 AND es_slot_interno=0"
        ):
            monster_id = int(zone["id_monstruo"])
            visible_counts[monster_id] += 1
            if int(zone["disparo"] or 0) < 45:
                continue
            for column in ELEMENTS:
                if int(zone[column] or 0) >= 15:
                    favorable_counts[monster_id] += 1
    finally:
        connection.close()
    if len(monsters) != 130:
        raise RuntimeError(f"Se esperaban 130 monstruos canónicos, obtenidos {len(monsters)}.")
    return monsters, dict(favorable_counts), dict(visible_counts)


def collect_exposure() -> tuple[dict[int, Counter[str]], list[dict[str, str]], dict[str, str]]:
    exposure: dict[int, Counter[str]] = {}
    rows_by_file: list[dict[str, str]] = []
    hashes: dict[str, str] = {}
    for path in EXPOSURE_FILES:
        rows = read_csv(path)
        counts: Counter[int] = Counter()
        for row in rows:
            monster_id = int(row["monsterId"])
            counts[monster_id] += 1
            exposure.setdefault(monster_id, Counter())[relative_path(path)] += 1
        rows_by_file.append({"path": relative_path(path), "rows": str(len(rows)),
                             "distinctMonsters": str(len(counts))})
        hashes[relative_path(path)] = sha256_file(path)
    return exposure, rows_by_file, hashes


def build_split(db_path: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    for path, expected in EXPECTED_HASHES.items():
        actual = sha256_file(path)
        if actual != expected:
            raise RuntimeError(f"Hash no verificado para {relative_path(path)}: {actual}")
    parameters = json.loads(I04_PARAMETERS.read_text(encoding="utf-8"))
    protocol = parameters["trainingProtocol"]
    i04_calibration = {int(value) for value in protocol["calibrationMonsterIds"]}
    i04_validation = {int(value) for value in protocol["validationMonsterIds"]}
    eligible_ids = sorted(i04_calibration | i04_validation)
    if i04_calibration & i04_validation:
        raise RuntimeError("Las particiones I04 se solapan.")

    exposure, exposure_files, input_hashes = collect_exposure()
    catalog_rows = read_csv(I04_CATALOG)
    pool_counts: dict[tuple[int, str], int] = Counter()
    for row in catalog_rows:
        pool_counts[(int(row["monsterId"]), row["scenario"])] += 1
    if sum(value for (_, scenario), value in pool_counts.items() if scenario == "favorable_hitzone") != 762:
        raise RuntimeError("El catálogo I04 no contiene las 762 filas favorables esperadas.")
    if sum(value for (_, scenario), value in pool_counts.items() if scenario == "neutral_resistant_hitzone") != 900:
        raise RuntimeError("El catálogo I04 no contiene las 900 filas neutrales esperadas.")

    monsters, canonical_favorable, visible_counts = load_canonical_monsters(db_path)
    monster_names = {int(row["id_monstruo"]): str(row["nombre_es"]) for row in monsters}
    if not set(eligible_ids) <= set(monster_names):
        raise RuntimeError("La población I04 contiene identificadores ausentes de la base canónica.")

    records: list[dict[str, Any]] = []
    for monster in monsters:
        monster_id = int(monster["id_monstruo"])
        assignment, bucket = split_assignment(monster_id)
        if monster_id not in eligible_ids:
            assignment = "not_in_i04_evaluation_population"
        source_counts = exposure.get(monster_id, Counter())
        source_row_count = sum(source_counts.values())
        favorable_pool = pool_counts[(monster_id, "favorable_hitzone")]
        neutral_pool = pool_counts[(monster_id, "neutral_resistant_hitzone")]
        truly_unexposed = source_row_count == 0
        records.append({
            "monsterId": monster_id,
            "monster": monster["nombre_es"],
            "isLargeMonster": bool(monster["es_monstruo_grande"]),
            "hasCombatData": bool(monster["tiene_datos_combate"]),
            "visibleActiveHitzones": visible_counts.get(monster_id, 0),
            "canonicalFavorableMatchupRows": canonical_favorable.get(monster_id, 0),
            "i04FavorablePoolRows": favorable_pool,
            "i04NeutralPoolRows": neutral_pool,
            "i03ExposureRows": sum(count for path, count in source_counts.items() if path.startswith("analysis/v03-audit/iteration-03/")),
            "i04ExposureRows": sum(count for path, count in source_counts.items() if path.startswith("analysis/v03-audit/iteration-04/")),
            "historicalExposureStatus": "unexposed" if truly_unexposed else "exposed",
            "i03ComparacionesPaquetesRows": source_counts.get(relative_path(EXPOSURE_FILES[0]), 0),
            "i03ProgresionRows": source_counts.get(relative_path(EXPOSURE_FILES[1]), 0),
            "i04ResultadosRows": source_counts.get(relative_path(EXPOSURE_FILES[2]), 0),
            "i04AblacionesDiagnosticoRows": source_counts.get(relative_path(EXPOSURE_FILES[3]), 0),
            "i04AblacionesRows": source_counts.get(relative_path(EXPOSURE_FILES[4]), 0),
            "i04Split": "calibration" if monster_id in i04_calibration else "validation" if monster_id in i04_validation else "not_in_i04_population",
            "i05Split": assignment,
            "i05Sha256Bucket": bucket,
            "i05FavorablePoolRows": favorable_pool if assignment in {"calibration", "validation"} else 0,
            "genuinelyUnseenFavorableRow": truly_unexposed and canonical_favorable.get(monster_id, 0) > 0,
            "evaluationNote": (
                "sin cobertura favorable canónica" if canonical_favorable.get(monster_id, 0) == 0 else
                "holdout I05 con monstruo ya observado" if truly_unexposed is False and assignment == "validation" else
                "calibración I05" if assignment == "calibration" else
                "fuera de la población de evaluación I04"
            ),
        })

    calibration_ids = [int(row["monsterId"]) for row in records if row["i05Split"] == "calibration"]
    validation_ids = [int(row["monsterId"]) for row in records if row["i05Split"] == "validation"]
    unexposed_ids = sorted(int(row["monsterId"]) for row in records
                           if row["historicalExposureStatus"] == "unexposed" and row["i05Split"] in {"calibration", "validation"})
    unseen_validation_ids = sorted(int(row["monsterId"]) for row in records
                                   if row["historicalExposureStatus"] == "unexposed" and row["i05Split"] == "validation")
    unseen_favorable_validation_ids = sorted(int(row["monsterId"]) for row in records
                                             if row["historicalExposureStatus"] == "unexposed"
                                             and row["i05Split"] == "validation"
                                             and row["canonicalFavorableMatchupRows"] > 0)
    if unexposed_ids != EXPECTED_UNEXPOSED:
        raise RuntimeError(f"Los monstruos inéditos cambiaron: {unexposed_ids}")
    if unseen_favorable_validation_ids:
        raise RuntimeError("Apareció validación favorable inédita; revisar el predeclaro antes de calibrar.")

    source_inputs = [{"path": relative_path(path), "sha256": sha256_file(path)}
                     for path in (*EXPOSURE_FILES, I04_PARAMETERS, I04_CATALOG, db_path)]
    source_inputs.sort(key=lambda item: item["path"])
    manifest = {
        "schemaVersion": 1,
        "status": "predeclared_before_i05_calibration",
        "createdAtUtc": datetime.now(timezone.utc).isoformat(),
        "split": {
            "salt": SALT,
            "algorithm": "SHA-256 of salt:monsterId; validation when first 8 hex digits modulo 5 equal 0",
            "unit": "whole monster; all hitzones and scenarios remain in the same partition",
            "population": "union of I04 calibrationMonsterIds and validationMonsterIds",
            "eligibleMonsterCount": len(eligible_ids),
            "calibrationMonsterIds": calibration_ids,
            "validationMonsterIds": validation_ids,
            "calibrationMonsterCount": len(calibration_ids),
            "validationMonsterCount": len(validation_ids),
        },
        "historicalExposure": {
            "definition": "any result row in the five listed I03/I04 CSV files",
            "exposedMonsterIds": sorted(int(row["monsterId"]) for row in records if row["historicalExposureStatus"] == "exposed"),
            "exposedMonsterCount": sum(row["historicalExposureStatus"] == "exposed" for row in records),
            "previouslyUnexposedEligibleMonsterIds": unexposed_ids,
            "previouslyUnexposedEligibleMonsterCount": len(unexposed_ids),
            "unexposedValidationMonsterIds": unseen_validation_ids,
            "unexposedValidationFavorableMonsterIds": unseen_favorable_validation_ids,
            "genuinelyUnseenFavorableValidationExists": bool(unseen_favorable_validation_ids),
            "sourceFiles": exposure_files,
        },
        "matchupPools": {
            "i04FavorableCatalogRows": 762,
            "i04NeutralCatalogRows": 900,
            "i04FavorableCatalogDistinctMonsters": len({int(row["monsterId"]) for row in catalog_rows if row["scenario"] == "favorable_hitzone"}),
            "i05CalibrationFavorableRows": sum(row["i05FavorablePoolRows"] for row in records if row["i05Split"] == "calibration"),
            "i05ValidationFavorableRows": sum(row["i05FavorablePoolRows"] for row in records if row["i05Split"] == "validation"),
            "canonicalFavorableMatchupRows": sum(canonical_favorable.values()),
            "canonicalFavorableDistinctMonsters": len(canonical_favorable),
            "unexposedMonstersWithCanonicalFavorableRows": sorted(
                int(row["monsterId"]) for row in records
                if row["historicalExposureStatus"] == "unexposed" and row["canonicalFavorableMatchupRows"] > 0
            ),
        },
        "holdoutInterpretation": (
            "I05 uses a new monster partition, but no validation monster is both historically unexposed and "
            "capable of a favorable elemental matchup under the existing filters. This is not a genuinely "
            "unseen favorable validation set."
        ),
        "targetBands": {"moderada": [5.0, 12.0], "clara": [10.0, 20.0], "muy_alta": [15.0, 25.0]},
        "sourceInputs": source_inputs,
        "integrityChecks": {
            "canonicalMonsterCount": len(records),
            "eligiblePartitionsDisjoint": not bool(i04_calibration & i04_validation),
            "i05PartitionsDisjoint": not bool(set(calibration_ids) & set(validation_ids)),
            "i05PartitionCoversEligiblePopulation": set(calibration_ids + validation_ids) == set(eligible_ids),
            "unexposedEligibleMonsterCountMatches": unexposed_ids == EXPECTED_UNEXPOSED,
            "noGenuinelyUnseenFavorableValidation": not bool(unseen_favorable_validation_ids),
        },
    }
    input_hashes.update({relative_path(path): sha256_file(path)
                         for path in (I04_PARAMETERS, I04_CATALOG, db_path)})
    return manifest, records


def main() -> None:
    parser = argparse.ArgumentParser(description="Predeclara el split de monstruos de Iteración 05.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    args = parser.parse_args()
    split_path = args.output_dir / "SPLIT_I05.json"
    exposure_path = args.output_dir / "EXPOSICION_MONSTRUOS_I05.csv"
    if split_path.exists() or exposure_path.exists():
        raise RuntimeError("El split I05 ya existe; no se sobrescribirá la predeclaración.")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    manifest, records = build_split(args.db)
    write_json(split_path, manifest)
    write_csv(exposure_path, records)
    print(f"Split I05: {manifest['split']['calibrationMonsterCount']} calibración / "
          f"{manifest['split']['validationMonsterCount']} validación", flush=True)
    print(f"Monstruos inéditos: {manifest['historicalExposure']['previouslyUnexposedEligibleMonsterCount']}; "
          "validación favorable genuinamente inédita: no", flush=True)


if __name__ == "__main__":
    main()
