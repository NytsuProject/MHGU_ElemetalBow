from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

I08 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(I08 / "scripts"))
import i08_common as common

MANIFEST = I08 / "MANIFEST_HASHES_I08.json"
REQUIRED = (
    "AUDITORIA_I07.md", "CORRECCION_HITZONES_I08.md", "MODELO_Y_CONDICIONES_I08.md",
    "SUPUESTOS_Y_LIMITACIONES_I08.md", "ESCENARIOS_SIMULACION_I08.csv",
    "RESULTADOS_SIMULACION_I08.csv", "ESCENARIOS_REPRESENTATIVOS_I08.csv",
    "RESULTADOS_REPRESENTATIVOS_I08.csv", "DISPONIBILIDAD_ESCENARIOS_I08.csv",
    "AUDITORIA_ELEGIBILIDAD_HITZONES_I08.json", "COMPARACION_I07_I08.csv",
    "CAMBIOS_POR_PERFIL_I07_I08.csv", "RESUMEN_POR_MONSTRUO_I08.csv",
    "RESUMEN_POR_PERFIL_I08.csv", "RESUMEN_POR_ETAPA_FAMILIA_I08.csv",
    "RESUMEN_POR_ELEMENTO_I08.csv", "RESUMEN_POR_HITZONE_I08.csv",
    "RESUMEN_POR_BANDA_I08.csv", "RESUMEN_POR_CARGA_I08.csv",
    "COMPARACIONES_RAW_ELEMENTAL_I08.csv", "COMPARACION_PAQUETES_I08.csv",
    "COMPARACION_PAQUETES_REPRESENTATIVOS_I08.csv", "PARAMETROS_CANDIDATO_A_I08.json",
    "PARAMETROS_CANDIDATO_B_I08.json", "PARAMETROS_CANDIDATO_C_I08.json",
    "shards/MANIFEST_all_eligible_hitzones.json",
    "shards/MANIFEST_representative_no_shot_filter.json",
    "RECOMENDACION_FINAL.md", "CONTINUIDAD_EJECUCION.md", "RUN_MANIFEST_I08.json",
    "scripts/simulate_iteration_08.py", "scripts/i08_common.py",
    "scripts/generate_i08_reports.py", "scripts/verify_i08_manifest.py",
    "scripts/run_i08_tests.py", "tests/test_iteration_08.py",
    "REGISTRO_PRUEBAS_I08.json", "REGISTRO_REGRESIONES_HISTORICAS_I08.json",
)


def collect() -> dict[str, str]:
    missing = [name for name in REQUIRED if not (I08 / name).exists()]
    if missing:
        raise RuntimeError("Faltan entregables: " + ", ".join(missing))
    files = sorted(path for path in I08.rglob("*") if path.is_file()
                   and path != MANIFEST and "__pycache__" not in path.parts and path.suffix != ".tmp")
    return {path.relative_to(I08).as_posix(): common.sha256_file(path) for path in files}


def write() -> None:
    files = collect()
    document = {
        "schemaVersion": 1, "scope": "analysis/v03-audit/iteration-08",
        "selfHashExcluded": MANIFEST.name, "algorithm": "sha256",
        "fileCount": len(files), "files": files,
    }
    common.write_json(MANIFEST, document)
    print(f"I08: manifiesto de {len(files)} archivos escrito.")


def check() -> None:
    if not MANIFEST.exists():
        raise RuntimeError("No existe MANIFEST_HASHES_I08.json")
    document = json.loads(MANIFEST.read_text(encoding="utf-8"))
    actual = collect()
    if document["files"] != actual:
        changed = sorted(name for name in set(document["files"]) | set(actual)
                         if document["files"].get(name) != actual.get(name))
        raise RuntimeError("Manifiesto no coincide: " + ", ".join(changed))
    if document["fileCount"] != len(actual):
        raise RuntimeError("El número de archivos del manifiesto no coincide.")
    print(f"I08: manifiesto conforme, {len(actual)} archivos.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Escribe o verifica el manifiesto hash de I08.")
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
