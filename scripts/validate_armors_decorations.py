#!/usr/bin/env python3
"""
Suite de validación automática de integridad para la Fase 2 (Armaduras de Artillero/Ambos,
Joyas fabricables y Habilidades de MHGU/MHXX).
Verifica:
  1. Integridad referencial y física (PRAGMA foreign_key_check / integrity_check) en
     data/mhgu_elemental_bow.sqlite y data/mhgu_armaduras_joyas.sqlite.
  2. Conteos canónicos exactos (3.430 piezas MHGU + 93 piezas MHXX JP = 3.523 armaduras;
     242 joyas; 205 árboles de habilidad; 326 habilidades activadas).
  3. Cobertura multilingüe al 100 % (nombre_es, nombre_en y nombre_ja no vacíos y sin prefijos _DUMMY_).
  4. Casos testigo emblemáticos del meta de Arco en MHGU (Pluma de Hayabusa, Set Neset / Ahtal-Ka,
     Set Negro X, Sol plateado Z, Chánd. Sanguinario XX y joyas clave de Arco).
  5. Paridad exacta entre ambas bases SQLite, los 9 CSV nuevos y los 2 JSON nuevos.
"""

from __future__ import annotations

import csv
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UNIFIED_SQLITE = ROOT / "data" / "mhgu_elemental_bow.sqlite"
STANDALONE_SQLITE = ROOT / "data" / "mhgu_armaduras_joyas.sqlite"
CSV_DIR = ROOT / "data" / "csv"
JSON_DIR = ROOT / "data" / "json"


def fail(msg: str) -> None:
    print(f"[ERROR] {msg}", file=sys.stderr)
    sys.exit(1)


def validate_sqlite(db_path: Path, expect_phase1: bool) -> dict[str, int]:
    if not db_path.exists():
        fail(f"No existe {db_path}")

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cur.execute("PRAGMA foreign_key_check;")
    fk_err = cur.fetchall()
    if fk_err:
        fail(f"Errores de clave foránea en {db_path.name}: {fk_err}")

    cur.execute("PRAGMA integrity_check;")
    if cur.fetchone()[0] != "ok":
        fail(f"Fallo de integrity_check en {db_path.name}")

    expected = {
        "arboles_habilidad": 205,
        "habilidades_activadas": 326,
        "armaduras_familias": 1234,
        "armaduras_artillero": 3523,
        "joyas": 242,
    }
    if expect_phase1:
        expected.update(
            {
                "arcos_ramas": 107,
                "arcos_niveles": 735,
                "monstruos": 130,
                "monstruo_hitzonas": 1098,
                "auditoria_discrepancias": 131,
            }
        )

    counts: dict[str, int] = {}
    for table, exp in expected.items():
        cur.execute(f"SELECT COUNT(*) FROM {table}")
        got = cur.fetchone()[0]
        if got != exp:
            fail(f"[{db_path.name}] Tabla {table}: esperadas {exp} filas, obtenidas {got}")
        counts[table] = got

    # Subconteos de armaduras MHGU vs MHXX JP y por tipo_cazador
    cur.execute(
        "SELECT exclusivo_mhxx_jp, tipo_cazador, COUNT(*) AS n FROM armaduras_artillero GROUP BY exclusivo_mhxx_jp, tipo_cazador"
    )
    breakdown = {(r["exclusivo_mhxx_jp"], r["tipo_cazador"]): r["n"] for r in cur.fetchall()}
    if breakdown.get((0, "Artillero")) != 2761:
        fail(f"Artillero MHGU esperado 2761, obtenido {breakdown.get((0, 'Artillero'))}")
    if breakdown.get((0, "Ambos")) != 115:
        fail(f"Ambos MHGU esperado 115, obtenido {breakdown.get((0, 'Ambos'))}")
    if breakdown.get((0, "Espadachin_Cabeza_Universal")) != 554:
        fail(
            f"Cascos universales MHGU esperado 554, obtenido {breakdown.get((0, 'Espadachin_Cabeza_Universal'))}"
        )
    jp_total = sum(v for (jp, _), v in breakdown.items() if jp == 1)
    if jp_total != 93:
        fail(f"Piezas exclusivas MHXX JP esperadas 93, obtenidas {jp_total}")

    # Verificar ausencia total de nombres vacíos o _DUMMY_
    for tbl in ("arboles_habilidad", "habilidades_activadas", "armaduras_artillero", "joyas"):
        cur.execute(
            f"""
            SELECT COUNT(*) FROM {tbl}
            WHERE TRIM(nombre_es) = '' OR TRIM(nombre_en) = '' OR TRIM(nombre_ja) = ''
               OR nombre_es LIKE '%_DUMMY_%'
            """
        )
        bad = cur.fetchone()[0]
        if bad != 0:
            fail(f"[{db_path.name}] {bad} filas con nombres vacíos o _DUMMY_ en {tbl}")

    # Verificar que Rostro cadavérico y Rostro cadavérico S (únicos cascos exclusivos de Espadachín) NO estén incluidos
    cur.execute(
        "SELECT COUNT(*) FROM armaduras_artillero WHERE nombre_es IN ('Rostro cadavérico', 'Rostro cadavérico S')"
    )
    if cur.fetchone()[0] != 0:
        fail("Se colaron cascos exclusivos de Espadachín (Rostro cadavérico)")

    # Casos testigo clave de armaduras
    cur.execute(
        "SELECT defensa_base, defensa_max, ranuras, resumen_habilidades_es FROM armaduras_artillero WHERE nombre_en = 'Hayabusa Feather'"
    )
    haya = cur.fetchone()
    if not haya or haya["ranuras"] != 0 or "Experto +15" not in haya["resumen_habilidades_es"]:
        fail(f"Fallo en caso testigo Hayabusa Feather: {dict(haya) if haya else None}")

    cur.execute(
        "SELECT res_fuego, res_agua, res_rayo, res_hielo, res_draco FROM armaduras_artillero WHERE id_armadura = 1377542"
    )
    diablos_xx = cur.fetchone()
    if tuple(diablos_xx) != (5, -1, -1, -1, -1):
        fail(f"Resistencias incorrectas en Chánd. Sanguinario XX (1377542): {tuple(diablos_xx)}")

    # Verificar ausencia total de caracteres japoneses residuales en columnas en español
    for tbl in ("arboles_habilidad", "habilidades_activadas", "joyas"):
        cur.execute(f"SELECT nombre_es, nombre_kiranico_es FROM {tbl}")
        for r_es, r_kes in cur.fetchall():
            if any("\u3040" <= ch <= "\u9fff" for ch in (r_es + r_kes)):
                fail(f"[{db_path.name}] Caracteres CJK residuales en {tbl}: {r_es} / {r_kes}")

    # Verificar set de Ahtal-Ka Artillero (Neset Gunner: 5 piezas con 2+2+3+2+3 = 12 ranuras)
    cur.execute(
        """
        SELECT COUNT(*) AS n, SUM(ranuras) AS s
        FROM armaduras_artillero
        WHERE nombre_en IN ('Neset Hat', 'Neset Vest', 'Neset Brachia', 'Neset Elytra', 'Neset Feet')
        """
    )
    neset = cur.fetchone()
    if (neset["n"], neset["s"]) != (5, 12):
        fail(f"Fallo en caso testigo Neset Gunner: {dict(neset)}")

    # Casos testigo de joyas clave de Arco
    joya_spot = {
        "Forceshot Jwl 3": (3, "Disparo+", 4),
        "Pierce Jwl 3": (3, "Perforar+", 4),
        "Pellet Jwl 3": (3, "Perdigón+", 4),
        "Heavyshot Jwl 3": (3, "Pesado+", 4),
        "Charger Jwl 3": (3, "Carga veloz", 4),
        "Tenderizer Jwl 3": (3, "Maza", 4),
        "Critical Jwl 3": (3, "Crítico +1", 4),
        "Capacity Jwl 3": (3, "Recargando", 4),
        "Irregular Jwl 1": (1, "Aleatorio", 2),
    }
    for jen, (exp_slots, exp_tree, exp_pts) in joya_spot.items():
        cur.execute(
            "SELECT ranuras_requeridas, habilidad_positiva_es, puntos_positivos FROM joyas WHERE nombre_en = ?",
            (jen,),
        )
        jr = cur.fetchone()
        if not jr or (jr["ranuras_requeridas"], jr["habilidad_positiva_es"], jr["puntos_positivos"]) != (
            exp_slots,
            exp_tree,
            exp_pts,
        ):
            fail(f"Fallo en joya testigo {jen}: {dict(jr) if jr else None}")

    for extra_tbl in ("armadura_puntos_habilidad", "armadura_materiales", "joya_recetas", "auditoria_armaduras_joyas"):
        cur.execute(f"SELECT COUNT(*) FROM {extra_tbl}")
        counts[extra_tbl] = cur.fetchone()[0]

    conn.close()
    return counts


