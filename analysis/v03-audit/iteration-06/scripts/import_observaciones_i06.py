from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import statistics
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REQUIRED_COLUMNS = [
    "observationId", "testId", "observationGranularity", "repetition", "impactCount",
    "releasesRepresented", "observedAtUtc", "recompVersion", "recompBuildHash", "platform",
    "region", "gameUnmodified", "bowLevelId", "bowName", "branchId", "upgradeLevel",
    "displayedRaw", "displayedElement", "affinity", "buildId", "armorIdsJson", "jewelsJson",
    "activeSkillsJson", "skillsVerified", "monsterId", "monster", "hitzoneId", "part",
    "monsterState", "charge", "shotType", "shotLevel", "powerShot", "coating", "distance",
    "predictionId", "predictionSource", "predictionConfigSha256", "predictedTotal",
    "observedTotal", "evidencePath", "observationStatus",
]
REQUIRED_TEXT = [
    "observationId", "testId", "observationGranularity", "observedAtUtc", "recompVersion",
    "recompBuildHash", "platform", "region", "bowName", "buildId", "monster", "part",
    "monsterState", "shotType", "coating", "distance", "predictionId", "predictionSource",
    "evidencePath", "observationStatus",
]
REQUIRED_INTEGER = [
    "repetition", "impactCount", "releasesRepresented", "bowLevelId", "branchId",
    "upgradeLevel", "monsterId", "hitzoneId", "charge", "shotLevel",
]
REQUIRED_NUMBER = ["displayedRaw", "displayedElement", "affinity", "predictedTotal", "observedTotal"]
OPTIONAL_NUMBER = [
    "predictedPhysical", "predictedElemental", "observedPhysical", "observedElemental",
    "coatingCapacityBefore",
]
JSON_COLUMNS = {"armorIdsJson": dict, "jewelsJson": list, "activeSkillsJson": list}
SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")
COMPUTED_FIELDS = [
    "importStatus", "validationErrors", "absoluteDifference", "percentDifference",
    "physicalAbsoluteError", "physicalPercentError", "physicalMatchStatus",
    "elementalAbsoluteError", "elementalPercentError", "elementalMatchStatus",
    "totalMatchStatus", "componentMatchStatus",
]
SUMMARY_FIELDS = [
    "component", "observationCount", "pairedComponentCount", "unavailableCount", "MAE",
    "MAPE_pct", "meanSignedError", "meanSignedPercentError", "matchCount", "mismatchCount",
    "predictionZeroCount", "inconclusiveCount",
]
GROUP_FIELDS = [
    "groupType", "groupValue", "component", "observationCount", "pairedComponentCount",
    "unavailableCount", "MAE", "MAPE_pct", "meanSignedError", "meanSignedPercentError",
    "matchCount", "mismatchCount", "predictionZeroCount", "inconclusiveCount",
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        return list(reader.fieldnames or []), rows


def write_csv(path: Path, rows: list[dict[str, Any]], fieldnames: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in fieldnames})


def finite_number(value: str) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def integer(value: str) -> int | None:
    number = finite_number(value)
    if number is None or not number.is_integer():
        return None
    return int(number)


def boolean(value: str) -> bool | None:
    normalized = value.strip().lower()
    if normalized in {"true", "1", "yes", "si", "sí"}:
        return True
    if normalized in {"false", "0", "no"}:
        return False
    return None


def iso_timestamp(value: str) -> bool:
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def match_status(predicted: float, observed: float, absolute_tolerance: float,
                 relative_tolerance: float) -> tuple[str, float, float | None]:
    difference = observed - predicted
    percent = (difference / predicted * 100.0) if predicted != 0 else None
    if predicted == 0:
        status = "match_within_tolerance" if abs(difference) <= absolute_tolerance else "prediction_zero"
    elif abs(difference) <= absolute_tolerance or abs(percent) <= relative_tolerance:
        status = "match_within_tolerance"
    else:
        status = "mismatch"
    return status, difference, percent


