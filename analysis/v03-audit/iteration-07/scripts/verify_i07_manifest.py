from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

I07 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(I07 / "scripts"))
import i07_common as common

MANIFEST = I07 / "MANIFEST_HASHES_I07.json"
REQUIRED = (
    "AUDITORIA_I06.md", "MODELO_SIMULACION_I07.md", "SUPUESTOS_Y_LIMITACIONES_I07.md",
    "ESCENARIOS_SIMULACION_I07.csv", "RESULTADOS_SIMULACION_I07.csv",
    "RESUMEN_POR_ETAPA_FAMILIA_I07.csv", "RESUMEN_POR_ELEMENTO_I07.csv",
    "RESUMEN_POR_PERFIL_I07.csv", "COMPARACIONES_RAW_ELEMENTAL_I07.csv",
    "SENSIBILIDAD_PARAMETROS_I07.csv", "COMPARACION_PAQUETES_I07.csv",
    "PARAMETROS_CANDIDATO_A_I07.json", "PARAMETROS_CANDIDATO_B_I07.json",
    "PARAMETROS_CANDIDATO_C_I07.json", "RECOMENDACION_FINAL.md", "CONTINUIDAD_EJECUCION.md",
    "RUN_MANIFEST_I07.json", "scripts/simulate_iteration_07.py", "scripts/i07_common.py",
    "scripts/generate_i07_reports.py", "tests/test_iteration_07.py",
)


def collect() -> dict[str, str]:
    missing = [name for name in REQUIRED if not (I07 / name).exists()]
    if missing:
        raise RuntimeError("Faltan entregables: " + ", ".join(missing))
    files = sorted(path for path in I07.rglob("*") if path.is_file()
                   and path != MANIFEST and "__pycache__" not in path.parts and path.suffix != ".tmp")
    return {path.relative_to(I07).as_posix(): common.sha256_file(path) for path in files}


def write() -> None:
    document = {
        "schemaVersion": 1,
        "scope": "analysis/v03-audit/iteration-07",
        "selfHashExcluded": MANIFEST.name,
        "algorithm": "sha256",
        "fileCount": len(collect()),
        "files": collect(),
    }
    common.write_json(MANIFEST, document)
    print(f"I07: manifiesto de {document['fileCount']} archivos escrito.")


def check() -> None:
    if not MANIFEST.exists():
        raise RuntimeError("No existe MANIFEST_HASHES_I07.json")
    document = json.loads(MANIFEST.read_text(encoding="utf-8"))
    actual = collect()
    if document["files"] != actual:
        changed = sorted(name for name in set(document["files"]) | set(actual)
                         if document["files"].get(name) != actual.get(name))
        raise RuntimeError("Manifiesto no coincide: " + ", ".join(changed))
    if document["fileCount"] != len(actual):
        raise RuntimeError("El número de archivos del manifiesto no coincide.")
    print(f"I07: manifiesto conforme, {len(actual)} archivos.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Escribe o verifica el manifiesto hash de I07.")
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        check()
    elif args.write:
        write()
    else:
        parser.error("Usa --write o --check")


if __name__ == "__main__":
    main()