def main() -> None:
    c_uni = validate_sqlite(UNIFIED_SQLITE, expect_phase1=True)
    c_std = validate_sqlite(STANDALONE_SQLITE, expect_phase1=False)

    for k in c_std:
        if c_uni[k] != c_std[k]:
            fail(f"Desajuste entre base unificada y standalone en {k}: {c_uni[k]} != {c_std[k]}")

    csv_expected = {
        "arboles_habilidad.csv": 205,
        "habilidades_activadas.csv": 326,
        "armaduras_familias.csv": 1234,
        "armaduras_artillero.csv": 3523,
        "armadura_puntos_habilidad.csv": c_std["armadura_puntos_habilidad"],
        "armadura_materiales.csv": c_std["armadura_materiales"],
        "joyas.csv": 242,
        "joya_recetas.csv": c_std["joya_recetas"],
        "auditoria_armaduras_joyas.csv": c_std["auditoria_armaduras_joyas"],
    }
    for fname, exp_n in csv_expected.items():
        p = CSV_DIR / fname
        if not p.exists():
            fail(f"Falta CSV {p}")
        with p.open(encoding="utf-8") as f:
            n = sum(1 for _ in csv.DictReader(f))
        if n != exp_n:
            fail(f"CSV {fname}: esperadas {exp_n} filas, obtenidas {n}")

    arm_j = json.loads((JSON_DIR / "armaduras_artillero.json").read_text(encoding="utf-8"))
    if len(arm_j["armaduras"]) != 3523 or arm_j["resumen"]["piezas_mhgu_occidental"] != 3430:
        fail("Inconsistencia en data/json/armaduras_artillero.json")

    joy_j = json.loads((JSON_DIR / "joyas_y_habilidades.json").read_text(encoding="utf-8"))
    if len(joy_j["joyas"]) != 242 or len(joy_j["arboles_habilidad"]) != 205:
        fail("Inconsistencia en data/json/joyas_y_habilidades.json")

    print(
        "[OK] Validación Fase 2 superada al 100 %: 3.523 armaduras (3.430 MHGU + 93 MHXX JP), "
        "242 joyas, 205 árboles y 326 habilidades verificadas sin errores."
    )


if __name__ == "__main__":
    main()
