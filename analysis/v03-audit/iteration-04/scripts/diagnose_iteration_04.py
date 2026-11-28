from __future__ import annotations

import csv
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, median
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
ITERATION = SCRIPT_DIR.parent
PROJECT = ITERATION.parents[2]
sys.path.insert(0, str(SCRIPT_DIR))

import run_iteration_04 as runner

OUT = ITERATION / "results"
DETAIL = OUT / "ABLACIONES_DIAGNOSTICO_I04.csv"
SUMMARY = OUT / "RESUMEN_ABLACIONES_I04.csv"
MANIFEST = OUT / "MANIFIESTO_DIAGNOSTICO_I04.json"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv_atomic(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    fields = list(dict.fromkeys(key for row in rows for key in row))
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def percentile(values: list[float], quantile: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * quantile
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def stats(rows: list[dict[str, Any]]) -> dict[str, Any]:
    values = [float(row["elementVsRawPct"]) for row in rows if row["elementVsRawPct"] is not None]
    if not values:
        return {}
    physical = [
        (float(row["elementalPhysical60"]) - float(row["rawPhysical60"])) / float(row["rawTotal60"]) * 100
        for row in rows
    ]
    element = [
        (float(row["elementalDamage60"]) - float(row["rawElementDamage60"])) / float(row["rawTotal60"]) * 100
        for row in rows
    ]
    return {
        "n": len(values),
        "wins": sum(value > 0 for value in values),
        "winPct": round(sum(value > 0 for value in values) / len(values) * 100, 4),
        "meanPct": round(mean(values), 4),
        "medianPct": round(median(values), 4),
        "p10Pct": round(percentile(values, 0.10), 4),
        "p90Pct": round(percentile(values, 0.90), 4),
        "minimumPct": round(min(values), 4),
        "maximumPct": round(max(values), 4),
        "physicalContributionPP": round(mean(physical), 4),
        "elementContributionPP": round(mean(element), 4),
        "elementalElementSharePct": round(mean(
            float(row["elementalDamage60"]) / float(row["elementalTotal60"]) * 100 for row in rows
        ), 4),
    }


def grouped_stats(rows: list[dict[str, Any]], keys: tuple[str, ...]) -> list[dict[str, Any]]:
    groups: dict[tuple[Any, ...], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[tuple(row[key] for key in keys)].append(row)
    result = []
    for key, values in sorted(groups.items()):
        result.append({**dict(zip(keys, key)), **stats(values)})
    return result


def ablation_configs() -> dict[str, dict[str, Any]]:
    integral = runner.I03_INTEGRAL
    return {
        "I03_integral": dict(integral),
        "rawFactor_0.70": {**integral, "rawFactor": 0.70},
        "elementOffset_0.00": {**integral, "elementOffset": 0.00},
        "capacity_20": {**integral, "elementCoatingCapacity": 20},
        "coatingStrength_v03": {
            **integral,
            "elementCoating1Multiplier": 1.35,
            "elementCoating2Multiplier": 1.50,
        },
        "noElementCoatings": {**integral, "elementCoatingEnabled": False},
        "powerShotElement_1.00": {**integral, "powerShotElement": 1.00},
        "shotUpElement_1.00": {**integral, "shotUpElement": 1.00},
        "C4_original": {**integral, "retypeC4": False},
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    catalogs = runner.dm.load_catalogs(runner.WEAPON_DB, runner.GEAR_DB)
    csv_rows = runner.read_csv(runner.CSV_V03)
    pairs_data = json.loads(runner.PAIRS_V02.read_text(encoding="utf-8"))
    profile_pairs = {pair["profile"]: pair for pair in pairs_data["modeB"]["pairs"]}
    favorable = runner.all_catalog_hitzones(csv_rows, "C_catalogo_hitzones")
    if len(favorable) != 762:
        raise RuntimeError(f"Se esperaban 762 filas favorables; encontradas {len(favorable)}")

    existing = read_csv(DETAIL) if DETAIL.exists() else []
    completed = {row["package"] for row in existing}
    rows = existing
    for package_name, config in ablation_configs().items():
        if package_name in completed:
            print(f"Reutilizando checkpoint {package_name}", flush=True)
            continue
        print(f"Ejecutando ablación {package_name}", flush=True)
        package_rows = []
        for index, source in enumerate(favorable, start=1):
            pair = profile_pairs[source["profile"]]
            row = runner.make_comparison(
                source["profile"], source["profile"].split("/")[0], source["profile"].split("/")[1],
                pair["elemental"], pair["physical"], catalogs, int(source["monsterId"]),
                source["monster"], int(source["hitzoneId"]), source["part"], package_name, config,
                "favorable_hitzone", "G_builds", pair["equivalenceStatus"],
                bool(pair["sameUsedSlotBudget"]),
            )
            row["sourceElementHitzone"] = int(source["elementHitzone"])
            row["sourceShotHitzone"] = int(source["shotHitzone"])
            row["sourceWeaknessBand"] = source["weaknessBand"]
            package_rows.append(row)
            if index % 250 == 0:
                print(f"  {package_name}: {index}/762", flush=True)
        rows.extend(package_rows)
        write_csv_atomic(DETAIL, rows)
        print(f"Checkpoint guardado: {package_name}", flush=True)

    summaries = []
    for package_name in ablation_configs():
        package_rows = [row for row in rows if row["package"] == package_name]
        for dimension, keys in (
            ("overall", ()),
            ("family", ("family",)),
            ("profile", ("profile",)),
            ("weaknessBand", ("weaknessBand",)),
        ):
            for summary in grouped_stats(package_rows, keys):
                summaries.append({"package": package_name, "dimension": dimension, **summary})
    write_csv_atomic(SUMMARY, summaries)

    descriptive = grouped_stats(
        [row for row in rows if row["package"] == "I03_integral"],
        ("family", "weaknessBand"),
    )
    manifest = {
        "status": "diagnostic_estimates_not_recomp_runtime_measurements",
        "sourceCsvSha256": hashlib.sha256(runner.CSV_V03.read_bytes()).hexdigest(),
        "weaponDbSha256": hashlib.sha256(runner.WEAPON_DB.read_bytes()).hexdigest(),
        "gearDbSha256": hashlib.sha256(runner.GEAR_DB.read_bytes()).hexdigest(),
        "favorableRows": len(favorable),
        "ablationPackages": ablation_configs(),
        "detailRows": len(rows),
        "descriptiveFamilyBand": descriptive,
        "limitations": [
            "Single-hitzone favorable screen; every impact uses the same selected zone.",
            "Mode B builds preserve not_equivalent status and rarity gaps from Iteration 02.",
            "One-factor ablations isolate model sensitivity, not confirmed Recomp mechanics.",
            "No DPS, cadence, misses, observed trajectories or coating consumption measurements.",
        ],
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Guardadas {len(rows)} filas detalladas y {len(summaries)} filas de resumen", flush=True)


if __name__ == "__main__":
    main()
