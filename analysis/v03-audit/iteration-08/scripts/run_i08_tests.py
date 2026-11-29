from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

I08 = Path(__file__).resolve().parents[1]
PROJECT = I08.parents[2]
AUDIT_ROOT = I08.parent
LOCAL_DB_DIR = I08.parents[3] / "DB"
SUITES = (
    ("base_audit", "analysis/v03-audit/tests", "test_damage_model_audit.py"),
    ("iteration_02", "analysis/v03-audit/iteration-02/tests", "test_audit_iteration_02.py"),
    ("iteration_04", "analysis/v03-audit/iteration-04/tests", "test_iteration_04.py"),
    ("iteration_05", "analysis/v03-audit/iteration-05/tests", "test_iteration_05.py"),
    ("iteration_06", "analysis/v03-audit/iteration-06/tests", "test_iteration_06.py"),
    ("iteration_07", "analysis/v03-audit/iteration-07/tests", "test_iteration_07.py"),
    ("iteration_08", "analysis/v03-audit/iteration-08/tests", "test_iteration_08.py"),
)


def run_suite(name: str, directory: str, pattern: str) -> dict:
    if name == "base_audit":
        code = (
            "import sys,unittest; from pathlib import Path; "
            f"sys.path.insert(0, {str(AUDIT_ROOT)!r}); "
            "import damage_model as dm; "
            f"dm.WEAPON_DB=Path({str(LOCAL_DB_DIR / 'mhgu_elemental_bow.sqlite')!r}); "
            f"dm.GEAR_DB=Path({str(LOCAL_DB_DIR / 'mhgu_armaduras_joyas.sqlite')!r}); "
            f"suite=unittest.defaultTestLoader.discover({directory!r}, pattern={pattern!r}); "
            "result=unittest.TextTestRunner(verbosity=2).run(suite); "
            "raise SystemExit(0 if result.wasSuccessful() else 1)"
        )
        command = [sys.executable, "-c", code]
        adjustment = "damage_model database constants redirected to existing read-only local DB directory"
    elif name == "iteration_04":
        scripts = PROJECT / directory / ".." / "scripts"
        code = (
            "import sys,unittest; from pathlib import Path; "
            f"sys.path.insert(0, {str(scripts)!r}); "
            "import run_iteration_04 as runner; "
            f"runner.WEAPON_DB=Path({str(LOCAL_DB_DIR / 'mhgu_elemental_bow.sqlite')!r}); "
            f"runner.GEAR_DB=Path({str(LOCAL_DB_DIR / 'mhgu_armaduras_joyas.sqlite')!r}); "
            f"suite=unittest.defaultTestLoader.discover({directory!r}, pattern={pattern!r}); "
            "result=unittest.TextTestRunner(verbosity=2).run(suite); "
            "raise SystemExit(0 if result.wasSuccessful() else 1)"
        )
        command = [sys.executable, "-c", code]
        adjustment = "runner database constants redirected to existing read-only local DB directory"
    else:
        command = [sys.executable, "-m", "unittest", "discover", "-s", directory, "-p", pattern, "-v"]
        adjustment = "PYTHONPATH includes audit root for historical damage_model import"
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(AUDIT_ROOT) + os.pathsep + environment.get("PYTHONPATH", "")
    started = time.monotonic()
    completed = subprocess.run(command, cwd=PROJECT, env=environment, text=True, encoding="utf-8",
                               errors="replace", stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
    output = completed.stdout
    ran = re.search(r"Ran (\d+) tests?", output)
    failures = re.search(r"failures=(\d+)", output)
    errors = re.search(r"errors=(\d+)", output)
    skipped = re.search(r"skipped=(\d+)", output)
    count = int(ran.group(1)) if ran else None
    failed = int(failures.group(1)) if failures else 0
    errored = int(errors.group(1)) if errors else 0
    skip_count = int(skipped.group(1)) if skipped else 0
    return {
        "suite": name, "command": command, "commandDisplay": json.dumps(command, ensure_ascii=False),
        "testsRun": count, "passed": count - failed - errored - skip_count if count is not None else None,
        "failed": failed, "errors": errored, "skipped": skip_count,
        "exitCode": completed.returncode, "elapsedSeconds": round(time.monotonic() - started, 3),
        "environmentAdjustment": adjustment, "output": output,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Ejecuta y registra regresiones históricas e I08.")
    parser.add_argument("--include-i08", action="store_true")
    parser.add_argument("--only-i08", action="store_true")
    args = parser.parse_args()
    suites = SUITES[-1:] if args.only_i08 else SUITES if args.include_i08 else SUITES[:-1]
    records = [run_suite(*suite) for suite in suites]
    document = {
        "schemaVersion": 1, "scope": "analysis/v03-audit/iteration-08",
        "executionStatus": "executed", "randomness": "none", "suites": records,
        "totalTestsRun": sum(row["testsRun"] or 0 for row in records),
        "totalPassed": sum(row["passed"] or 0 for row in records),
        "totalFailed": sum(row["failed"] + row["errors"] for row in records),
        "allExitCodesZero": all(row["exitCode"] == 0 for row in records),
    }
    output = I08 / ("REGISTRO_PRUEBAS_I08.json" if args.include_i08 or args.only_i08
                    else "REGISTRO_REGRESIONES_HISTORICAS_I08.json")
    output.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in document.items() if key != "suites"}, ensure_ascii=False))
    if not document["allExitCodesZero"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