def validate_row(row: dict[str, str], input_path: Path, duplicate: bool) -> tuple[list[str], dict[str, float | None]]:
    errors: list[str] = []
    numbers: dict[str, float | None] = {}
    if row.get("observationStatus", "").strip().lower() == "not_tested":
        return ["fila_no_ejecutada"], numbers
    if row.get("observationStatus", "").strip().lower() != "valid":
        errors.append("observationStatus_debe_ser_valid")
    for field in REQUIRED_TEXT:
        if not row.get(field, "").strip():
            errors.append(f"campo_obligatorio:{field}")
    for field in REQUIRED_INTEGER:
        value = integer(row.get(field, ""))
        if value is None:
            errors.append(f"entero_invalido:{field}")
        elif field in {"repetition", "impactCount", "releasesRepresented", "bowLevelId", "branchId",
                       "upgradeLevel", "monsterId", "hitzoneId", "charge", "shotLevel"} and value <= 0:
            errors.append(f"debe_ser_positivo:{field}")
    for field in REQUIRED_NUMBER + OPTIONAL_NUMBER:
        raw = row.get(field, "")
        value = finite_number(raw) if raw.strip() else None
        numbers[field] = value
        if field in REQUIRED_NUMBER and value is None:
            errors.append(f"numero_invalido:{field}")
        if raw.strip() and value is None:
            errors.append(f"numero_invalido:{field}")
        if value is not None and field not in {"affinity", "predictedTotal", "observedTotal",
                                               "predictedPhysical", "predictedElemental",
                                               "observedPhysical", "observedElemental"} and value < 0:
            errors.append(f"numero_negativo:{field}")
        if value is not None and field in {"predictedTotal", "observedTotal", "predictedPhysical",
                                           "predictedElemental", "observedPhysical", "observedElemental"} and value < 0:
            errors.append(f"numero_negativo:{field}")
    for field, expected in JSON_COLUMNS.items():
        raw = row.get(field, "")
        if not raw.strip():
            errors.append(f"campo_obligatorio:{field}")
            continue
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            errors.append(f"json_invalido:{field}")
            continue
        if not isinstance(parsed, expected):
            errors.append(f"tipo_json_invalido:{field}")
        elif field == "activeSkillsJson":
            for skill in parsed:
                if not isinstance(skill, dict) or integer(str(skill.get("treeId", ""))) is None \
                        or integer(str(skill.get("threshold", ""))) is None:
                    errors.append("activeSkillsJson_debe_contener_treeId_y_threshold")
                    break
    for field in ("gameUnmodified", "skillsVerified", "powerShot"):
        value = boolean(row.get(field, ""))
        if value is None:
            errors.append(f"booleano_invalido:{field}")
        elif field in {"gameUnmodified", "skillsVerified"} and not value:
            errors.append(f"requiere_true:{field}")
    if row.get("observationGranularity") not in {"impact", "impact_group", "sequence"}:
        errors.append("observationGranularity_invalida")
    if row.get("observationGranularity") == "impact" and not row.get("impactIndex", "").strip():
        errors.append("impactIndex_obligatorio_para_impact")
    if row.get("coating") not in {"none", "element1", "element2", "power1", "power2"}:
        errors.append("coating_invalido")
    if row.get("coating") != "none":
        capacity = integer(row.get("coatingCapacityBefore", ""))
        if capacity is None or capacity < 0:
            errors.append("coatingCapacityBefore_invalida")
    if not SHA256_RE.fullmatch(row.get("predictionConfigSha256", "").strip()):
        errors.append("predictionConfigSha256_debe_ser_sha256")
    if row.get("observedAtUtc", "").strip() and not iso_timestamp(row["observedAtUtc"]):
        errors.append("observedAtUtc_no_es_iso8601")
    evidence = row.get("evidencePath", "").strip()
    if evidence:
        path = Path(evidence)
        if not path.is_absolute():
            path = input_path.parent / path
        if not path.is_file():
            errors.append("evidencePath_no_existe")
    if duplicate:
        errors.append("observationId_duplicado")
    for prefix in ("predicted", "observed"):
        physical = numbers.get(f"{prefix}Physical")
        elemental = numbers.get(f"{prefix}Elemental")
        total = numbers.get(f"{prefix}Total")
        if physical is not None and elemental is not None and total is not None \
                and abs(physical + elemental - total) > max(1.0, abs(total) * 0.001):
            errors.append(f"{prefix}_componentes_no_suman_total")
    return errors, numbers


