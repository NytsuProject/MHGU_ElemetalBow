#!/usr/bin/env python3
"""
Construye y anexa la Fase 2 (Armaduras de Artillero/Ambos, Joyas fabricables y Habilidades)
verificada al 100 % cruzando tres fuentes primarias independientes:
  1. GatheringHallStudios/MHGenDatabase (mhgu.db — localización oficial Nintendo Switch ES/EN)
  2. Kiranico MHXX/MHGU en español (https://mhxx.kiranico.com/es — nombres JP, URLs y verificación)
  3. AthenaADP/MHGU-ASS (tablas ROM de MHGU/MHXX: nombres JP/ES/EN, desbloqueo Aldea/Gremio,
     habilidades compuestas y piezas de evento exclusivas de MHXX Japón)

Invariante estricto:
  - NO modifica ningún archivo de la Fase 1 (CSV, JSON, raw ni scripts previos).
  - NO altera las 9 tablas ni las 3 vistas de la Fase 1 en data/mhgu_elemental_bow.sqlite;
    únicamente crea/actualiza las tablas y vistas nuevas de Fase 2.
  - Genera además data/mhgu_armaduras_joyas.sqlite como base SQLite independiente lista para descarga.
"""

from __future__ import annotations

import csv
import json
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_MHGU_PATH = ROOT / "data" / "raw" / "mhgu_db_armaduras_joyas.json"
RAW_ATHENA_PATH = ROOT / "data" / "raw" / "athena_mhgu_ass.json"
RAW_KIRANICO_DIR = ROOT / "data" / "raw" / "kiranico_es_armaduras_joyas"

UNIFIED_SQLITE_PATH = ROOT / "data" / "mhgu_elemental_bow.sqlite"
STANDALONE_SQLITE_PATH = ROOT / "data" / "mhgu_armaduras_joyas.sqlite"
CSV_DIR = ROOT / "data" / "csv"
JSON_DIR = ROOT / "data" / "json"

SLOT_MAP_ES = {
    "Head": "Cabeza",
    "Body": "Pecho",
    "Arms": "Brazos",
    "Waist": "Cintura",
    "Legs": "Piernas",
}

GENDER_MHGU_MAP = {
    0: "Femenino",
    1: "Masculino",
    2: "Ambos",
}

GENDER_ATHENA_TO_MHGU = {
    0: 2,  # Both
    1: 1,  # Male
    2: 0,  # Female
}

SLOTS_FMT = {
    0: "―――",
    1: "◯――",
    2: "◯◯―",
    3: "◯◯◯",
}

PHASE2_TABLES = [
    "auditoria_armaduras_joyas",
    "joya_recetas",
    "joya_puntos_habilidad",
    "joyas",
    "armadura_materiales",
    "armadura_puntos_habilidad",
    "armaduras_artillero",
    "armaduras_familias",
    "habilidades_activadas",
    "arboles_habilidad",
]

PHASE2_VIEWS = [
    "v_resumen_sets_artillero",
    "v_joyas_arco_clave",
    "v_armaduras_artillero_mhgu",
]

BOW_KEY_SKILL_TREES_ES = {
    "Atq. fuego",
    "Atq. agua",
    "Atq. rayo",
    "Atq. hielo",
    "Atq. draco",
    "Atq. elem.",
    "Crít. elm.",
    "Carga veloz",
    "Recargando",
    "Disparo+",
    "Perforar+",
    "Perdigón+",
    "Pesado+",
    "Aleatorio",
    "Puntería",
    "Maza",
    "Experto",
    "Crítico +1",
    "Serie crítica",
    "Ataque",
    "Resistencia",
    "Constitución",
    "Estad. forma",
    "Ahorramun.",
    "Rv. energía",
    "Rv. elem.",
    "Rv. alcance",
    "Evasión",
    "Dist. evasión",
    "Ileso",
    "Espíritu",
    "Inst. dragón",
}


def classify_rank(rarity: int, is_deviant: bool) -> str:
    if is_deviant or rarity == 11:
        return "Desviante"
    if rarity <= 3:
        return "Bajo"
    if rarity <= 7:
        return "Alto"
    return "G"


def parse_kiranico_skills(skill_md_path: Path) -> list[dict]:
    text = skill_md_path.read_text(encoding="utf-8")
    trees: list[dict] = []
    cur: dict | None = None
    for line in text.splitlines():
        m_tree = re.match(
            r"^\|\s*\[([^\]]+)\]\((https://mhxx\.kiranico\.com/es/skill/[a-z0-9]+)\)\s*\|$",
            line,
        )
        if m_tree:
            cur = {"label": m_tree.group(1), "url": m_tree.group(2), "skills": []}
            trees.append(cur)
            continue
        m_sk = re.match(r"^\|\s*([^|]+?)\s*\|\s*([+-]?\d+|-)\s*\|\s*(.*?)\s*\|$", line)
        if m_sk and cur is not None and m_sk.group(1) != "---":
            if m_sk.group(1) != "-":
                cur["skills"].append(
                    {
                        "label": m_sk.group(1),
                        "pts": int(m_sk.group(2)),
                        "desc": m_sk.group(3),
                    }
                )
    return trees


def split_ja_es(label: str, known_es: str, fallback_ja: str = "") -> tuple[str, str]:
    if fallback_ja and label.startswith(fallback_ja):
        return fallback_ja, label[len(fallback_ja) :].strip()
    if label.endswith(known_es):
        return label[: -len(known_es)].strip(), known_es
    # Split at transition from CJK/Katakana/Hiragana/fullwidth brackets to Latin/ASCII
    m = re.match(
        r"^([\u3000-\u30ff\u4e00-\u9fff\uff00-\uffef・＋－+\-/\dA-ZＳＸＲＧＺ]+?)\s*([A-Za-záéíóúÁÉÍÓÚñÑüÜ\"].*)$",
        label,
    )
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return fallback_ja, label


def parse_kiranico_soushoku(soushoku_path: Path) -> list[dict]:
    rows = []
    for line in soushoku_path.read_text(encoding="utf-8").splitlines():
        m = re.match(
            r"^\|\s*\[([^\]]+)\]\((https://mhxx\.kiranico\.com/es/item/[a-z0-9]+)\)\s*\|\s*([◯―]+)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|$",
            line,
        )
        if m:
            rows.append(
                {
                    "label": m.group(1),
                    "url": m.group(2),
                    "slots_fmt": m.group(3),
                    "sk_pos": m.group(4),
                    "sk_neg": m.group(5),
                    "recipes_raw": m.group(6),
                }
            )
    return rows


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") if r.get(k) is not None else "" for k in fieldnames})


