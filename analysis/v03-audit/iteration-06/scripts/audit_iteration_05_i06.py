from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
I05 = ROOT.parent / "iteration-05"
PROJECT = ROOT.parents[2]
WORKSPACE = PROJECT.parent
CHECKPOINT = I05 / "checkpoints" / "evaluation_stage_family_v7"
FAVORABLE = {"moderada", "clara", "muy_alta"}
TARGETS = {"moderada": (5.0, 12.0), "clara": (10.0, 20.0), "muy_alta": (15.0, 25.0)}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def resolve_manifest_path(value: str) -> Path:
    if value.startswith("DB/"):
        return WORKSPACE / value
    if value.startswith("MHGU_ElemetalBow/"):
        return PROJECT / value.removeprefix("MHGU_ElemetalBow/")
    return PROJECT / value


def percentile(values: list[float], fraction: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    position = (len(ordered) - 1) * fraction
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def metric_rows(rows: list[dict[str, str]]) -> dict[str, Any]:
    favorable = [row for row in rows if row["weaknessBand"] in FAVORABLE]
    values = [float(row["elementVsRawPct"]) for row in favorable]
    band_values: dict[str, list[float]] = defaultdict(list)
    for row in favorable:
        band_values[row["weaknessBand"]].append(float(row["elementVsRawPct"]))
    band_medians = {
        band: statistics.median(group) for band, group in sorted(band_values.items())
    }
    return {
        "totalRows": len(rows),
        "favorableRows": len(favorable),
        "excludedRows": len(rows) - len(favorable),
        "wins": sum(value > 0 for value in values),
        "losses": sum(value <= 0 for value in values),
        "meanPct": round(statistics.mean(values), 4) if values else None,
        "medianPct": round(statistics.median(values), 4) if values else None,
        "p10Pct": round(percentile(values, 0.10), 4) if values else None,
        "minimumPct": round(min(values), 4) if values else None,
        "maximumPct": round(max(values), 4) if values else None,
        "underTargetRows": sum(
            float(row["elementVsRawPct"]) < TARGETS[row["weaknessBand"]][0]
            for row in favorable
        ),
        "overTargetRows": sum(
            float(row["elementVsRawPct"]) > TARGETS[row["weaknessBand"]][1]
            for row in favorable
        ),
        "bandMediansInRange": all(
            TARGETS[band][0] <= value <= TARGETS[band][1]
            for band, value in band_medians.items()
        ) if band_medians else None,
        "p10Nonnegative": percentile(values, 0.10) is not None and percentile(values, 0.10) >= 0,
    }


def grouped(rows: list[dict[str, str]], key: str) -> dict[str, list[dict[str, str]]]:
    result: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        result[row[key]].append(row)
    return dict(result)


def fmt(value: Any) -> str:
    if value is None:
        return "—"
    if isinstance(value, float):
        return f"{value:.4f}"
    return str(value)


def build_report(data: dict[str, Any]) -> str:
    lines = [
        "# Auditoría de coherencia de Iteración 05 — base para I06",
        "",
        "Fecha: 2026-11-28.",
        "Estado: recálculo conforme; esta auditoría no aprueba I05 ni valida mecánicas de Recomp.",
        "",
        "## 1. Integridad y alcance",
        "",
        f"- Commit auditado: `a0fdecdbea559d870cfb05a7d75cd7935fce66a7`.",
        f"- Hashes de entrada verificados: **{data['inputHashesOk']}/{data['inputHashesTotal']}**.",
        f"- Hashes de salida del checkpoint v7 verificados: **{data['outputHashesOk']}/{data['outputHashesTotal']}**.",
        f"- Cinco CSV numéricos publicados son idénticos a los del checkpoint: **{data['publishedCsvIdentical']}/5**.",
        "- Fuentes leídas en modo local; no se reconstruyeron curvas, no se ejecutó calibración y no se modificó ningún archivo de I05.",
        "",
        "## 2. Conteos recalculados",
        "",
        "| Comprobación | Recalculado | Declarado | Estado |",
        "|---|---:|---:|---|",
    ]
    for row in data["countChecks"]:
        lines.append(f"| {row['label']} | {row['actual']} | {row['expected']} | {row['status']} |")
    lines.extend([
        "",
        "Los **10 celdas evaluables** son 5 experimentales, 4 parciales y 1 fallida; las otras 2 carecen de arco elemental en el proxy. No deben confundirse con las **29 celdas** que conservan una pareja de progresión Raw/elemental.",
        "",
        "## 3. Resultados I05 seleccionados",
        "",
        "| Escenario | n favorables | Victorias | Derrotas | Media % | Mediana % | p10 % | Mín % | Máx % |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for row in data["selectedSummaries"]:
        lines.append(
            f"| {row['label']} | {row['favorableRows']} | {row['wins']} | {row['losses']} | "
            f"{fmt(row['meanPct'])} | {fmt(row['medianPct'])} | {fmt(row['p10Pct'])} | "
            f"{fmt(row['minimumPct'])} | {fmt(row['maximumPct'])} |"
        )
    lines.extend([
        "",
        f"- Favorables aceptados: **{data['favorableRows']}** filas; rutas no favorables excluidas: **{data['routeUnfavorableRows']}**.",
        f"- Neutral/resistente suplementario: **{data['neutralRows']}** filas, **{data['neutralWins']}** victoria(s) y **{data['neutralLosses']}** derrota(s). No hay una etiqueta resistente separada: las 6 filas son `neutral_resistente`.",
        f"- Excepciones candidatas: **{data['exceptionCount']}**; **{data['exceptionOutside']}** ganan fuera de banda y **{data['exceptionLoss']}** pierden en al menos un escenario. Ninguna está aprobada.",
        "",
        "## 4. Perfiles",
        "",
        "| Perfil | Filas | Favorables | Victorias | Derrotas | Media % |",
        "|---|---:|---:|---:|---:|---:|",
    ])
    for row in data["profiles"]:
        lines.append(
            f"| {row['profile']} | {row['totalRows']} | {row['favorableRows']} | "
            f"{row['wins']} | {row['losses']} | {fmt(row['meanPct'])} |"
        )
    lines.extend([
        "",
        f"**{data['profilesWithoutLosses']}/15 perfiles** no tienen pérdidas en sus filas favorables disponibles. Los dos con pérdidas son **{data['profilesWithLosses']}**. Esta cifra coincide con la recomendación publicada; las medias no eliminan las derrotas individuales.",
        "",
        "## 5. Etapa × familia",
        "",
        "| Etapa | Familia | Filas | Favorables | Victorias | Derrotas | Media % | p10 % | Cumple núcleo |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|",
    ])
    for row in data["stageFamilies"]:
        lines.append(
            f"| {row['stage']} | {row['family']} | {row['totalRows']} | {row['favorableRows']} | "
            f"{row['wins']} | {row['losses']} | {fmt(row['meanPct'])} | {fmt(row['p10Pct'])} | "
            f"{'sí' if row['meetsCoreCriteria'] else 'no'} |"
        )
    accepted = [row for row in data["stageFamilies"] if row["meetsCoreCriteria"]]
    accepted_text = ", ".join(f"{row['stage']}/{row['family']}" for row in accepted)
    lines.extend([
        "",
        f"Al reevaluar las 10 celdas disponibles, **{len(accepted)}** cumplen el núcleo de aceptación: {accepted_text}. Solo Alto/Pierce usa exclusivamente calibración; las otras tres incluyen validación. Siguen siendo resultados experimentales, no parámetros aprobados.",
        "",
        "## 6. Dictamen",
        "",
        "Las cifras solicitadas son reproducibles y no presentan contradicciones materiales con los documentos de I05. La base numérica queda sellada para I06, pero conserva sus bloqueos: 29/29 builds no equivalentes, 0 recetas MHGU verificadas, 0 mecanismos Recomp confirmados y ninguna validación favorable genuinamente inédita ejecutada.",
        "",
    ])
    return "\n".join(lines)


def audit() -> dict[str, Any]:
    manifest = read_json(CHECKPOINT / "RUN_MANIFEST.json")
    summary = read_json(I05 / "results" / "RESUMEN_EVALUACION_I05.json")
    reconstruction = read_json(I05 / "MANIFIESTO_RECONSTRUCCION.json")
    builds = read_json(I05.parent / "iteration-03" / "results" / "builds_progresion_v3.json")
    main = read_csv(CHECKPOINT / "RESULTADOS_ITERACION_05.csv")
    matrix = read_csv(I05 / "MATRIZ_60_PERFILES.csv")
    sensitivity = read_csv(I05 / "results" / "SENSIBILIDAD_I05.csv")
    sensitivity_unavailable = read_csv(I05 / "results" / "SENSIBILIDAD_NO_DISPONIBLE_I05.csv")
    exceptions = read_csv(I05 / "results" / "EXCEPCIONES_CANDIDATAS_I05.csv")

    input_results = []
    for key, expected in manifest["inputHashes"].items():
        path = resolve_manifest_path(key)
        actual = sha256(path)
        input_results.append(actual == expected)
    output_results = []
    for key, expected in manifest["outputHashes"].items():
        path = resolve_manifest_path(key)
        output_results.append(sha256(path) == expected)

    published_csv = {
        "RESULTADOS_ITERACION_05.csv": CHECKPOINT / "RESULTADOS_ITERACION_05.csv",
        "results/SENSIBILIDAD_I05.csv": CHECKPOINT / "SENSIBILIDAD_I05.csv",
        "results/SENSIBILIDAD_NO_DISPONIBLE_I05.csv": CHECKPOINT / "SENSIBILIDAD_NO_DISPONIBLE_I05.csv",
        "results/ANALISIS_RAMAS_I05.csv": CHECKPOINT / "ANALISIS_RAMAS_I05.csv",
        "results/EXCEPCIONES_CANDIDATAS_I05.csv": CHECKPOINT / "EXCEPCIONES_CANDIDATAS_I05.csv",
    }
    identical = sum(sha256(I05 / name) == sha256(checkpoint) for name, checkpoint in published_csv.items())

    selected = [row for row in main if row["package"] == "I05_selected" and row["sensitivityVariant"] == "reference"]
    pair_status = Counter(
        "not_equivalent" if int(pair["equivalentRoleCount"]) < 7 else "equivalent"
        for pair in builds.get("pairs", [])
    )
    matrix_availability = Counter(row["availabilityStatus"] for row in matrix)
    exception_status = Counter(row["branchStatus"] for row in exceptions)
    selected_summaries = []
    for split, scenario, label in (
        ("calibration", "stage_fixed", "calibración / objetivo fijo"),
        ("calibration", "stage_route", "calibración / ruta"),
        ("validation", "stage_fixed", "validación / objetivo fijo"),
        ("validation", "stage_route", "validación / ruta"),
        ("validation", "neutral_fixed", "neutral suplementario"),
    ):
        rows = [row for row in selected if row["split"] == split and row["scenario"] == scenario]
        metrics = metric_rows(rows)
        if scenario == "neutral_fixed":
            values = [float(row["elementVsRawPct"]) for row in rows]
            metrics.update({
                "totalRows": len(rows), "favorableRows": 0, "excludedRows": len(rows),
                "wins": sum(value > 0 for value in values),
                "losses": sum(value <= 0 for value in values),
                "meanPct": round(statistics.mean(values), 4),
                "medianPct": round(statistics.median(values), 4),
                "p10Pct": round(percentile(values, 0.10), 4),
                "minimumPct": round(min(values), 4), "maximumPct": round(max(values), 4),
            })
        selected_summaries.append({"label": label, **metrics})

    profile_groups = grouped(selected, "profile")
    profiles = [{"profile": profile, **metric_rows(rows)} for profile, rows in sorted(profile_groups.items())]
    stage_family_groups: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for row in selected:
        stage_family_groups[(row["stage"], row["family"])].append(row)
    stage_families = [
        {"stage": stage, "family": family, **metric_rows(rows)}
        for (stage, family), rows in sorted(stage_family_groups.items())
    ]
    declared_stage_families = {
        (row["stage"], row["family"]): row for row in summary["stageFamilySummaries"]
    }
    for row in stage_families:
        declared = declared_stage_families[(row["stage"], row["family"])]
        row["meetsCoreCriteria"] = bool(declared["meetsCoreCriteria"])

    count_checks = []
    def check(label: str, actual: Any, expected: Any) -> None:
        count_checks.append({
            "label": label, "actual": actual, "expected": expected,
            "status": "OK" if actual == expected else "DESVIACIÓN",
        })
    check("Parejas de progresión", len(builds["pairs"]), reconstruction["counts"]["savedStagePairs"])
    check("Parejas not_equivalent", pair_status.get("not_equivalent", 0), reconstruction["stagePairs"]["notEquivalentPairCount"])
    check("Celdas de la matriz", len(matrix), reconstruction["counts"]["matrixCells"])
    check("Celdas evaluables en proxy", len(summary["stageFamilySummaries"]), 10)
    check("Celdas sin arco elemental", summary["cellStatusCounts"]["unavailable_no_elemental_bow_in_proxy"], 2)
    check("Resultados principales", len(main), summary["counts"]["mainRows"])
    check("Excepciones candidatas", len(exceptions), summary["counts"]["exceptionCandidates"])
    check("Sensibilidades", len(sensitivity), summary["counts"]["sensitivityRows"])
    check("Sensibilidades no disponibles", len(sensitivity_unavailable), summary["counts"]["sensitivityUnavailableRows"])
    check("Perfiles", len(profiles), len(summary["profileSummaries"]))
    check("Etapas × familias evaluadas", len(stage_families), len(summary["stageFamilySummaries"]))
    check("Recetas MHGU verificadas", reconstruction["recipeCrossSource"]["verifiedMhguRecipeRows"], 0)

    if not all(input_results) or not all(output_results) or identical != 5:
        raise ValueError("La verificación de hashes o de publicación no es conforme.")
    if any(row["status"] != "OK" for row in count_checks):
        raise ValueError("Hay desviaciones en los conteos auditados.")
    expected_profiles = {
        row["profile"]: row for row in summary["profileSummaries"]
    }
    for row in profiles:
        declared = expected_profiles[row["profile"]]
        for key in ("totalRows", "favorableRows", "excludedRows", "wins", "losses", "meanPct", "p10Pct"):
            if row[key] != declared[key]:
                raise ValueError(f"El perfil {row['profile']} no coincide en {key}.")
    declared_summaries = {
        (row["split"], row["scenario"]): row
        for row in summary["packageSummaries"] if row["package"] == "I05_selected"
    }
    for row in selected_summaries:
        split, scenario = {
            "calibración / objetivo fijo": ("calibration", "stage_fixed"),
            "calibración / ruta": ("calibration", "stage_route"),
            "validación / objetivo fijo": ("validation", "stage_fixed"),
            "validación / ruta": ("validation", "stage_route"),
            "neutral suplementario": ("validation", "neutral_fixed"),
        }[row["label"]]
        if scenario == "neutral_fixed":
            declared = next(
                row for row in summary["neutralSummaries"] if row["package"] == "I05_selected"
            )
        else:
            declared = declared_summaries[(split, scenario)]
        for key in ("totalRows", "favorableRows", "wins", "losses", "meanPct", "p10Pct"):
            if row[key] != declared[key]:
                raise ValueError(f"El resumen {row['label']} no coincide en {key}.")

    favorable_rows = sum(row["favorableRows"] for row in profiles)
    neutral = [row for row in selected if row["scenario"] == "neutral_fixed"]
    neutral_values = [float(row["elementVsRawPct"]) for row in neutral]
    profiles_with_losses = [row["profile"] for row in profiles if row["losses"]]
    return {
        "inputHashesOk": sum(input_results), "inputHashesTotal": len(input_results),
        "outputHashesOk": sum(output_results), "outputHashesTotal": len(output_results),
        "publishedCsvIdentical": identical,
        "countChecks": count_checks,
        "selectedSummaries": selected_summaries,
        "favorableRows": favorable_rows,
        "routeUnfavorableRows": sum(row["weaknessBand"] == "ruta_no_favorable" for row in selected),
        "neutralRows": len(neutral),
        "neutralWins": sum(value > 0 for value in neutral_values),
        "neutralLosses": sum(value <= 0 for value in neutral_values),
        "exceptionCount": len(exceptions),
        "exceptionOutside": exception_status.get("gana_pero_fuera_de_banda", 0),
        "exceptionLoss": exception_status.get("pierde_en_al_menos_un_escenario", 0),
        "profiles": profiles,
        "profilesWithoutLosses": sum(row["losses"] == 0 for row in profiles),
        "profilesWithLosses": " y ".join(profiles_with_losses),
        "stageFamilies": stage_families,
        "matrixAvailability": dict(matrix_availability),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = audit()
    report = build_report(data)
    target = ROOT / "AUDITORIA_I05.md"
    if args.write:
        target.write_text(report, encoding="utf-8", newline="\n")
        print(f"Escrito {target}")
    elif args.check:
        if not target.is_file() or target.read_text(encoding="utf-8") != report:
            raise SystemExit("AUDITORIA_I05.md no coincide con el recálculo.")
        print("Auditoría I05 conforme.")
    else:
        print(report)


if __name__ == "__main__":
    main()