def component_result(row: dict[str, str], numbers: dict[str, float | None], component: str,
                     absolute_tolerance: float, relative_tolerance: float) -> dict[str, Any]:
    observed_key = "observedPhysical" if component == "physical" else "observedElemental"
    predicted_key = "predictedPhysical" if component == "physical" else "predictedElemental"
    observed = numbers.get(observed_key)
    predicted = numbers.get(predicted_key)
    if observed is None or predicted is None:
        return {
            "absolute": None, "percent": None, "status": "component_unavailable",
            "paired": False, "observed": observed, "predicted": predicted,
        }
    status, difference, percent = match_status(predicted, observed, absolute_tolerance, relative_tolerance)
    return {
        "absolute": difference, "percent": percent, "status": status, "paired": True,
        "observed": observed, "predicted": predicted,
    }


def metric_summary(rows: list[dict[str, Any]], component: str) -> dict[str, Any]:
    if component == "total":
        paired = [row for row in rows if row.get("_totalPaired")]
        values = [row["_totalAbsolute"] for row in paired]
        percentages = [row["_totalPercent"] for row in paired if row["_totalPercent"] is not None]
        statuses = [row["totalMatchStatus"] for row in paired]
    else:
        paired = [row for row in rows if row.get(f"_{component}Paired")]
        values = [row[f"_{component}Absolute"] for row in paired]
        percentages = [row[f"_{component}Percent"] for row in paired if row[f"_{component}Percent"] is not None]
        statuses = [row[f"{component}MatchStatus"] for row in paired]
    return {
        "component": component,
        "observationCount": len(rows),
        "pairedComponentCount": len(paired),
        "unavailableCount": len(rows) - len(paired),
        "MAE": statistics.mean(abs(value) for value in values) if values else None,
        "MAPE_pct": statistics.mean(abs(value) for value in percentages) if percentages else None,
        "meanSignedError": statistics.mean(values) if values else None,
        "meanSignedPercentError": statistics.mean(percentages) if percentages else None,
        "matchCount": statuses.count("match_within_tolerance"),
        "mismatchCount": statuses.count("mismatch"),
        "predictionZeroCount": statuses.count("prediction_zero"),
        "inconclusiveCount": len(rows) - len(paired),
    }