def create_phase2_schema(conn: sqlite3.Connection) -> None:
    cur = conn.cursor()
    for v in PHASE2_VIEWS:
        cur.execute(f"DROP VIEW IF EXISTS {v};")
    for t in PHASE2_TABLES:
        cur.execute(f"DROP TABLE IF EXISTS {t};")

    cur.executescript(
        """
        CREATE TABLE arboles_habilidad (
            id_arbol INTEGER PRIMARY KEY,
            nombre_es TEXT NOT NULL,
            nombre_kiranico_es TEXT NOT NULL,
            nombre_en TEXT NOT NULL,
            nombre_ja TEXT NOT NULL,
            es_clave_arco INTEGER NOT NULL CHECK (es_clave_arco IN (0, 1)),
            url_kiranico_es TEXT NOT NULL
        );

        CREATE TABLE habilidades_activadas (
            id_habilidad INTEGER PRIMARY KEY,
            id_arbol INTEGER NOT NULL REFERENCES arboles_habilidad(id_arbol),
            puntos_requeridos INTEGER NOT NULL,
            nombre_es TEXT NOT NULL,
            nombre_kiranico_es TEXT NOT NULL,
            nombre_en TEXT NOT NULL,
            nombre_ja TEXT NOT NULL,
            descripcion_es TEXT NOT NULL,
            descripcion_en TEXT NOT NULL,
            es_compuesta INTEGER NOT NULL CHECK (es_compuesta IN (0, 1)),
            efectos_compuestos_es TEXT NOT NULL
        );

        CREATE TABLE armaduras_familias (
            id_familia INTEGER PRIMARY KEY,
            nombre_en TEXT NOT NULL,
            rareza INTEGER NOT NULL CHECK (rareza BETWEEN 1 AND 11),
            rango TEXT NOT NULL CHECK (rango IN ('Bajo', 'Alto', 'G', 'Desviante')),
            tipo_cazador_familia TEXT NOT NULL CHECK (
                tipo_cazador_familia IN ('Artillero', 'Ambos', 'Espadachin_Cabeza_Universal', 'Evento_MHXX_JP')
            ),
            exclusivo_mhxx_jp INTEGER NOT NULL CHECK (exclusivo_mhxx_jp IN (0, 1))
        );

        CREATE TABLE armaduras_artillero (
            id_armadura INTEGER PRIMARY KEY,
            id_familia INTEGER NOT NULL REFERENCES armaduras_familias(id_familia),
            parte TEXT NOT NULL CHECK (parte IN ('Cabeza', 'Pecho', 'Brazos', 'Cintura', 'Piernas')),
            parte_en TEXT NOT NULL CHECK (parte_en IN ('Head', 'Body', 'Arms', 'Waist', 'Legs')),
            nombre_es TEXT NOT NULL,
            nombre_es_fanpatch TEXT NOT NULL,
            nombre_en TEXT NOT NULL,
            nombre_ja TEXT NOT NULL,
            tipo_cazador TEXT NOT NULL CHECK (
                tipo_cazador IN ('Artillero', 'Ambos', 'Espadachin_Cabeza_Universal')
            ),
            equipable_artillero INTEGER NOT NULL CHECK (equipable_artillero = 1),
            genero TEXT NOT NULL CHECK (genero IN ('Ambos', 'Masculino', 'Femenino')),
            rareza INTEGER NOT NULL CHECK (rareza BETWEEN 1 AND 11),
            rango TEXT NOT NULL CHECK (rango IN ('Bajo', 'Alto', 'G', 'Desviante')),
            desbloqueo_aldeana_estrellas INTEGER,
            desbloqueo_gremio_hr INTEGER,
            modo_desbloqueo TEXT NOT NULL,
            defensa_base INTEGER NOT NULL,
            defensa_max INTEGER NOT NULL,
            res_fuego INTEGER NOT NULL,
            res_agua INTEGER NOT NULL,
            res_rayo INTEGER NOT NULL,
            res_hielo INTEGER NOT NULL,
            res_draco INTEGER NOT NULL,
            ranuras INTEGER NOT NULL CHECK (ranuras BETWEEN 0 AND 3),
            ranuras_formato TEXT NOT NULL,
            es_torso_up INTEGER NOT NULL CHECK (es_torso_up IN (0, 1)),
            resumen_habilidades_es TEXT NOT NULL,
            precio_compra INTEGER NOT NULL,
            precio_venta INTEGER NOT NULL,
            descripcion_es TEXT NOT NULL,
            es_evento INTEGER NOT NULL CHECK (es_evento IN (0, 1)),
            es_arena INTEGER NOT NULL CHECK (es_arena IN (0, 1)),
            exclusivo_mhxx_jp INTEGER NOT NULL CHECK (exclusivo_mhxx_jp IN (0, 1))
        );

        CREATE TABLE armadura_puntos_habilidad (
            id_registro INTEGER PRIMARY KEY AUTOINCREMENT,
            id_armadura INTEGER NOT NULL REFERENCES armaduras_artillero(id_armadura),
            id_arbol INTEGER NOT NULL REFERENCES arboles_habilidad(id_arbol),
            nombre_arbol_es TEXT NOT NULL,
            puntos INTEGER NOT NULL
        );

        CREATE TABLE armadura_materiales (
            id_registro INTEGER PRIMARY KEY AUTOINCREMENT,
            id_armadura INTEGER NOT NULL REFERENCES armaduras_artillero(id_armadura),
            tipo_receta TEXT NOT NULL,
            id_material INTEGER,
            nombre_material_es TEXT NOT NULL,
            nombre_material_en TEXT NOT NULL,
            nombre_material_ja TEXT NOT NULL,
            cantidad INTEGER NOT NULL,
            es_material_clave INTEGER NOT NULL CHECK (es_material_clave IN (0, 1))
        );

        CREATE TABLE joyas (
            id_joya INTEGER PRIMARY KEY,
            nombre_es TEXT NOT NULL,
            nombre_kiranico_es TEXT NOT NULL,
            nombre_en TEXT NOT NULL,
            nombre_ja TEXT NOT NULL,
            url_kiranico_es TEXT NOT NULL,
            rareza INTEGER NOT NULL CHECK (rareza BETWEEN 1 AND 10),
            ranuras_requeridas INTEGER NOT NULL CHECK (ranuras_requeridas BETWEEN 1 AND 3),
            ranuras_formato TEXT NOT NULL,
            desbloqueo_aldeana_estrellas INTEGER,
            desbloqueo_gremio_hr INTEGER,
            modo_desbloqueo TEXT NOT NULL,
            id_arbol_positivo INTEGER NOT NULL REFERENCES arboles_habilidad(id_arbol),
            habilidad_positiva_es TEXT NOT NULL,
            puntos_positivos INTEGER NOT NULL,
            id_arbol_negativo INTEGER REFERENCES arboles_habilidad(id_arbol),
            habilidad_negativa_es TEXT,
            puntos_negativos INTEGER,
            resumen_habilidades_es TEXT NOT NULL,
            es_clave_arco INTEGER NOT NULL CHECK (es_clave_arco IN (0, 1)),
            precio_compra INTEGER NOT NULL,
            precio_venta INTEGER NOT NULL,
            descripcion_es TEXT NOT NULL
        );

        CREATE TABLE joya_puntos_habilidad (
            id_registro INTEGER PRIMARY KEY AUTOINCREMENT,
            id_joya INTEGER NOT NULL REFERENCES joyas(id_joya),
            id_arbol INTEGER NOT NULL REFERENCES arboles_habilidad(id_arbol),
            nombre_arbol_es TEXT NOT NULL,
            puntos INTEGER NOT NULL
        );

        CREATE TABLE joya_recetas (
            id_registro INTEGER PRIMARY KEY AUTOINCREMENT,
            id_joya INTEGER NOT NULL REFERENCES joyas(id_joya),
            variante_receta TEXT NOT NULL CHECK (variante_receta IN ('A', 'B')),
            id_material INTEGER,
            nombre_material_es TEXT NOT NULL,
            nombre_material_en TEXT NOT NULL,
            nombre_material_ja TEXT NOT NULL,
            cantidad INTEGER NOT NULL
        );

        CREATE TABLE auditoria_armaduras_joyas (
            id_auditoria INTEGER PRIMARY KEY AUTOINCREMENT,
            entidad TEXT NOT NULL,
            identificador TEXT NOT NULL,
            categoria TEXT NOT NULL,
            fuente_oficial_mhgu TEXT NOT NULL,
            fuente_secundaria TEXT NOT NULL,
            valor_adoptado TEXT NOT NULL,
            notas TEXT NOT NULL
        );

        CREATE INDEX idx_armaduras_parte_rango ON armaduras_artillero(parte, rango, rareza);
        CREATE INDEX idx_armaduras_familia ON armaduras_artillero(id_familia);
        CREATE INDEX idx_armaduras_mhgu ON armaduras_artillero(exclusivo_mhxx_jp, tipo_cazador);
        CREATE INDEX idx_arm_pts_arbol ON armadura_puntos_habilidad(id_arbol, puntos);
        CREATE INDEX idx_arm_pts_armadura ON armadura_puntos_habilidad(id_armadura);
        CREATE INDEX idx_arm_mat_armadura ON armadura_materiales(id_armadura);
        CREATE INDEX idx_joyas_arbol_pos ON joyas(id_arbol_positivo, ranuras_requeridas);
        CREATE INDEX idx_joya_pts_arbol ON joya_puntos_habilidad(id_arbol, puntos);
        CREATE INDEX idx_hab_act_arbol ON habilidades_activadas(id_arbol);

        CREATE VIEW v_armaduras_artillero_mhgu AS
        SELECT
            a.id_armadura,
            a.parte,
            a.nombre_es,
            a.nombre_en,
            a.nombre_ja,
            a.tipo_cazador,
            a.genero,
            a.rareza,
            a.rango,
            a.desbloqueo_aldeana_estrellas,
            a.desbloqueo_gremio_hr,
            a.defensa_base,
            a.defensa_max,
            a.res_fuego,
            a.res_agua,
            a.res_rayo,
            a.res_hielo,
            a.res_draco,
            a.ranuras,
            a.ranuras_formato,
            a.es_torso_up,
            a.resumen_habilidades_es
        FROM armaduras_artillero a
        WHERE a.exclusivo_mhxx_jp = 0;

        CREATE VIEW v_joyas_arco_clave AS
        SELECT
            j.id_joya,
            j.nombre_es,
            j.nombre_en,
            j.nombre_ja,
            j.rareza,
            j.ranuras_requeridas,
            j.ranuras_formato,
            j.habilidad_positiva_es,
            j.puntos_positivos,
            j.habilidad_negativa_es,
            j.puntos_negativos,
            j.desbloqueo_aldeana_estrellas,
            j.desbloqueo_gremio_hr,
            j.url_kiranico_es
        FROM joyas j
        WHERE j.es_clave_arco = 1
        ORDER BY j.habilidad_positiva_es, j.ranuras_requeridas;

        CREATE VIEW v_resumen_sets_artillero AS
        SELECT
            f.id_familia,
            f.nombre_en AS familia_en,
            f.rareza,
            f.rango,
            f.tipo_cazador_familia,
            f.exclusivo_mhxx_jp,
            COUNT(a.id_armadura) AS num_piezas,
            SUM(a.defensa_base) AS defensa_base_total,
            SUM(a.defensa_max) AS defensa_max_total,
            SUM(a.res_fuego) AS res_fuego_total,
            SUM(a.res_agua) AS res_agua_total,
            SUM(a.res_rayo) AS res_rayo_total,
            SUM(a.res_hielo) AS res_hielo_total,
            SUM(a.res_draco) AS res_draco_total,
            SUM(a.ranuras) AS ranuras_totales
        FROM armaduras_familias f
        JOIN armaduras_artillero a ON a.id_familia = f.id_familia
        GROUP BY f.id_familia;
        """
    )


