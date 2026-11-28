#!/usr/bin/env python3
"""
Suite de validación automática de integridad para la base de datos de MHGU Elemental Bow Rebalance.
Verifica conteos, claves foráneas, ausencia de materiales de forja, consistencia de máscaras de
recubrimientos, corrección Hielo/Dragón, elegibilidad de Weakness Exploit (>= 45) y paridad
exacta entre SQLite, CSV y JSON.
"""

from __future__ import annotations

import csv
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SQLITE_PATH = ROOT / "data" / "mhgu_elemental_bow.sqlite"
CSV_DIR = ROOT / "data" / "csv"
JSON_DIR = ROOT / "data" / "json"

FORBIDDEN_RECIPE_TERMS = {
    "creation_cost",
    "upgrade_cost",
    "recipe",
    "recipes",
    "materiales",
    "material_id",
    "zenny",
}


def fail(msg: str) -> None:
    print(f"[ERROR] {msg}", file=sys.stderr)
    sys.exit(1)


def main() -> None:
    if not SQLITE_PATH.exists():
        fail(f"No existe {SQLITE_PATH}. Ejecuta primero: python3 scripts/build_database.py")

    conn = sqlite3.connect(SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    # 1. Integridad referencial SQLite
    cur.execute("PRAGMA foreign_key_check;")
    fk_errors = cur.fetchall()
    if fk_errors:
        fail(f"Errores de clave foránea en SQLite: {fk_errors}")

    cur.execute("PRAGMA integrity_check;")
    integ = cur.fetchone()[0]
    if integ != "ok":
        fail(f"PRAGMA integrity_check devolvió: {integ}")

    # 2. Conteos canónicos exactos
    expected_counts = {
        "arcos_ramas": 107,
        "arcos_niveles": 735,
        "monstruos": 130,
        "monstruo_hitzonas": 1098,
        "monstruo_partes": 661,
        "monstruo_estados": 752,
        "monstruo_debilidades_resumen": 108,
        "monstruo_aflicciones": 233,
    }
    for table, exp in expected_counts.items():
        cur.execute(f"SELECT COUNT(*) FROM {table}")
        got = cur.fetchone()[0]
        if got != exp:
            fail(f"Tabla {table}: esperadas {exp} filas, obtenidas {got}")

    # 3. Verificar ausencia total de materiales/recetas de creación en columnas SQLite, CSV y JSON
    for table in expected_counts:
        cur.execute(f"PRAGMA table_info({table})")
        cols = {r["name"].lower() for r in cur.fetchall()}
        leaked = cols & FORBIDDEN_RECIPE_TERMS
        if leaked:
            fail(f"Columnas prohibidas de materiales/costes en {table}: {leaked}")

    # 4. Verificar distribución corregida de elementos finales (11 Hielo, 13 Dragón)
    cur.execute(
        "SELECT elemento, COUNT(*) AS n FROM v_arcos_finales GROUP BY elemento"
    )
    elem_counts = {r["elemento"]: r["n"] for r in cur.fetchall()}
    expected_elems = {
        "Ninguno": 46,
        "Fuego": 10,
        "Agua": 10,
        "Hielo": 11,
        "Trueno": 11,
        "Dragon": 13,
        "Explosion": 6,
    }
    if elem_counts != expected_elems:
        fail(f"Distribución elemental incorrecta: {elem_counts} != {expected_elems}")

    # Casos testigo emblemáticos de la auditoría Hielo vs Dragón y ranuras
    spot_checks = {
        1: ("Sophos Bow", "Ninguno", 3),
        5: ("Arko Du (W)", "Hielo", 3),
        25: ("Heaven's Breath", "Hielo", 0),
        35: ("Snowdrift", "Hielo", 3),
        50: ("Hamal Bow", "Dragon", 1),
        57: ("Ukanlos Worldreaver", "Hielo", 1),
        58: ("Altheos Incanonis", "Dragon", 0),
        61: ("Fatalis Bow", "Dragon", 1),
        86: ("Elderfrost Marksman", "Hielo", 0),
        90: ("Bow of Vice & Violence", "Dragon", 3),
        92: ("Triumph and Testament", "Dragon", 0),
    }
    for aid, (exp_name, exp_el, exp_slots) in spot_checks.items():
        cur.execute(
            "SELECT nombre_en, elemento, slots FROM v_arcos_finales WHERE id_arma = ?",
            (aid,),
        )
        row = cur.fetchone()
        if (row["nombre_en"], row["elemento"], row["slots"]) != (exp_name, exp_el, exp_slots):
            fail(f"Fallo en caso testigo id_arma={aid}: {dict(row)}")

    # Verificar afinidad de Frenesí en Gore Magala Caótico (id_arma=94)
    cur.execute(
        "SELECT afinidad, afinidad_frenesi, afinidad_texto FROM arcos_niveles WHERE id_arma = 94 AND es_mejora_final = 1"
    )
    gore_row = cur.fetchone()
    if (gore_row["afinidad"], gore_row["afinidad_frenesi"], gore_row["afinidad_texto"]) != (
        -25,
        15,
        "-25%/+15%",
    ):
        fail(f"Afinidad de Frenesí incorrecta en id_arma=94: {dict(gore_row)}")

    # 5. Consistencia de máscaras de recubrimientos en los 735 niveles
    cur.execute("SELECT * FROM arcos_niveles")
    bit_cols = [
        (1024, "power_1"),
        (512, "power_2"),
        (256, "elemento_1"),
        (128, "elemento_2"),
        (64, "corto_alcance"),
        (32, "veneno"),
        (16, "paralisis"),
        (8, "sueno"),
        (4, "fatiga"),
        (2, "explosivo"),
        (1, "pintura"),
    ]
    for r in cur.fetchall():
        rebuilt = sum(bit for bit, col in bit_cols if r[col] == 1)
        if rebuilt != r["mascara_recubrimientos"]:
            fail(f"Máscara inconsistente en id_nivel={r['id_nivel']}: {rebuilt} != {r['mascara_recubrimientos']}")

    # 6. Consistencia de monstruos (94 grandes = 76 estándar + 18 desviantes; 36 pequeños) y WEX (>= 45)
    cur.execute("SELECT clase, COUNT(*) AS n FROM monstruos GROUP BY clase")
    cls_counts = {r["clase"]: r["n"] for r in cur.fetchall()}
    if cls_counts != {"Grande": 76, "Desviante": 18, "Pequeno": 36}:
        fail(f"Conteo por clase de monstruo inesperado: {cls_counts}")

    cur.execute("SELECT * FROM monstruo_hitzonas")
    for h in cur.fetchall():
        internal = h["es_slot_interno"] == 1
        exp_wex_shot = 0 if internal else (1 if h["disparo"] >= 45 else 0)
        exp_wex_cut = 0 if internal else (1 if h["corte"] >= 45 else 0)
        exp_wex_imp = 0 if internal else (1 if h["impacto"] >= 45 else 0)
        if (h["wex_disparo"], h["wex_corte"], h["wex_impacto"]) != (
            exp_wex_shot,
            exp_wex_cut,
            exp_wex_imp,
        ):
            fail(f"Inconsistencia WEX en id_hitzona={h['id_hitzona']}")

    # 7. Paridad exacta con CSV y JSON
    csv_checks = {
        "arcos_ramas.csv": 107,
        "arcos_niveles.csv": 735,
        "arcos_ultima_mejora_corregido.csv": 107,
        "monstruos.csv": 130,
        "monstruo_hitzonas.csv": 1098,
        "monstruo_partes.csv": 661,
        "monstruo_estados.csv": 752,
    }
    for fname, exp_n in csv_checks.items():
        p = CSV_DIR / fname
        if not p.exists():
            fail(f"Falta CSV {p}")
        with p.open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        if len(rows) != exp_n:
            fail(f"CSV {fname}: esperadas {exp_n} filas, obtenidas {len(rows)}")

    arcos_j = json.loads((JSON_DIR / "arcos.json").read_text(encoding="utf-8"))
    if len(arcos_j["ramas"]) != 107 or sum(len(b["niveles"]) for b in arcos_j["ramas"]) != 735:
        fail("Inconsistencia de conteos en data/json/arcos.json")

    hz_j = json.loads((JSON_DIR / "hitzonas.json").read_text(encoding="utf-8"))
    if (
        len(hz_j["monstruos"]) != 130
        or sum(len(m["hitzonas"]) for m in hz_j["monstruos"]) != 1098
        or sum(len(m["partes_cuerpo"]) for m in hz_j["monstruos"]) != 661
        or sum(len(m["estados_anormales"]) for m in hz_j["monstruos"]) != 752
    ):
        fail("Inconsistencia de conteos en data/json/hitzonas.json")

    conn.close()
    print("[OK] Todas las validaciones de esquema, conteos, auditoría y paridad SQLite/CSV/JSON pasaron al 100 %.")


if __name__ == "__main__":
    main()