def process(input_path: Path, output_dir: Path, absolute_tolerance: float,
            relative_tolerance: float) -> dict[str, Any]:
    fieldnames, source_rows = read_csv(input_path)
    missing = [field for field in REQUIRED_COLUMNS if field not in fieldnames]
    if missing:
        raise ValueError("Columnas obligatorias ausentes: " + ", ".join(missing))
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(f"El directorio de salida no está vacío: {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)
    id_counts = Counter(row.get("observationId", "") for row in source_rows)
    output_rows: list[dict[str, Any]] = []
    valid_rows: list[dict[str, Any]] = []
    for source in source_rows:
        row = dict(source)
        errors, numbers = validate_row(row, input_path, id_counts[row.get("observationId", "")] > 1)
        if row.get("observationStatus", "").strip().lower() == "not_tested" and len(errors) == 1:
            row.update({
                "importStatus": "skipped_not_tested", "validationErrors": ";".join(errors),
                "totalMatchStatus": "not_tested", "componentMatchStatus": "not_tested",
            })
            output_rows.append(row)
            continue
        if errors:
            row.update({
                "importStatus": "invalid", "validationErrors": ";".join(errors),
                "totalMatchStatus": "inconclusive", "componentMatchStatus": "inconclusive",
            })
            output_rows.append(row)
            continue
        predicted_total = numbers["predictedTotal"]
        observed_total = numbers["observedTotal"]
        total_status, total_difference, total_percent = match_status(
            predicted_total, observed_total, absolute_tolerance, relative_tolerance
        )
        physical = component_result(row, numbers, "physical", absolute_tolerance, relative_tolerance)
        elemental = component_result(row, numbers, "elemental", absolute_tolerance, relative_tolerance)
        if physical["status"] == "component_unavailable" or elemental["status"] == "component_unavailable":
            component_status = "component_unavailable"
        elif physical["status"] == elemental["status"] == "match_within_tolerance":
            component_status = "match_within_tolerance"
        else:
            component_status = "mismatch"
        row.update({
            "importStatus": "valid", "validationErrors": "",
            "absoluteDifference": total_difference, "percentDifference": total_percent,
            "physicalAbsoluteError": physical["absolute"], "physicalPercentError": physical["percent"],
            "physicalMatchStatus": physical["status"],
            "elementalAbsoluteError": elemental["absolute"], "elementalPercentError": elemental["percent"],
            "elementalMatchStatus": elemental["status"],
            "totalMatchStatus": total_status, "componentMatchStatus": component_status,
            "_totalPaired": True, "_totalAbsolute": total_difference, "_totalPercent": total_percent,
            "_physicalPaired": physical["paired"], "_physicalAbsolute": physical["absolute"],
            "_physicalPercent": physical["percent"],
            "_elementalPaired": elemental["paired"], "_elementalAbsolute": elemental["absolute"],
            "_elementalPercent": elemental["percent"],
        })
        output_rows.append(row)
        valid_rows.append(row)
    write_csv(output_dir / "OBSERVACIONES_VALIDADAS.csv", output_rows, fieldnames + COMPUTED_FIELDS)
    summaries = [metric_summary(valid_rows, component) for component in ("physical", "elemental", "total")]
    write_csv(output_dir / "RESUMEN_ERRORES.csv", summaries, SUMMARY_FIELDS)
    group_rows = []
    for group_type, field in (("charge", "charge"), ("bow", "bowLevelId"), ("coating", "coating")):
        groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for row in valid_rows:
            groups[row.get(field, "")].append(row)
        for value, rows in sorted(groups.items()):
            for component in ("physical", "elemental", "total"):
                group_rows.append({
                    "groupType": group_type, "groupValue": value,
                    **metric_summary(rows, component),
                })
    write_csv(output_dir / "ERROR_POR_COMPONENTE.csv", summaries, SUMMARY_FIELDS)
    write_csv(output_dir / "ERROR_POR_CARGA.csv", [row for row in group_rows if row["groupType"] == "charge"], GROUP_FIELDS)
    write_csv(output_dir / "ERROR_POR_ARMA.csv", [row for row in group_rows if row["groupType"] == "bow"], GROUP_FIELDS)
    write_csv(output_dir / "ERROR_POR_RECUBRIMIENTO.csv", [row for row in group_rows if row["groupType"] == "coating"], GROUP_FIELDS)
    status_counts = Counter(row["importStatus"] for row in output_rows)
    output_names = [
        "OBSERVACIONES_VALIDADAS.csv", "RESUMEN_ERRORES.csv", "ERROR_POR_COMPONENTE.csv",
        "ERROR_POR_CARGA.csv", "ERROR_POR_ARMA.csv", "ERROR_POR_RECUBRIMIENTO.csv",
    ]
    summary = {
        "schemaVersion": 1,
        "createdAtUtc": datetime.now(timezone.utc).isoformat(),
        "inputPath": str(input_path.resolve()),
        "inputSha256": sha256(input_path),
        "absoluteTolerance": absolute_tolerance,
        "relativeTolerancePct": relative_tolerance,
        "sourceRows": len(source_rows),
        "validRows": status_counts.get("valid", 0),
        "invalidRows": status_counts.get("invalid", 0),
        "skippedNotTestedRows": status_counts.get("skipped_not_tested", 0),
        "status": "observations_imported_no_model_changes" if valid_rows else "no_valid_observations",
        "modelModified": False,
        "parametersModified": False,
        "outputHashes": {name: sha256(output_dir / name) for name in output_names},
        "summaries": summaries,
    }
    (output_dir / "RESUMEN_INGESTA.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--absolute-tolerance", type=float, default=1.0)
    parser.add_argument("--relative-tolerance", type=float, default=1.0)
    args = parser.parse_args()
    if args.absolute_tolerance < 0 or args.relative_tolerance < 0:
        raise SystemExit("Las tolerancias no pueden ser negativas.")
    summary = process(args.input, args.output_dir, args.absolute_tolerance, args.relative_tolerance)
    print(json.dumps({
        "validRows": summary["validRows"], "invalidRows": summary["invalidRows"],
        "skippedNotTestedRows": summary["skippedNotTestedRows"], "status": summary["status"],
        "outputDir": str(args.output_dir),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