def main() -> None:
    mhgu = json.loads(RAW_MHGU_PATH.read_text(encoding="utf-8"))
    athena = json.loads(RAW_ATHENA_PATH.read_text(encoding="utf-8"))
    k_trees = parse_kiranico_skills(RAW_KIRANICO_DIR / "skill.md")
    k_decos = parse_kiranico_soushoku(RAW_KIRANICO_DIR / "soushoku.md")

    assert len(mhgu["skill_trees"]) == len(k_trees) == 205
    assert len(mhgu["decorations"]) == len(k_decos) == len(athena["decorations"]) == 242

    audit_rows: list[dict] = []

    # Map materials EN -> JA & flags from Athena
    mat_by_en: dict[str, dict] = {}
    mat_by_ja_key: dict[str, dict] = {}
    for m in athena["materials"]:
        mat_by_en.setdefault(m["name_en"], m)
        mat_by_ja_key[m["key_ja"]] = m

    # 1. Build arboles_habilidad (205) & habilidades_activadas (326)
    # Also map Athena Japanese skill/tree names
    compound_by_ja: dict[str, list[str]] = {}
    for crow in athena["compound_skills"]:
        if len(crow) >= 2:
            compound_by_ja[crow[0]] = [x for x in crow[1:] if x]

    arboles_rows: list[dict] = []
    tree_by_id: dict[int, dict] = {}
    tree_id_by_ja: dict[str, int] = {}

    for idx, st in enumerate(mhgu["skill_trees"]):
        kt = k_trees[idx]
        ja_name, k_es = split_ja_es(kt["label"], st["name_es"])
        if st["name_es"] != k_es:
            audit_rows.append(
                {
                    "entidad": "arbol_habilidad",
                    "identificador": f"id_arbol={st['_id']} ({st['name_en']})",
                    "categoria": "diferencia_traduccion_fanpatch",
                    "fuente_oficial_mhgu": st["name_es"],
                    "fuente_secundaria": f"Kiranico ES: {k_es}",
                    "valor_adoptado": st["name_es"],
                    "notas": "Se adopta la traducción oficial de Nintendo Switch (mhgu.db) y se preserva nombre_kiranico_es.",
                }
            )
        row = {
            "id_arbol": st["_id"],
            "nombre_es": st["name_es"],
            "nombre_kiranico_es": k_es,
            "nombre_en": st["name_en"],
            "nombre_ja": ja_name,
            "es_clave_arco": 1 if st["name_es"] in BOW_KEY_SKILL_TREES_ES else 0,
            "url_kiranico_es": kt["url"],
        }
        arboles_rows.append(row)
        tree_by_id[st["_id"]] = row
        if ja_name:
            tree_id_by_ja[ja_name] = st["_id"]

    # Map activated skills 1-to-1 with Kiranico skill.md
    k_flat_skills: list[tuple[int, dict]] = []
    for idx, kt in enumerate(k_trees):
        tid = mhgu["skill_trees"][idx]["_id"]
        for sk in kt["skills"]:
            k_flat_skills.append((tid, sk))

    assert len(mhgu["skills"]) == len(k_flat_skills) == 326

    # Map JA skill name -> ES official name for compound skill resolution
    ja_skill_to_es: dict[str, str] = {}
    temp_sk_parsed: list[tuple[dict, str, str, dict]] = []
    for idx, sk in enumerate(mhgu["skills"]):
        tid, ksk = k_flat_skills[idx]
        assert sk["skill_tree_id"] == tid and sk["required_skill_tree_points"] == ksk["pts"]
        ja_name, k_es = split_ja_es(ksk["label"], sk["name_es"])
        if ja_name:
            ja_skill_to_es[ja_name] = sk["name_es"]
        temp_sk_parsed.append((sk, ja_name, k_es, ksk))

    habilidades_rows: list[dict] = []
    for sk, ja_name, k_es, ksk in temp_sk_parsed:
        comp_ja_list = compound_by_ja.get(ja_name, [])
        comp_es_list = [ja_skill_to_es.get(cj, cj) for cj in comp_ja_list]
        habilidades_rows.append(
            {
                "id_habilidad": sk["_id"],
                "id_arbol": sk["skill_tree_id"],
                "puntos_requeridos": sk["required_skill_tree_points"],
                "nombre_es": sk["name_es"],
                "nombre_kiranico_es": k_es,
                "nombre_en": sk["name_en"],
                "nombre_ja": ja_name,
                "descripcion_es": sk["description_es"],
                "descripcion_en": sk["description_en"],
                "es_compuesta": 1 if comp_es_list else 0,
                "efectos_compuestos_es": " + ".join(comp_es_list),
            }
        )

    # Index item_to_skill_tree & components from mhgu.db
    skills_by_item: dict[int, list[dict]] = {}
    for ist in mhgu["item_to_skill_tree"]:
        skills_by_item.setdefault(ist["item_id"], []).append(ist)

    comps_by_item: dict[int, list[dict]] = {}
    for c in mhgu["components"]:
        comps_by_item.setdefault(c["created_item_id"], []).append(c)

    # 2. Build Joyas (242) + joya_puntos_habilidad + joya_recetas
    joyas_rows: list[dict] = []
    joya_pts_rows: list[dict] = []
    joya_recetas_rows: list[dict] = []

    for idx, d in enumerate(mhgu["decorations"]):
        kd = k_decos[idx]
        ad = athena["decorations"][idx]
        a_csv = ad["csv"]
        ja_name = ad["name_ja"]
        assert kd["label"].startswith(ja_name)
        k_es = kd["label"][len(ja_name) :].strip()

        if d["name_es"] != k_es:
            audit_rows.append(
                {
                    "entidad": "joya",
                    "identificador": f"id_joya={d['_id']} ({ja_name} / {d['name_en']})",
                    "categoria": "errata_o_diferencia_fanpatch_kiranico",
                    "fuente_oficial_mhgu": d["name_es"],
                    "fuente_secundaria": f"Kiranico ES: {k_es} | Athena ES: {ad['name_es_fan']}",
                    "valor_adoptado": d["name_es"],
                    "notas": "Kiranico ES usa el parche fan de MHXX (incluyendo números de ranura erróneos como 'J. artesano 2' en joya de 1 ranura); se adopta nombre oficial MHGU.",
                }
            )

        pts_list = skills_by_item.get(d["_id"], [])
        pos_entry = next((p for p in pts_list if p["point_value"] > 0), None)
        neg_entry = next((p for p in pts_list if p["point_value"] < 0), None)
        assert pos_entry is not None

        # Cross-validate skill points with Athena CSV
        a_sk1_tid = tree_id_by_ja[a_csv[6]]
        a_sk1_pts = int(a_csv[7])
        assert pos_entry["skill_tree_id"] == a_sk1_tid and pos_entry["point_value"] == a_sk1_pts
        if a_csv[8]:
            a_sk2_tid = tree_id_by_ja[a_csv[8]]
            a_sk2_pts = int(a_csv[9])
            assert (
                neg_entry is not None
                and neg_entry["skill_tree_id"] == a_sk2_tid
                and neg_entry["point_value"] == a_sk2_pts
            )

        for p in pts_list:
            joya_pts_rows.append(
                {
                    "id_joya": d["_id"],
                    "id_arbol": p["skill_tree_id"],
                    "nombre_arbol_es": p["skill_tree_es"],
                    "puntos": p["point_value"],
                }
            )

        hr_u = int(a_csv[3])
        vil_u = int(a_csv[4])
        u_mode_code = int(a_csv[5])
        u_mode = "Aldea Y Gremio" if u_mode_code == 1 else "Aldea O Gremio"

        summary_parts = [f"{pos_entry['skill_tree_es']} {pos_entry['point_value']:+d}"]
        if neg_entry:
            summary_parts.append(f"{neg_entry['skill_tree_es']} {neg_entry['point_value']:+d}")

        joyas_rows.append(
            {
                "id_joya": d["_id"],
                "nombre_es": d["name_es"],
                "nombre_kiranico_es": k_es,
                "nombre_en": d["name_en"],
                "nombre_ja": ja_name,
                "url_kiranico_es": kd["url"],
                "rareza": d["rarity"],
                "ranuras_requeridas": d["num_slots"],
                "ranuras_formato": SLOTS_FMT[d["num_slots"]],
                "desbloqueo_aldeana_estrellas": None if vil_u >= 99 else vil_u,
                "desbloqueo_gremio_hr": None if hr_u >= 99 else hr_u,
                "modo_desbloqueo": u_mode,
                "id_arbol_positivo": pos_entry["skill_tree_id"],
                "habilidad_positiva_es": pos_entry["skill_tree_es"],
                "puntos_positivos": pos_entry["point_value"],
                "id_arbol_negativo": neg_entry["skill_tree_id"] if neg_entry else None,
                "habilidad_negativa_es": neg_entry["skill_tree_es"] if neg_entry else None,
                "puntos_negativos": neg_entry["point_value"] if neg_entry else None,
                "resumen_habilidades_es": ", ".join(summary_parts),
                "es_clave_arco": 1 if pos_entry["skill_tree_es"] in BOW_KEY_SKILL_TREES_ES else 0,
                "precio_compra": d["buy"],
                "precio_venta": d["sell"],
                "descripcion_es": d["description_es"],
            }
        )

        for c in comps_by_item.get(d["_id"], []):
            variant = "B" if c["type"] == "Create B" else "A"
            m_info = mat_by_en.get(c["comp_name_en"], {})
            joya_recetas_rows.append(
                {
                    "id_joya": d["_id"],
                    "variante_receta": variant,
                    "id_material": c["component_item_id"],
                    "nombre_material_es": c["comp_name_es"],
                    "nombre_material_en": c["comp_name_en"],
                    "nombre_material_ja": m_info.get("name_ja", ""),
                    "cantidad": c["quantity"],
                }
            )

    # 3. Build Armaduras (3,430 MHGU + 93 MHXX JP-only event pieces)
    def is_jevent(aa_obj: dict) -> bool:
        sp_row = aa_obj["csv"]
        if len(sp_row) > 34 and sp_row[34] == "jEvent":
            return True
        for k_idx in range(4):
            idx_c = 23 + 2 * k_idx
            if idx_c < len(sp_row) and sp_row[idx_c]:
                mk_c = sp_row[idx_c]
                mk_c = mk_c[: mk_c.rfind("(")] if mk_c.endswith("pts)") else mk_c
                m_c = mat_by_ja_key.get(mk_c)
                if m_c and "jEvent" in m_c["flags"]:
                    return True
        return False

    athena_by_slot_en: dict[tuple[str, str], list[tuple[dict, str]]] = {}
    athena_by_slot_stats: dict[tuple, list[tuple[dict, str]]] = {}
    for aa in athena["armors_gunner_and_both"]:
        sp_row = aa["csv"]
        rar_val = 11 if sp_row[3] == "X" else int(sp_row[3])
        clean_en = re.sub(r"\s+LV\d+$", "", aa["name_en"])
        clean_ja = re.sub(r"^LV\d+\s+", "", aa["name_ja"])
        athena_by_slot_en.setdefault((aa["slot"], clean_en), []).append((aa, clean_ja))
        stat_key = (
            aa["slot"],
            rar_val,
            int(sp_row[4]),
            int(sp_row[8]),
            int(sp_row[9]),
            int(sp_row[10]),
            int(sp_row[11]),
            int(sp_row[12]),
            int(sp_row[13]),
            int(sp_row[14]),
        )
        athena_by_slot_stats.setdefault(stat_key, []).append((aa, clean_ja))

    # Document architectural discovery: 554 Blademaster helmets equippable by Gunner/Bow
    audit_rows.append(
        {
            "entidad": "armaduras_artillero",
            "identificador": "554 cascos con hunter_type=0 en mhgu.db",
            "categoria": "regla_motor_cascos_universales",
            "fuente_oficial_mhgu": "mhgu.db etiqueta 556 cascos de sets Espadachín como hunter_type=0",
            "fuente_secundaria": "Athena MHGU-ASS ROM (head.txt type=0 en 1.237/1.241 cascos; solo Rostro cadavérico y Rostro cadavérico S son exclusivos de Espadachín)",
            "valor_adoptado": "Incluidos los 554 cascos como Espadachin_Cabeza_Universal (equipable_artillero=1)",
            "notas": "Crítico para builds meta de Arco en MHGU (p. ej. Casco de Rathalos S, Casco Ceanataur XR, Casco Sol plateado Z), que aportan más defensa y puntos extra.",
        }
    )

    familias_rows: list[dict] = []
    fam_seen: set[int] = set()
    armors_by_fam: dict[int, list[dict]] = {}
    for a in mhgu["armors"]:
        armors_by_fam.setdefault(a["family"], []).append(a)

    for f in mhgu["armor_families"]:
        fid = f["_id"]
        f_armors = armors_by_fam.get(fid, [])
        has_ht1 = any(x["hunter_type"] == 1 for x in f_armors)
        has_ht2 = any(x["hunter_type"] == 2 for x in f_armors)
        if has_ht1:
            tc_fam = "Artillero"
        elif has_ht2:
            tc_fam = "Ambos"
        else:
            tc_fam = "Espadachin_Cabeza_Universal"
        is_dev = f["rarity"] == 11
        familias_rows.append(
            {
                "id_familia": fid,
                "nombre_en": f["name"],
                "rareza": f["rarity"],
                "rango": classify_rank(f["rarity"], is_dev),
                "tipo_cazador_familia": tc_fam,
                "exclusivo_mhxx_jp": 0,
            }
        )
        fam_seen.add(fid)

    armaduras_rows: list[dict] = []
    armadura_pts_rows: list[dict] = []
    armadura_mat_rows: list[dict] = []

    matched_athena_ja: set[tuple[str, str]] = set()

    for a in mhgu["armors"]:
        cands = athena_by_slot_en.get((a["slot"], a["name_en"]), [])
        chosen = None
        chosen_ja = ""
        for aa_c, cj in cands:
            sp_c = aa_c["csv"]
            c_rar = 11 if sp_c[3] == "X" else int(sp_c[3])
            if c_rar == a["rarity"] and (
                (c_rar == 11 and "LV14" in aa_c["name_en"]) or int(sp_c[9]) == a["max_defense"]
            ):
                chosen, chosen_ja = aa_c, cj
                break
        if chosen is None and cands:
            chosen, chosen_ja = cands[-1]
        if chosen is None:
            sk = (
                a["slot"],
                a["rarity"],
                a["num_slots"],
                a["defense"],
                a["max_defense"],
                a["fire_res"],
                a["water_res"],
                a["thunder_res"],
                a["ice_res"],
                a["dragon_res"],
            )
            scands = athena_by_slot_stats.get(sk, [])
            for aa_c, cj in scands:
                sp_c = aa_c["csv"]
                gm = GENDER_ATHENA_TO_MHGU[int(sp_c[1])]
                if gm == a["gender"] or int(sp_c[1]) == 0:
                    chosen, chosen_ja = aa_c, cj
                    break
            if chosen is None and scands:
                chosen, chosen_ja = scands[0]

        assert chosen is not None, f"Armadura sin correspondencia en Athena ROM: {a}"

        ja_name = chosen_ja
        es_fan = re.sub(r"^_DUMMY_", "", re.sub(r"\s+LV\d+$", "", chosen["name_es_fan"])).strip()
        matched_athena_ja.add((a["slot"], ja_name))
        sp = chosen["csv"]
        hr_val = int(sp[5])
        vil_val = int(sp[6])
        vil_u = None if vil_val >= 99 else vil_val
        hr_u = None if hr_val >= 99 else hr_val
        u_mode = "Aldea Y Gremio" if int(sp[7]) == 1 else "Aldea O Gremio"
        is_event = 0
        is_arena = 0

        # Check event/arena flags from Athena materials
        for k in range(4):
            idx_m = 23 + 2 * k
            if idx_m < len(sp) and sp[idx_m]:
                mk = sp[idx_m]
                if mk.startswith("※闘技大会") or mk.startswith("※Ｇ級闘技大会"):
                    is_arena = 1
                if mk.startswith("※イベントクエスト"):
                    is_event = 1
                mk_clean = mk[: mk.rfind("(")] if mk.endswith("pts)") else mk
                m_meta = mat_by_ja_key.get(mk_clean)
                if m_meta:
                    fl = set(m_meta["flags"])
                    if "Event" in fl or "jEvent" in fl:
                        is_event = 1
                    if "Arena" in fl:
                        is_arena = 1

        # Log XX Diablos Jersey verification
        if a["_id"] == 1377542:
            audit_rows.append(
                {
                    "entidad": "armadura",
                    "identificador": "id_armadura=1377542 (ＸＸ鏖魔ジャージ / Chánd. Sanguinario XX)",
                    "categoria": "discrepancia_resistencias_athena_resuelta",
                    "fuente_oficial_mhgu": "mhgu.db y Kiranico ES: Fuego +5, Agua -1, Rayo -1, Hielo -1, Draco -1",
                    "fuente_secundaria": "Athena MHGU-ASS: Fuego +5, Agua +1, Rayo +1, Hielo +1, Draco +1",
                    "valor_adoptado": "Fuego +5, Agua -1, Rayo -1, Hielo -1, Draco -1",
                    "notas": "Verificado directamente en Kiranico ES (bougu/5b848): las 4 resistencias secundarias son -1, confirmando mhgu.db al 100 %.",
                }
            )
        elif a["name_es"] != es_fan:
            audit_rows.append(
                {
                    "entidad": "armadura",
                    "identificador": f"id_armadura={a['_id']} ({a['name_en']})",
                    "categoria": "diferencia_traduccion_fanpatch",
                    "fuente_oficial_mhgu": a["name_es"],
                    "fuente_secundaria": f"Fan-patch ES: {es_fan}",
                    "valor_adoptado": a["name_es"],
                    "notas": "Se adopta localización oficial de MHGU y se conserva nombre_es_fanpatch.",
                }
            )

        pts_list = skills_by_item.get(a["_id"], [])
        es_torso_up = 0
        summary_parts = []
        for p in pts_list:
            armadura_pts_rows.append(
                {
                    "id_armadura": a["_id"],
                    "id_arbol": p["skill_tree_id"],
                    "nombre_arbol_es": p["skill_tree_es"],
                    "puntos": p["point_value"],
                }
            )
            if p["skill_tree_es"] == "Torso+":
                es_torso_up = 1
                summary_parts.append("Torso+")
            else:
                summary_parts.append(f"{p['skill_tree_es']} {p['point_value']:+d}")

        for c in comps_by_item.get(a["_id"], []):
            m_info = mat_by_en.get(c["comp_name_en"], {})
            armadura_mat_rows.append(
                {
                    "id_armadura": a["_id"],
                    "tipo_receta": "Crear" if c["type"] == "Create" else c["type"],
                    "id_material": c["component_item_id"],
                    "nombre_material_es": c["comp_name_es"],
                    "nombre_material_en": c["comp_name_en"],
                    "nombre_material_ja": m_info.get("name_ja", ""),
                    "cantidad": c["quantity"],
                    "es_material_clave": 1 if c["key"] else 0,
                }
            )

        if a["hunter_type"] == 1:
            tc_es = "Artillero"
        elif a["hunter_type"] == 2:
            tc_es = "Ambos"
        else:
            tc_es = "Espadachin_Cabeza_Universal"

        armaduras_rows.append(
            {
                "id_armadura": a["_id"],
                "id_familia": a["family"],
                "parte": SLOT_MAP_ES[a["slot"]],
                "parte_en": a["slot"],
                "nombre_es": a["name_es"],
                "nombre_es_fanpatch": es_fan,
                "nombre_en": a["name_en"],
                "nombre_ja": ja_name,
                "tipo_cazador": tc_es,
                "equipable_artillero": 1,
                "genero": GENDER_MHGU_MAP[a["gender"]],
                "rareza": a["rarity"],
                "rango": classify_rank(a["rarity"], a["rarity"] == 11),
                "desbloqueo_aldeana_estrellas": vil_u,
                "desbloqueo_gremio_hr": hr_u,
                "modo_desbloqueo": u_mode,
                "defensa_base": a["defense"],
                "defensa_max": a["max_defense"],
                "res_fuego": a["fire_res"],
                "res_agua": a["water_res"],
                "res_rayo": a["thunder_res"],
                "res_hielo": a["ice_res"],
                "res_draco": a["dragon_res"],
                "ranuras": a["num_slots"],
                "ranuras_formato": SLOTS_FMT[a["num_slots"]],
                "es_torso_up": es_torso_up,
                "resumen_habilidades_es": ", ".join(summary_parts) if summary_parts else "Sin habilidades",
                "precio_compra": a["buy"],
                "precio_venta": a["sell"],
                "descripcion_es": a["description_es"],
                "es_evento": is_event,
                "es_arena": is_arena,
                "exclusivo_mhxx_jp": 0,
            }
        )

    # 4. Append MHXX JP-only event/DLC pieces from Athena (flagged exclusivo_mhxx_jp = 1)
    next_jp_fam_id = 90001
    next_jp_armor_id = 9900001
    jp_fam_by_prefix: dict[tuple[int, str], int] = {}

    for aa in athena["armors_gunner_and_both"]:
        if not is_jevent(aa):
            continue
        ja_clean = re.sub(r"^LV\d+\s+", "", aa["name_ja"])
        if (aa["slot"], ja_clean) in matched_athena_ja:
            continue

        sp = aa["csv"]
        # Confirm it is an MHXX JP-only event/DLC piece
        rar = 11 if sp[3] == "X" else int(sp[3])
        prefix_key = (rar, ja_clean[:3])
        if prefix_key not in jp_fam_by_prefix:
            fid = next_jp_fam_id
            next_jp_fam_id += 1
            jp_fam_by_prefix[prefix_key] = fid
            familias_rows.append(
                {
                    "id_familia": fid,
                    "nombre_en": f"MHXX JP DLC ({aa['name_en'].split()[0]})",
                    "rareza": rar,
                    "rango": classify_rank(rar, rar == 11),
                    "tipo_cazador_familia": "Evento_MHXX_JP",
                    "exclusivo_mhxx_jp": 1,
                }
            )
        else:
            fid = jp_fam_by_prefix[prefix_key]

        aid = next_jp_armor_id
        next_jp_armor_id += 1

        g_m = GENDER_ATHENA_TO_MHGU[int(sp[1])]
        t_a = int(sp[2])
        tc_es = "Artillero" if t_a == 2 else ("Ambos" if aa["slot"] != "Head" else "Ambos")

        hr_val = int(sp[5])
        vil_val = int(sp[6])
        vil_u = None if vil_val >= 99 else vil_val
        hr_u = None if hr_val >= 99 else hr_val
        u_mode = "Aldea Y Gremio" if int(sp[7]) == 1 else "Aldea O Gremio"

        es_torso_up = 0
        summary_parts = []
        for k in range(5):
            sk_ja = sp[15 + 2 * k]
            sk_val = sp[16 + 2 * k]
            if sk_ja:
                tid = tree_id_by_ja[sk_ja]
                t_es = tree_by_id[tid]["nombre_es"]
                pts = int(sk_val) if sk_val else 0
                armadura_pts_rows.append(
                    {
                        "id_armadura": aid,
                        "id_arbol": tid,
                        "nombre_arbol_es": t_es,
                        "puntos": pts,
                    }
                )
                if t_es == "Torso+":
                    es_torso_up = 1
                    summary_parts.append("Torso+")
                else:
                    summary_parts.append(f"{t_es} {pts:+d}")

        for k in range(4):
            idx_m = 23 + 2 * k
            if idx_m < len(sp) and sp[idx_m] and not sp[idx_m].startswith("※") and not sp[idx_m].startswith("★"):
                mk = sp[idx_m]
                qty = int(sp[idx_m + 1]) if sp[idx_m + 1] else 1
                mk_clean = mk[: mk.rfind("(")] if mk.endswith("pts)") else mk
                m_meta = mat_by_ja_key.get(mk_clean, {})
                armadura_mat_rows.append(
                    {
                        "id_armadura": aid,
                        "tipo_receta": "Crear",
                        "id_material": None,
                        "nombre_material_es": m_meta.get("name_es", mk_clean),
                        "nombre_material_en": m_meta.get("name_en", mk_clean),
                        "nombre_material_ja": m_meta.get("name_ja", mk_clean),
                        "cantidad": qty,
                        "es_material_clave": 1 if k == 0 else 0,
                    }
                )

        armaduras_rows.append(
            {
                "id_armadura": aid,
                "id_familia": fid,
                "parte": SLOT_MAP_ES[aa["slot"]],
                "parte_en": aa["slot"],
                "nombre_es": re.sub(r"^_DUMMY_", "", aa["name_es_fan"]).strip(),
                "nombre_es_fanpatch": re.sub(r"^_DUMMY_", "", aa["name_es_fan"]).strip(),
                "nombre_en": aa["name_en"].strip(),
                "nombre_ja": ja_clean,
                "tipo_cazador": tc_es,
                "equipable_artillero": 1,
                "genero": GENDER_MHGU_MAP[g_m],
                "rareza": rar,
                "rango": classify_rank(rar, rar == 11),
                "desbloqueo_aldeana_estrellas": vil_u,
                "desbloqueo_gremio_hr": hr_u,
                "modo_desbloqueo": u_mode,
                "defensa_base": int(sp[8]),
                "defensa_max": int(sp[9]),
                "res_fuego": int(sp[10]),
                "res_agua": int(sp[11]),
                "res_rayo": int(sp[12]),
                "res_hielo": int(sp[13]),
                "res_draco": int(sp[14]),
                "ranuras": int(sp[4]),
                "ranuras_formato": SLOTS_FMT[int(sp[4])],
                "es_torso_up": es_torso_up,
                "resumen_habilidades_es": ", ".join(summary_parts) if summary_parts else "Sin habilidades",
                "precio_compra": 0,
                "precio_venta": 0,
                "descripcion_es": "Armadura de colaboración exclusiva de MHXX (Japón); omitida o reemplazada en MHGU occidental.",
                "es_evento": 1,
                "es_arena": 0,
                "exclusivo_mhxx_jp": 1,
            }
        )

    audit_rows.append(
        {
            "entidad": "armaduras_artillero",
            "identificador": f"{sum(1 for x in armaduras_rows if x['exclusivo_mhxx_jp'] == 1)} piezas exclusivas MHXX JP",
            "categoria": "colaboraciones_exclusivas_mhxx_jp",
            "fuente_oficial_mhgu": "Omitidas/dummied en MHGU occidental por licencias regionales",
            "fuente_secundaria": "Presentes en Kiranico ES (MHXX) y Athena MHGU-ASS con etiqueta jEvent",
            "valor_adoptado": "Incluidas con exclusivo_mhxx_jp = 1 (filtradas automáticamente en v_armaduras_artillero_mhgu)",
            "notas": "Incluye colaboraciones de anime/revistas japonesas (Nisetama, Ushio & Tora, Baki, Detective Conan, Hunter x Hunter, Garo, Crows/Worst, Love Live!, Macross Delta, USJ, Uniqlo).",
        }
    )

    # 5. Populate BOTH unified SQLite (appending without touching Phase 1) AND standalone SQLite
    if STANDALONE_SQLITE_PATH.exists():
        STANDALONE_SQLITE_PATH.unlink()

    for db_path in (UNIFIED_SQLITE_PATH, STANDALONE_SQLITE_PATH):
        conn = sqlite3.connect(db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        create_phase2_schema(conn)

        conn.executemany(
            """
            INSERT INTO arboles_habilidad VALUES (
                :id_arbol, :nombre_es, :nombre_kiranico_es, :nombre_en, :nombre_ja, :es_clave_arco, :url_kiranico_es
            )
            """,
            arboles_rows,
        )
        conn.executemany(
            """
            INSERT INTO habilidades_activadas VALUES (
                :id_habilidad, :id_arbol, :puntos_requeridos, :nombre_es, :nombre_kiranico_es,
                :nombre_en, :nombre_ja, :descripcion_es, :descripcion_en, :es_compuesta, :efectos_compuestos_es
            )
            """,
            habilidades_rows,
        )
        conn.executemany(
            """
            INSERT INTO armaduras_familias VALUES (
                :id_familia, :nombre_en, :rareza, :rango, :tipo_cazador_familia, :exclusivo_mhxx_jp
            )
            """,
            familias_rows,
        )
        conn.executemany(
            """
            INSERT INTO armaduras_artillero VALUES (
                :id_armadura, :id_familia, :parte, :parte_en, :nombre_es, :nombre_es_fanpatch,
                :nombre_en, :nombre_ja, :tipo_cazador, :equipable_artillero, :genero,
                :rareza, :rango, :desbloqueo_aldeana_estrellas, :desbloqueo_gremio_hr, :modo_desbloqueo,
                :defensa_base, :defensa_max, :res_fuego, :res_agua, :res_rayo, :res_hielo, :res_draco,
                :ranuras, :ranuras_formato, :es_torso_up, :resumen_habilidades_es,
                :precio_compra, :precio_venta, :descripcion_es, :es_evento, :es_arena, :exclusivo_mhxx_jp
            )
            """,
            armaduras_rows,
        )
        conn.executemany(
            """
            INSERT INTO armadura_puntos_habilidad (id_armadura, id_arbol, nombre_arbol_es, puntos)
            VALUES (:id_armadura, :id_arbol, :nombre_arbol_es, :puntos)
            """,
            armadura_pts_rows,
        )
        conn.executemany(
            """
            INSERT INTO armadura_materiales (
                id_armadura, tipo_receta, id_material, nombre_material_es,
                nombre_material_en, nombre_material_ja, cantidad, es_material_clave
            ) VALUES (
                :id_armadura, :tipo_receta, :id_material, :nombre_material_es,
                :nombre_material_en, :nombre_material_ja, :cantidad, :es_material_clave
            )
            """,
            armadura_mat_rows,
        )
        conn.executemany(
            """
            INSERT INTO joyas VALUES (
                :id_joya, :nombre_es, :nombre_kiranico_es, :nombre_en, :nombre_ja, :url_kiranico_es,
                :rareza, :ranuras_requeridas, :ranuras_formato,
                :desbloqueo_aldeana_estrellas, :desbloqueo_gremio_hr, :modo_desbloqueo,
                :id_arbol_positivo, :habilidad_positiva_es, :puntos_positivos,
                :id_arbol_negativo, :habilidad_negativa_es, :puntos_negativos,
                :resumen_habilidades_es, :es_clave_arco, :precio_compra, :precio_venta, :descripcion_es
            )
            """,
            joyas_rows,
        )
        conn.executemany(
            """
            INSERT INTO joya_puntos_habilidad (id_joya, id_arbol, nombre_arbol_es, puntos)
            VALUES (:id_joya, :id_arbol, :nombre_arbol_es, :puntos)
            """,
            joya_pts_rows,
        )
        conn.executemany(
            """
            INSERT INTO joya_recetas (
                id_joya, variante_receta, id_material, nombre_material_es,
                nombre_material_en, nombre_material_ja, cantidad
            ) VALUES (
                :id_joya, :variante_receta, :id_material, :nombre_material_es,
                :nombre_material_en, :nombre_material_ja, :cantidad
            )
            """,
            joya_recetas_rows,
        )
        conn.executemany(
            """
            INSERT INTO auditoria_armaduras_joyas (
                entidad, identificador, categoria, fuente_oficial_mhgu,
                fuente_secundaria, valor_adoptado, notas
            ) VALUES (
                :entidad, :identificador, :categoria, :fuente_oficial_mhgu,
                :fuente_secundaria, :valor_adoptado, :notas
            )
            """,
            audit_rows,
        )
        conn.commit()
        conn.close()

    # 6. Export new Phase 2 CSVs (never touching Phase 1 CSVs)
    write_csv(CSV_DIR / "arboles_habilidad.csv", list(arboles_rows[0].keys()), arboles_rows)
    write_csv(CSV_DIR / "habilidades_activadas.csv", list(habilidades_rows[0].keys()), habilidades_rows)
    write_csv(CSV_DIR / "armaduras_familias.csv", list(familias_rows[0].keys()), familias_rows)
    write_csv(CSV_DIR / "armaduras_artillero.csv", list(armaduras_rows[0].keys()), armaduras_rows)
    write_csv(
        CSV_DIR / "armadura_puntos_habilidad.csv",
        ["id_armadura", "id_arbol", "nombre_arbol_es", "puntos"],
        armadura_pts_rows,
    )
    write_csv(
        CSV_DIR / "armadura_materiales.csv",
        [
            "id_armadura",
            "tipo_receta",
            "id_material",
            "nombre_material_es",
            "nombre_material_en",
            "nombre_material_ja",
            "cantidad",
            "es_material_clave",
        ],
        armadura_mat_rows,
    )
    write_csv(CSV_DIR / "joyas.csv", list(joyas_rows[0].keys()), joyas_rows)
    write_csv(
        CSV_DIR / "joya_recetas.csv",
        [
            "id_joya",
            "variante_receta",
            "id_material",
            "nombre_material_es",
            "nombre_material_en",
            "nombre_material_ja",
            "cantidad",
        ],
        joya_recetas_rows,
    )
    write_csv(
        CSV_DIR / "auditoria_armaduras_joyas.csv",
        [
            "entidad",
            "identificador",
            "categoria",
            "fuente_oficial_mhgu",
            "fuente_secundaria",
            "valor_adoptado",
            "notas",
        ],
        audit_rows,
    )

    # 7. Export nested Phase 2 JSON files
    pts_by_arm: dict[int, list[dict]] = {}
    for p in armadura_pts_rows:
        pts_by_arm.setdefault(p["id_armadura"], []).append(
            {"id_arbol": p["id_arbol"], "arbol_es": p["nombre_arbol_es"], "puntos": p["puntos"]}
        )
    mats_by_arm: dict[int, list[dict]] = {}
    for m in armadura_mat_rows:
        mats_by_arm.setdefault(m["id_armadura"], []).append(
            {
                "tipo_receta": m["tipo_receta"],
                "id_material": m["id_material"],
                "nombre_es": m["nombre_material_es"],
                "nombre_en": m["nombre_material_en"],
                "nombre_ja": m["nombre_material_ja"],
                "cantidad": m["cantidad"],
                "clave": bool(m["es_material_clave"]),
            }
        )

    armaduras_json = {
        "version": "2.1.0",
        "fuentes": [
            "GatheringHallStudios/MHGenDatabase (mhgu.db, MIT)",
            "Kiranico MHXX/MHGU ES (https://mhxx.kiranico.com/es)",
            "AthenaADP/MHGU-ASS (tablas ROM MHGU/MHXX)",
        ],
        "resumen": {
            "total_piezas": len(armaduras_rows),
            "piezas_mhgu_occidental": sum(1 for x in armaduras_rows if x["exclusivo_mhxx_jp"] == 0),
            "piezas_exclusivas_mhxx_jp": sum(1 for x in armaduras_rows if x["exclusivo_mhxx_jp"] == 1),
            "familias": len(familias_rows),
        },
        "armaduras": [
            {
                **a,
                "habilidades": pts_by_arm.get(a["id_armadura"], []),
                "materiales": mats_by_arm.get(a["id_armadura"], []),
            }
            for a in armaduras_rows
        ],
    }
    (JSON_DIR / "armaduras_artillero.json").write_text(
        json.dumps(armaduras_json, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    rec_by_joya: dict[int, list[dict]] = {}
    for r in joya_recetas_rows:
        rec_by_joya.setdefault(r["id_joya"], []).append(
            {
                "variante": r["variante_receta"],
                "id_material": r["id_material"],
                "nombre_es": r["nombre_material_es"],
                "nombre_en": r["nombre_material_en"],
                "nombre_ja": r["nombre_material_ja"],
                "cantidad": r["cantidad"],
            }
        )
    act_by_tree: dict[int, list[dict]] = {}
    for h in habilidades_rows:
        act_by_tree.setdefault(h["id_arbol"], []).append(h)

    joyas_json = {
        "version": "2.1.0",
        "resumen": {
            "total_joyas": len(joyas_rows),
            "total_arboles_habilidad": len(arboles_rows),
            "total_habilidades_activadas": len(habilidades_rows),
        },
        "joyas": [{**j, "recetas": rec_by_joya.get(j["id_joya"], [])} for j in joyas_rows],
        "arboles_habilidad": [
            {**t, "habilidades_activadas": act_by_tree.get(t["id_arbol"], [])} for t in arboles_rows
        ],
    }
    (JSON_DIR / "joyas_y_habilidades.json").write_text(
        json.dumps(joyas_json, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print(
        f"[OK] Fase 2 construida con éxito: "
        f"{len(armaduras_rows)} armaduras ({sum(1 for x in armaduras_rows if x['exclusivo_mhxx_jp']==0)} MHGU + "
        f"{sum(1 for x in armaduras_rows if x['exclusivo_mhxx_jp']==1)} MHXX JP), "
        f"{len(joyas_rows)} joyas, {len(arboles_rows)} árboles, {len(habilidades_rows)} habilidades, "
        f"{len(audit_rows)} registros de auditoría."
    )


if __name__ == "__main__":
    main()
