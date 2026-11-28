#!/usr/bin/env python3
"""
ETL reproducible y validación cruzada de datos base para MHGU Elemental Bow Rebalance.

Entradas:
  - data/raw/kiranico_es/       (Kiranico MHXX/MHGU en español: 107 arcos / 735 niveles y 130 monstruos)
  - data/raw/mhgu_db_subset.json (GatheringHallStudios MHGenDatabase MIT: validación cruzada)
  - reference/arcos_ultima_mejora.csv (extracción histórica de referencia para auditoría)

Salidas:
  - data/mhgu_elemental_bow.sqlite
  - data/csv/*.csv
  - data/json/arcos.json
  - data/json/hitzonas.json
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import sqlite3
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
RAW_KIRANICO = ROOT / "data" / "raw" / "kiranico_es"
RAW_MHGU_SUBSET = ROOT / "data" / "raw" / "mhgu_db_subset.json"
REF_FINAL_CSV = ROOT / "reference" / "arcos_ultima_mejora.csv"

OUT_SQLITE = ROOT / "data" / "mhgu_elemental_bow.sqlite"
OUT_CSV_DIR = ROOT / "data" / "csv"
OUT_JSON_DIR = ROOT / "data" / "json"

# Bitmask de recubrimientos en mhgu.db (11 bits)
COATING_BITS = [
    (1024, "power_1", "Pot1"),
    (512, "power_2", "Pot2"),
    (256, "elemento_1", "Ele1"),
    (128, "elemento_2", "Ele2"),
    (64, "corto_alcance", "CAlc"),
    (32, "veneno", "Ven"),
    (16, "paralisis", "Par"),
    (8, "sueno", "Sue"),
    (4, "fatiga", "Fat"),
    (2, "explosivo", "Nit"),
    (1, "pintura", "Pin"),
]

ELEM_KIR_TO_EN = {
    "Lla": "Fire",
    "Agu": "Water",
    "Ray": "Thunder",
    "Con": "Ice",
    "Dra": "Dragon",
    "Nit": "Blastblight",
}

ELEM_EN_TO_ES = {
    "": "Ninguno",
    "Fire": "Fuego",
    "Water": "Agua",
    "Ice": "Hielo",
    "Thunder": "Trueno",
    "Dragon": "Dragon",
    "Blastblight": "Explosion",
}

SHOT_KIR_TO_EN = {
    "Salva": "Rapid",
    "Perforante": "Pierce",
    "Abanico": "Spread",
    "D. pesado": "Heavy",
}

ARC_KIR_TO_EN = {
    "Tiro en arco: Foco": ("Foco", "Focus"),
    "Tiro en arco: Amplio": ("Amplio", "Wide"),
    "Tiro en arco: Explos.": ("Explosivo", "Blast"),
}

STATUS_META = {
    "Ven": ("Veneno", "Poison"),
    "Sue": ("Sueno", "Sleep"),
    "Par": ("Paralisis", "Para"),
    "Aturd": ("Aturdimiento", "KO"),
    "Fat": ("Fatiga", "Exhaust"),
    "Salto": ("Salto", "Jump"),
    "Monta": ("Monta", "Mount"),
    "Nit": ("Nitro", "Blast"),
}

# Condiciones semánticas verificadas para las tablas de hitzone A / B / C
STATE_CONDITIONS: dict[str, dict[str, tuple[str, str]]] = {
    "65376": {"A": ("Normal", "Normal"), "B": ("Partes rotas", "Broken Parts")},
    "65776": {"A": ("Normal", "Normal"), "B": ("Comiendo miel / Guardia", "Eating Honey / Braced")},
    "60e36": {"A": ("Normal", "Normal"), "B": ("Partes rotas", "Broken Parts")},
    "6a756": {"A": ("Normal", "Normal"), "B": ("Orejas / Garras rotas", "Broken Ears / Claws")},
    "a6b96": {"A": ("Normal", "Normal"), "B": ("Cresta rota", "Broken Crest")},
    "63906": {"A": ("Normal", "Normal"), "B": ("Cola inflada (Con roca)", "Inflated Tail")},
    "64ad6": {"A": ("Normal", "Normal"), "B": ("Cola inflada (Con roca)", "Inflated Tail")},
    "6da86": {"A": ("Normal", "Normal"), "B": ("En guardia / Caparazón roto", "Guarding / Broken Shell")},
    "67db6": {"A": ("Normal", "Normal"), "B": ("Caparazón o pinza rotos", "Broken Shell / Claw")},
    "63d0d": {"A": ("Normal", "Normal"), "B": ("Vientre inflado / Cresta rota", "Inflated Belly / Broken Hair")},
    "69879": {"A": ("Normal (Sin barro)", "Normal"), "B": ("Cubierto de barro", "Mud Covered")},
    "6eed6": {"A": ("Normal", "Normal"), "B": ("Pecho / Partes rotas", "Broken Chest / Parts")},
    "6e7b6": {"A": ("Normal / Inflado", "Normal / Inflated"), "B": ("Armadura de hielo", "Ice Armor")},
    "d6d86": {"A": ("Normal", "Normal"), "B": ("Colgado del techo / Cuello estirado", "Hanging / Stretched")},
    "60750": {"A": ("Con piel (Gypceros)", "With Hide"), "B": ("Sin piel (Manto roto)", "No Hide")},
    "06eb6": {"A": ("Normal", "Normal"), "B": ("Cabeza / Alas rotas", "Broken Head / Wings")},
    "76946": {"A": ("Normal", "Normal"), "B": ("Cabeza / Alas rotas", "Broken Head / Wings")},
    "06036": {"A": ("Normal", "Normal"), "B": ("Cabeza / Alas rotas", "Broken Head / Wings")},
    "d6846": {"A": ("Normal", "Normal"), "B": ("Cabeza / Alas rotas", "Broken Head / Wings")},
    "63706": {"A": ("Normal", "Normal"), "B": ("Pescado fuera de la arena / Úvula expuesta", "Fished Out")},
    "6bb96": {"A": ("Normal", "Normal"), "B": ("Cráneo de Gravios / Sin concha", "Skull Shell / No Shell")},
    "6a044": {"A": ("Concha de Gravios / Glavenus", "Gravios / Glavenus Shell"), "B": ("Sin concha / Afilando", "No Shell")},
    "69a46": {"A": ("Normal", "Normal"), "B": ("Fatigado / Órganos resonantes rotos", "Fatigued / Broken")},
    "6a856": {"A": ("Normal", "Normal"), "B": ("Enfurecido", "Enraged")},
    "63506": {"A": ("Normal", "Normal"), "B": ("Enfurecido", "Enraged")},
    "68046": {"A": ("Normal", "Normal"), "B": ("Espalda rota", "Broken Back")},
    "65076": {"A": ("Normal", "Normal"), "B": ("Mandíbula rota", "Broken Jaw")},
    "60436": {"A": ("Normal", "Normal"), "B": ("Mandíbula rota", "Broken Jaw")},
    "647d6": {"A": ("Normal", "Normal"), "B": ("Cargado eléctricamente", "Charged")},
    "6e0b6": {"A": ("Normal", "Normal"), "B": ("Sobrecargado eléctricamente", "Ultra Charged")},
    "6e5b6": {"A": ("Normal", "Normal"), "B": ("Enfurecido / Garras rotas", "Enraged / Broken Claws")},
    "6bbe8": {
        "A": ("Normal", "Normal"),
        "B": ("Enfurecido / Garras rotas", "Enraged / Broken"),
        "C": ("Cubierto de burbujas (Estado Vidente)", "Bubble Shroud"),
    },
    "649d6": {
        "A": ("Normal (Descargado)", "Normal"),
        "B": ("Partes rotas / Carga parcial", "Broken / Partial Charge"),
        "C": ("Cargado eléctricamente", "Charged"),
    },
    "67d50": {
        "A": ("Normal", "Normal"),
        "B": ("Cargado / Estado Celeste", "Charged / Boltreaver"),
        "C": ("Fatigado / Descargado", "Fatigued"),
    },
    "69e46": {"A": ("Normal", "Normal"), "B": ("Patas cubiertas de nieve", "Snow Armor")},
    "6a004": {"A": ("Normal", "Normal"), "B": ("Cubierto de hielo / Roto", "Ice Armor / Broken")},
    "6aa56": {"A": ("Normal (Incluye estados de hoja de cola)", "Normal (With Tail States)"), "B": ("Garganta ígnea (Con magma)", "Heated Throat")},
    "63a06": {"A": ("Normal", "Normal"), "B": ("Garganta / Cola ígneas (Al rojo vivo)", "Heated / Explosive State")},
    "677b6": {"A": ("Armadura de lava enfriada (Endurecida)", "Cooled Lava"), "B": ("Lava fundida / Armadura rota", "Molten Lava / Broken")},
    "60336": {"A": ("Normal", "Normal"), "B": ("Estado Frenesí (Con cuernos)", "Frenzy / Virused")},
    "680d5": {"A": ("Normal", "Normal"), "B": ("Estado Frenesí / Superado", "Frenzy State")},
    "67eb6": {"A": ("Normal", "Normal"), "B": ("Escamas erizadas / Partes rotas", "Agitated Scales / Broken")},
    "6ab56": {"A": ("Normal", "Normal"), "B": ("Jorobas rotas (Heridas)", "Broken Humps")},
    "68746": {"A": ("Normal", "Normal"), "B": ("Enfurecido", "Enraged")},
    "6d486": {"A": ("Normal", "Normal"), "B": ("Enfurecido (Venas ígneas)", "Enraged")},
    "69596": {"A": ("Normal", "Normal"), "B": ("Pecho / Espalda / Alas rotos", "Broken Parts")},
    "60806": {"A": ("Normal", "Normal"), "B": ("Enfurecido / Vapor Masacre (Fases 1 y 2)", "Rage / Massacre Steam")},
    "63d06": {"A": ("Normal", "Normal"), "B": ("Enfurecido (Cuerpo electrificado)", "Enraged / Charged")},
    "65ed3": {"A": ("Baba normal (Amarilla/Verde)", "Normal Slime"), "B": ("Baba roja activa (Explosiva)", "Active Red Slime")},
    "68946": {"A": ("Normal", "Normal"), "B": ("Cuernos / Garras alares rotos", "Broken Horns / Wingarms")},
    "63ddd": {"A": ("Normal", "Normal"), "B": ("Enfurecido (Pecho / Alas con dracoenergía)", "Enraged / Dragon Intake")},
    "63306": {"A": ("Normal / Dorado", "Normal / Golden"), "B": ("Enfurecido (Brazos endurecidos Rampage)", "Enraged / Hardened Arms")},
    "644d6": {"A": ("Normal (Dorado)", "Golden"), "B": ("Enfurecido (Brazos endurecidos Rampage)", "Enraged / Hardened Arms")},
    "6edb6": {"A": ("Normal", "Normal"), "B": ("Enfurecido (Músculos hinchados)", "Enraged")},
    "69446": {"A": ("Enfurecido base", "Base Enraged"), "B": ("Furia extrema (Dracoenergía)", "Apex Rage")},
    "6ebb6": {"A": ("Normal", "Normal"), "B": ("Barrera de viento negro", "Black Wind Barrier")},
    "69346": {"A": ("Visible (Normal)", "Normal"), "B": ("Camuflado (Invisible)", "Invisible")},
    "65a76": {"A": ("Normal", "Normal"), "B": ("Enfurecido (Aura de fuego / Polvo)", "Enraged / Flame Aura")},
    "68e56": {"A": ("Normal", "Normal"), "B": ("Espalda rota", "Broken Back")},
    "678b6": {"A": ("Normal", "Normal"), "B": ("Vientre herido (Roto)", "Wounded Belly")},
    "640d6": {"A": ("Normal", "Normal"), "B": ("Vientre herido (Roto)", "Wounded Belly")},
    "69946": {"A": ("Normal", "Normal"), "B": ("Enfurecido (Fase tormenta)", "Enraged / Storm Phase")},
    "65576": {"A": ("Forma ósea / Real", "Normal / True Form"), "B": ("Cubierto de moco azul / Enfurecido", "Mucus Covered / Enraged")},
    "6bd96": {"A": ("Modo terrestre (Fuego/Dragón)", "Ground Mode (Fire/Dragon)"), "B": ("Modo aéreo (Hielo/Trueno)", "Flight Mode (Ice/Thunder)")},
    "64dd4": {"A": ("Mecha activo (Trono de seda)", "Active Mech"), "B": ("Capullo / Gran núcleo expuesto", "Exposed Core")},
    "67306": {"A": ("Normal", "Normal"), "B": ("Enfurecido (Armadura ablandada)", "Enraged")},
    "6b886": {"A": ("Normal (Modo armadura eléctrica)", "Armor Mode / Enraged"), "B": ("Normal vulnerable", "Vulnerable State")},
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def split_ja_es(label: str) -> tuple[str, str]:
    last_cjk = -1
    for idx, ch in enumerate(label):
        if ("\u3000" <= ch <= "\u9fff") or ("\uff00" <= ch <= "\uffef") or ch in "・ー々〆〇":
            last_cjk = idx
    if last_cjk >= 0:
        ja = label[: last_cjk + 1].strip()
        es = label[last_cjk + 1 :].strip()
        if not es:
            es = ja
        return ja, es
    return "", label.strip()


def parse_tables_strict(section_text: str) -> list[tuple[list[str], list[list[str]]]]:
    lines = [
        line.strip()
        for line in section_text.splitlines()
        if line.strip().startswith("|") and line.strip().endswith("|")
    ]
    tables: list[tuple[list[str], list[list[str]]]] = []
    i = 0
    while i < len(lines):
        if i + 1 < len(lines) and re.match(r"^\|\s*---", lines[i + 1]):
            hdr = [c.strip() for c in lines[i].strip("|").split("|")]
            rows: list[list[str]] = []
            i += 2
            while i < len(lines) and not (
                i + 1 < len(lines) and re.match(r"^\|\s*---", lines[i + 1])
            ):
                rows.append([c.strip() for c in lines[i].strip("|").split("|")])
                i += 1
            tables.append((hdr, rows))
        else:
            i += 1
    return tables


def strip_level_suffix(name: str) -> str:
    return re.sub(r"\s+\d+$", "", name.strip())


def parse_kiranico_bows() -> list[dict[str, Any]]:
    yumi_parts = [
        (RAW_KIRANICO / fname).read_text(encoding="utf-8").rstrip("\n")
        for fname in ("yumi_1_8.md", "yumi_9_15.md", "yumi_16_21.md")
    ]
    yumi_raw = "".join(yumi_parts)

    families: list[dict[str, Any]] = []
    cur_fam: dict[str, Any] | None = None

    for line in yumi_raw.splitlines():
        s = line.strip()
        if not s.startswith("|") or s.startswith("| ---"):
            continue
        m_hdr = re.match(
            r"^\|\s*\[([^\]]+)\]\(https://mhxx\.kiranico\.com/es/buki/([0-9a-f]+)\)(.*)\|$",
            s,
        )
        if m_hdr:
            label, slug, rest = m_hdr.groups()
            name_ja, name_es = split_ja_es(label)
            branches = [
                {"from_lv": int(lv), "child_slug": c_slug, "child_label": c_lbl}
                for lv, c_lbl, c_slug in re.findall(
                    r"↳ LV(\d+) → \[([^\]]+)\]\(https://mhxx\.kiranico\.com/es/buki/([0-9a-f]+)\)",
                    rest,
                )
            ]
            cur_fam = {
                "slug": slug,
                "name_ja": name_ja,
                "name_es_kiranico_base": name_es,
                "branches": branches,
                "levels": [],
            }
            families.append(cur_fam)
            continue

        cols = [c.strip() for c in s.strip("|").split("|")]
        if cur_fam is not None and len(cols) >= 7 and re.search(r"\bLV\d+$", cols[0]):
            m_lv = re.match(r"^(.*)\s+LV(\d+)$", cols[0])
            assert m_lv is not None, f"Fila de nivel inesperada: {cols[0]}"
            lv_name, lv_num = m_lv.group(1).strip(), int(m_lv.group(2))
            extra = cols[2]

            el_m = re.search(r"\b(Lla|Agu|Ray|Con|Dra|Nit)\s*(\d+)", extra)
            el_en = ELEM_KIR_TO_EN[el_m.group(1)] if el_m else ""
            el_val = int(el_m.group(2)) if el_m else 0

            def_m = re.search(r"Def\+(\d+)", extra)
            defense = int(def_m.group(1)) if def_m else 0

            # Afinidad normal o frenesí (-25% +15% o -25%~+15%)
            aff_nums = [int(x) for x in re.findall(r"([+-]?\d+)%", extra)]
            aff_normal = aff_nums[0] if aff_nums else 0
            aff_frenzy = aff_nums[1] if len(aff_nums) > 1 else None

            sh_parts = [x.strip() for x in cols[3].split("<br>") if x.strip()]
            arc_es, arc_en = ARC_KIR_TO_EN[sh_parts[0]]
            charges: list[tuple[str, int] | None] = []
            for cp in sh_parts[1:]:
                if cp == "-":
                    charges.append(None)
                else:
                    cm = re.match(r"^(Salva|Perforante|Abanico|D\. pesado)\s+nv(\d+)$", cp)
                    assert cm is not None, f"Carga inesperada: {cp}"
                    charges.append((SHOT_KIR_TO_EN[cm.group(1)], int(cm.group(2))))

            slots = cols[5].count("◯")
            rare = int(cols[6].replace("Rare", "").replace("X", "11").strip())

            cur_fam["levels"].append(
                {
                    "nivel": lv_num,
                    "nombre_kiranico_es": lv_name,
                    "raw": int(cols[1]),
                    "el_en": el_en,
                    "el_val": el_val,
                    "defensa": defense,
                    "afinidad": aff_normal,
                    "afinidad_frenesi": aff_frenzy,
                    "tiro_arco_es": arc_es,
                    "tiro_arco_en": arc_en,
                    "charges": charges,
                    "slots": slots,
                    "rareza": rare,
                }
            )

    return families


def resolve_part_name(
    slug: str,
    state_code: str,
    row_idx: int,
    raw_part_es: str,
    db_part_en: str | None,
) -> tuple[str, str, int, int, str]:
    """
    Devuelve: (nombre_parte_es, nombre_parte_en, nombre_resuelto, es_slot_interno, notas)
    Corrige errores conocidos de traducción en Kiranico ES usando validación cruzada con mhgu.db.
    """
    # 1. Trío Fatalis (índices desplazados en Kiranico ES)
    if slug in ("6d3e6", "67306", "6b886"):
        fatalis_parts = [
            ("Cabeza", "Head"),
            ("Cuello", "Neck"),
            ("Pecho", "Chest / Belly"),
            ("Espalda / Caparazón", "Back / Shell"),
            ("Cola", "Tail"),
            ("Patas delanteras", "Front Legs"),
            ("Patas traseras", "Back Legs"),
            ("Alas", "Wings"),
        ]
        es_p, en_p = fatalis_parts[row_idx]
        note = ""
        if raw_part_es != es_p:
            note = f"Corregido desde Kiranico ES ('{raw_part_es}') mediante mhgu.db"
        return es_p, en_p, 1, 0, note

    # 2. Brachydios Colérico / Nuclear (65ed3)
    if slug == "65ed3":
        raging_parts = [
            ("Cuerno", "Horn"),
            ("Cabeza", "Head"),
            ("Torso", "Body"),
            ("Pata delantera (Izquierda)", "Left Arm"),
            ("Patas traseras", "Back Legs"),
            ("Cola", "Tail"),
            ("Punta de la cola", "Tail Tip"),
            ("Pata delantera (Derecha)", "Right Arm"),
        ]
        es_p, en_p = raging_parts[row_idx]
        note = ""
        if raw_part_es == "(Sin datos)":
            note = "Resuelto por alineación binaria con Brachydios y mhgu.db"
        return es_p, en_p, 1, 0, note

    # 3. Nerscylla (60750)
    if slug == "60750":
        nerscylla_map = {
            1: ("Aguijón / Púas venenosas", "Stinger / Poison Spikes"),
            5: ("Muslo", "Thigh"),
            6: ("Patas", "Legs"),
        }
        if row_idx in nerscylla_map:
            es_p, en_p = nerscylla_map[row_idx]
            return es_p, en_p, 1, 0, "Resuelto desde '(Sin datos)' mediante mhgu.db"

    # 4. Lao-Shan Lung (68e56)
    if slug == "68e56" and state_code == "A":
        lao_parts = [
            ("Cabeza", "Head", ""),
            ("Cuello", "Neck", ""),
            ("Boca (Interior)", "Mouth", "Kiranico ES tradujo '口内' como 'Agalla'"),
            ("Espalda", "Back", ""),
            ("Patas", "Legs", "Resuelto desde '(Sin datos)' mediante mhgu.db"),
            ("Estómago", "Belly", ""),
            ("Pecho / Vientre superior", "Chest / Upper Belly", "Resuelto desde '(Sin datos)'"),
            ("Cola", "Tail", "Kiranico ES tradujo '尻尾' como 'Pie'; verificado en mhgu.db (10/20/20)"),
        ]
        es_p, en_p, note = lao_parts[row_idx]
        return es_p, en_p, 1, 0, note
    if slug == "68e56" and state_code == "B":
        return "Espalda (Rota)", "Back (Break)", 1, 0, ""

    # 5. Daimyo Hermitaur (6da86) fila 7 estado B (slot interno desplazado)
    if slug == "6da86" and state_code == "B" and row_idx == 7:
        return (
            "(Slot interno sin uso)",
            "Unused / Shifted Internal Slot",
            0,
            1,
            "Fila residual de tabla binaria con desplazamiento de 2 columnas (Corte=0, Impacto=0); omitida en mhgu.db",
        )

    # 6. Shogun Ceanataur (6bb96) estado B
    if slug == "6bb96" and state_code == "B":
        if row_idx == 0:
            return "Caparazón (Cráneo de Gravios)", "Shell (Gravios Skull)", 1, 0, ""
        if row_idx == 1:
            return "Cuerpo expuesto (Sin concha)", "Exposed Body (No Shell)", 1, 0, "Desambiguado frente a fila 0"

    # 7. Astalos (649d6) duplicados Alas / Espalda
    if slug == "649d6":
        if state_code == "A" and row_idx == 3:
            return "Ala (Izquierda)", "Left Wing", 1, 0, "Desambiguado por ranura independiente de carga"
        if state_code == "A" and row_idx == 7:
            return "Ala (Derecha)", "Right Wing", 1, 0, "Desambiguado por ranura independiente de carga"
        if state_code == "B" and row_idx == 1:
            return "Espalda (Rota)", "Back (Break)", 1, 0, ""
        if state_code == "B" and row_idx == 3:
            return "Patas (Cargadas)", "Legs (Charged)", 1, 0, "Corregido desde 'Espalda' mediante mhgu.db"

    # 8. Glavenus (6aa56) 4 estados de hoja de cola en Tabla A
    if slug == "6aa56" and state_code == "A" and row_idx in (7, 8, 9, 10):
        glav_tails = {
            7: ("Cola (Hoja — Normal)", "Tail Blade (Normal)"),
            8: ("Cola (Hoja — Oxidada)", "Tail Blade (Rusted)"),
            9: ("Cola (Hoja — Al rojo vivo)", "Tail Blade (Heated)"),
            10: ("Cola (Hoja — Rota)", "Tail Blade (Broken)"),
        }
        es_p, en_p = glav_tails[row_idx]
        return es_p, en_p, 1, 0, "Subestado de la hoja de la cola de Glavenus"

    # 9. Gore Magala Caótico (680d5) garras alares asimétricas
    if slug == "680d5":
        if row_idx == 1:
            return "Garra alar derecha (Shagaru)", "R. Wing Talon", 1, 0, "Desambiguado mediante mhgu.db"
        if row_idx == 3:
            return "Garra alar izquierda (Gore)", "L. Wing Talon", 1, 0, "Desambiguado mediante mhgu.db"

    # 10. Gravios (69596) alas izquierda/derecha
    if slug == "69596" and row_idx in (4, 5):
        if row_idx == 4:
            return "Ala (Izquierda)", "Left Wing", 1, 0, ""
        return "Ala (Derecha)", "Right Wing", 1, 0, ""

    # 11. Diablos Masacre (60806) estado B (Cuerno x3 -> Cuerno, Cabeza Furia 2, Cabeza Furia 1)
    if slug == "60806" and state_code == "B":
        if row_idx == 0:
            return "Cuerno", "Horn", 1, 0, ""
        if row_idx == 1:
            return (
                "Cabeza (Masacre / Vapor Hirviente — Fase 2)",
                "Head (Massacre Rage 2)",
                1,
                0,
                "Corregido desde 'Cuerno' comparando con Cabeza (45/15/30) y mhgu.db",
            )
        if row_idx == 2:
            return (
                "Cabeza (Enfurecido — Fase 1)",
                "Head (Rage 1)",
                1,
                0,
                "Corregido desde 'Cuerno' comparando con Cabeza (45/15/30) y mhgu.db",
            )

    # 12. Ahtal-Neset (64dd4): sin etiquetas oficiales ni siquiera en Kiranico JP
    if slug == "64dd4":
        neset_notes = {
            ("A", 0): "Estructura blindada del mecha (NO DATA en Kiranico JP/ES)",
            ("A", 1): "Extremidades / Patas mecánicas (NO DATA en Kiranico JP/ES)",
            ("A", 2): "Armazón secundario (NO DATA en Kiranico JP/ES)",
            ("A", 3): "Base / Cola mecánica (NO DATA en Kiranico JP/ES)",
            ("A", 4): "Punto de escalada / Articulación con seda (NO DATA en Kiranico JP/ES)",
            ("A", 5): "Capullo de seda menor (Disparo 100; NO DATA en Kiranico JP/ES)",
            ("A", 6): "Gran capullo de seda / Núcleo (Disparo 150; NO DATA en Kiranico JP/ES)",
            ("A", 7): "Ahtal-Ka en cabina de mando (NO DATA en Kiranico JP/ES)",
            ("B", 0): "Capullo debilitado / Seda expuesta (NO DATA en Kiranico JP/ES)",
            ("B", 1): "Núcleo dorado derribado (Corte/Impacto 250, Disparo 200; NO DATA en Kiranico JP/ES)",
        }
        return (
            f"(Sin datos — Ranura {state_code}{row_idx})",
            f"Unlabeled Mech Slot {state_code}{row_idx}",
            0,
            0,
            neset_notes.get((state_code, row_idx), "NO DATA en Kiranico JP/ES"),
        )

    en_clean = db_part_en or ""
    return raw_part_es, en_clean, 1, 0, ""


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") if row.get(k) is not None else "" for k in fieldnames})


def main() -> None:
    mhgu_sub = json.loads(RAW_MHGU_SUBSET.read_text(encoding="utf-8"))
    audit_rows: list[dict[str, Any]] = []

    # =========================================================================
    # 1. ARCOS (107 ramas, 735 niveles, 0 materiales de forja)
    # =========================================================================
    kir_fams = parse_kiranico_bows()
    assert len(kir_fams) == 107, f"Esperadas 107 ramas en Kiranico ES, obtenidas {len(kir_fams)}"

    db_fams: dict[int, list[dict[str, Any]]] = {}
    for b in mhgu_sub["bows"]:
        fid = int(b["family"]) - 2816
        db_fams.setdefault(fid, []).append(b)
    assert len(db_fams) == 107

    # Emparejar cada rama de Kiranico ES con id_arma (1..107) mediante firma exacta por nivel
    slug_to_id_arma: dict[str, int] = {}
    kir_by_id_arma: dict[int, dict[str, Any]] = {}
    for kf in kir_fams:
        sig = [
            (lv["raw"], lv["el_en"], lv["el_val"], lv["slots"], lv["rareza"])
            for lv in kf["levels"]
        ]
        matches = [
            fid
            for fid, drows in db_fams.items()
            if [
                (
                    int(r["attack"]),
                    r["element"] or "",
                    int(r["element_attack"]),
                    int(r["num_slots"]),
                    int(r["rarity"]),
                )
                for r in drows
            ]
            == sig
        ]
        assert len(matches) == 1, f"Rama sin emparejamiento único: {kf['slug']} -> {matches}"
        aid = matches[0]
        slug_to_id_arma[kf["slug"]] = aid
        kir_by_id_arma[aid] = kf

    # Reconstruir árbol padre -> hijo desde los enlaces de ramificación de Kiranico ES
    parent_info: dict[int, tuple[int, int]] = {}
    for parent_aid, kf in kir_by_id_arma.items():
        for br in kf["branches"]:
            child_aid = slug_to_id_arma[br["child_slug"]]
            parent_info[child_aid] = (parent_aid, int(br["from_lv"]))

    # Cargar CSV histórico de referencia para registrar discrepancias exactas
    ref_by_id: dict[int, dict[str, str]] = {}
    if REF_FINAL_CSV.exists():
        with REF_FINAL_CSV.open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                ref_by_id[int(r["id_arma"])] = r

    arcos_ramas_rows: list[dict[str, Any]] = []
    arcos_niveles_rows: list[dict[str, Any]] = []
    arcos_final_corr_rows: list[dict[str, Any]] = []
    arcos_json_branches: list[dict[str, Any]] = []

    level_pk = 0
    for aid in sorted(db_fams.keys()):
        drows = db_fams[aid]
        kf = kir_by_id_arma[aid]
        klevels = kf["levels"]
        assert len(drows) == len(klevels)

        first_d = drows[0]
        last_d = drows[-1]
        last_k = klevels[-1]

        final_elem_es = ELEM_EN_TO_ES[last_d["element"] or ""]
        if final_elem_es == "Ninguno":
            categoria = "Sin elemento"
        elif final_elem_es == "Explosion":
            categoria = "Explosion"
        else:
            categoria = "Elemental"

        p_aid, p_lv = parent_info.get(aid, (None, None))  # type: ignore[assignment]

        rama_record = {
            "id_arma": aid,
            "kiranico_slug": kf["slug"],
            "mhgu_db_family": int(first_d["family"]),
            "nombre_base_es": strip_level_suffix(first_d["name_es"]),
            "nombre_base_kiranico_es": kf["name_es_kiranico_base"],
            "nombre_base_en": strip_level_suffix(first_d["name_en"]),
            "nombre_base_ja": kf["name_ja"],
            "id_arma_padre": p_aid,
            "nivel_ramificacion_padre": p_lv,
            "niveles_totales": len(drows),
            "nombre_final_es": strip_level_suffix(last_d["name_es"]),
            "nombre_final_kiranico_es": last_k["nombre_kiranico_es"],
            "nombre_final_en": strip_level_suffix(last_d["name_en"]),
            "rareza_final": int(last_d["rarity"]),
            "categoria_arma": categoria,
            "elemento_final": final_elem_es,
            "raw_final": int(last_d["attack"]),
            "elemento_valor_final": int(last_d["element_attack"]),
            "slots_final": int(last_d["num_slots"]),
        }
        arcos_ramas_rows.append(rama_record)

        # Auditoría contra reference/arcos_ultima_mejora.csv
        if aid in ref_by_id:
            ref_r = ref_by_id[aid]
            if ref_r["elemento"] != final_elem_es:
                audit_rows.append(
                    {
                        "id_auditoria": len(audit_rows) + 1,
                        "dominio": "arcos",
                        "entidad_id": f"id_arma={aid}",
                        "nombre_entidad": rama_record["nombre_final_en"],
                        "fuente_afectada": "reference/arcos_ultima_mejora.csv",
                        "campo": "elemento",
                        "valor_erroneo": ref_r["elemento"],
                        "valor_verificado": final_elem_es,
                        "resolucion": "Inversión de códigos enum Hielo/Dragón corregida mediante Kiranico ES + mhgu.db",
                    }
                )
            if int(ref_r["slots"]) != int(last_d["num_slots"]):
                audit_rows.append(
                    {
                        "id_auditoria": len(audit_rows) + 1,
                        "dominio": "arcos",
                        "entidad_id": f"id_arma={aid}",
                        "nombre_entidad": rama_record["nombre_final_en"],
                        "fuente_afectada": "reference/arcos_ultima_mejora.csv",
                        "campo": "slots",
                        "valor_erroneo": ref_r["slots"],
                        "valor_verificado": str(last_d["num_slots"]),
                        "resolucion": "Ranuras del nivel final G-Rank verificadas en Kiranico ES (◯) y mhgu.db",
                    }
                )

        branch_levels_json: list[dict[str, Any]] = []
        for dr, kl in zip(drows, klevels):
            level_pk += 1
            lv_num = kl["nivel"]
            is_final = 1 if int(dr["final"]) == 1 else 0
            elem_es = ELEM_EN_TO_ES[dr["element"] or ""]
            elem_val = int(dr["element_attack"])

            # Cargas y requisito de Load Up
            db_ch_parts = dr["charges"].split("|")
            while len(db_ch_parts) < 4:
                db_ch_parts.append("")
            req_load_up = any("*" in c for c in db_ch_parts)
            natural_charges = sum(1 for c in db_ch_parts if c and "*" not in c)

            parsed_ch: list[tuple[str, str, int | None]] = []
            for idx_c, raw_c in enumerate(db_ch_parts):
                cleaned = raw_c.replace("*", "").replace(".", "").strip()
                if not cleaned:
                    parsed_ch.append(("", "", None))
                else:
                    c_type, c_lv_str = cleaned.split()
                    c_lv = int(c_lv_str)
                    # Verificar coincidencia 100 % con Kiranico ES
                    assert kl["charges"][idx_c] == (c_type, c_lv), (
                        f"Discrepancia de carga en id_arma={aid} LV{lv_num}: "
                        f"db={cleaned} vs kiranico={kl['charges'][idx_c]}"
                    )
                    parsed_ch.append((f"{c_type}{c_lv}", c_type, c_lv))

            # Afinidad: registrar discrepancia de mhgu.db en Gore Caótico (id_arma=94)
            if kl["afinidad_frenesi"] is not None:
                aff_base = kl["afinidad"]
                aff_frenzy = kl["afinidad_frenesi"]
                aff_texto = f"{aff_base}%/{aff_frenzy:+d}%"
                if str(dr["affinity"]) != aff_texto:
                    audit_rows.append(
                        {
                            "id_auditoria": len(audit_rows) + 1,
                            "dominio": "arcos",
                            "entidad_id": f"id_arma={aid}:LV{lv_num}",
                            "nombre_entidad": strip_level_suffix(dr["name_en"]),
                            "fuente_afectada": "mhgu.db (weapons.affinity)",
                            "campo": "afinidad_frenesi",
                            "valor_erroneo": str(dr["affinity"]),
                            "valor_verificado": aff_texto,
                            "resolucion": "Afinidad dual de Frenesí (-25%/+15%) preservada desde Kiranico ES",
                        }
                    )
            else:
                aff_base = int(dr["affinity"]) if dr["affinity"] != "" else 0
                aff_frenzy = None
                aff_texto = f"{aff_base}%"

            mask = int(dr["coatings"])
            coat_bools = {col_name: (1 if (mask & bit) else 0) for bit, col_name, _ in COATING_BITS}

            lv_row = {
                "id_nivel": level_pk,
                "id_arma": aid,
                "nivel": lv_num,
                "es_mejora_final": is_final,
                "mhgu_db_id": int(dr["_id"]),
                "nombre_es": strip_level_suffix(dr["name_es"]),
                "nombre_kiranico_es": kl["nombre_kiranico_es"],
                "nombre_en": strip_level_suffix(dr["name_en"]),
                "rareza": int(dr["rarity"]),
                "raw": int(dr["attack"]),
                "elemento": elem_es,
                "elemento_valor": elem_val,
                "afinidad": aff_base,
                "afinidad_frenesi": aff_frenzy,
                "afinidad_texto": aff_texto,
                "defensa": int(dr["defense"]),
                "tiro_arco_es": kl["tiro_arco_es"],
                "tiro_arco_en": kl["tiro_arco_en"],
                "carga1": parsed_ch[0][0],
                "carga2": parsed_ch[1][0],
                "carga3": parsed_ch[2][0],
                "carga4": parsed_ch[3][0],
                "carga1_tipo": parsed_ch[0][1],
                "carga1_nivel": parsed_ch[0][2],
                "carga2_tipo": parsed_ch[1][1],
                "carga2_nivel": parsed_ch[1][2],
                "carga3_tipo": parsed_ch[2][1],
                "carga3_nivel": parsed_ch[2][2],
                "carga4_tipo": parsed_ch[3][1],
                "carga4_nivel": parsed_ch[3][2],
                "num_cargas_naturales": natural_charges,
                "requiere_load_up": 1 if req_load_up else 0,
                "slots": int(dr["num_slots"]),
                "mascara_recubrimientos": mask,
                **coat_bools,
            }
            arcos_niveles_rows.append(lv_row)
            branch_levels_json.append(lv_row)

            if is_final:
                arcos_final_corr_rows.append(
                    {
                        "id_arma": aid,
                        "nombre_ultimo_nivel": strip_level_suffix(dr["name_en"]),
                        "nombre_ultimo_nivel_es": strip_level_suffix(dr["name_es"]),
                        "nivel_final": lv_num,
                        "rareza": int(dr["rarity"]),
                        "elemento": elem_es,
                        "raw": int(dr["attack"]),
                        "afinidad": aff_base if aff_frenzy is None else f"{aff_base}/{aff_frenzy}",
                        "defensa": int(dr["defense"]),
                        "elemento_valor": elem_val,
                        "tiro_arco": kl["tiro_arco_es"],
                        "carga1": parsed_ch[0][0],
                        "carga2": parsed_ch[1][0],
                        "carga3": parsed_ch[2][0],
                        "carga4": parsed_ch[3][0],
                        "requiere_load_up": "true" if req_load_up else "false",
                        "slots": int(dr["num_slots"]),
                        "power_1": "disponible" if coat_bools["power_1"] else "bloqueado",
                        "power_2": "disponible" if coat_bools["power_2"] else "bloqueado",
                        "elemento_1": "disponible" if coat_bools["elemento_1"] else "bloqueado",
                        "elemento_2": "disponible" if coat_bools["elemento_2"] else "bloqueado",
                        "corto_alcance": "disponible" if coat_bools["corto_alcance"] else "bloqueado",
                        "veneno": "disponible" if coat_bools["veneno"] else "bloqueado",
                        "paralisis": "disponible" if coat_bools["paralisis"] else "bloqueado",
                        "sueno": "disponible" if coat_bools["sueno"] else "bloqueado",
                        "fatiga": "disponible" if coat_bools["fatiga"] else "bloqueado",
                        "explosivo": "disponible" if coat_bools["explosivo"] else "bloqueado",
                    }
                )

        arcos_json_branches.append({**rama_record, "niveles": branch_levels_json})

    # =========================================================================
    # 2. MONSTRUOS (130 entradas: 94 grandes + 36 pequeños)
    # =========================================================================
    idx_text = (RAW_KIRANICO / "mon_index.md").read_text(encoding="utf-8")
    idx_entries = re.findall(
        r"\[([^\]]+)\]\(https://mhxx\.kiranico\.com/es/mon/([0-9a-f]+)\)", idx_text
    )
    assert len(idx_entries) == 130, f"Esperados 130 monstruos en índice, obtenidos {len(idx_entries)}"

    raw_mon_blocks: dict[str, str] = {}
    for mf in sorted(RAW_KIRANICO.glob("monsters_*.md")):
        txt = mf.read_text(encoding="utf-8")
        parts = re.split(r"(?m)^===\s*(?:SLUG:|MONSTER)\s*([0-9a-f]+)[^\n]*===\s*$", txt)
        for i in range(1, len(parts), 2):
            raw_mon_blocks[parts[i]] = parts[i + 1]
    assert len(raw_mon_blocks) == 94

    db_mon_by_ja = {m["name_ja"]: m for m in mhgu_sub["monsters"]}
    db_hz_by_mid: dict[int, list[dict[str, Any]]] = {}
    for r in mhgu_sub["monster_damage"]:
        db_hz_by_mid.setdefault(int(r["monster_id"]), []).append(r)

    db_weak_by_mid: dict[int, list[dict[str, Any]]] = {}
    for r in mhgu_sub["monster_weakness"]:
        db_weak_by_mid.setdefault(int(r["monster_id"]), []).append(r)

    db_ail_by_mid: dict[int, list[str]] = {}
    for r in mhgu_sub["monster_ailment"]:
        db_ail_by_mid.setdefault(int(r["monster_id"]), []).append(r["ailment"])

    monstruos_rows: list[dict[str, Any]] = []
    hitzonas_rows: list[dict[str, Any]] = []
    partes_rows: list[dict[str, Any]] = []
    estados_rows: list[dict[str, Any]] = []
    debilidades_rows: list[dict[str, Any]] = []
    aflicciones_rows: list[dict[str, Any]] = []
    hitzonas_json_monsters: list[dict[str, Any]] = []

    hz_pk = 0
    pt_pk = 0
    st_pk = 0
    wk_pk = 0
    al_pk = 0

    for idx_pos, (label, slug) in enumerate(idx_entries, start=1):
        is_large = 1 if idx_pos > 36 else 0

        if slug == "64dd4":
            ja_name = "アトラル・ネセト"
            kir_es_name = "Ahtal-Neset"
            db_m = None
            audit_rows.append(
                {
                    "id_auditoria": len(audit_rows) + 1,
                    "dominio": "monstruos",
                    "entidad_id": f"slug={slug}",
                    "nombre_entidad": "Ahtal-Neset",
                    "fuente_afectada": "mhgu.db (monsters)",
                    "campo": "registro_monstruo",
                    "valor_erroneo": "Ausente (solo incluye Ahtal-Ka _id=88)",
                    "valor_verificado": "Incluido como monstruo grande #94 (2 tablas de hitzone: 8 + 2 filas)",
                    "resolucion": "Incorporado desde Kiranico ES/JP para completar los 94 monstruos grandes",
                }
            )
        else:
            found_m = None
            for ja, cand_m in db_mon_by_ja.items():
                if ja and label.startswith(ja):
                    if found_m is None or len(ja) > len(found_m[0]):
                        found_m = (ja, cand_m)
            assert found_m is not None, f"Sin correspondencia en mhgu.db para {label}"
            ja_name, db_m = found_m
            kir_es_name = label[len(ja_name) :].strip()

        if db_m is not None:
            db_mid = int(db_m["_id"])
            db_cls = str(db_m["class"])
            if db_cls == "2":
                clase = "Desviante"
            elif db_cls == "0":
                clase = "Grande"
            else:
                clase = "Pequeno"
            nombre_es = db_m["name_es"]
            # Corrección de errata en mhgu.db: Furious Rajang tenía 'Rajang' en vez de 'Rajang Furioso'
            if db_mid == 1303 and nombre_es == "Rajang":
                nombre_es = "Rajang Furioso"
                audit_rows.append(
                    {
                        "id_auditoria": len(audit_rows) + 1,
                        "dominio": "monstruos",
                        "entidad_id": "mhgu_db_id=1303",
                        "nombre_entidad": "Furious Rajang",
                        "fuente_afectada": "mhgu.db (monsters.name_es)",
                        "campo": "nombre_es",
                        "valor_erroneo": "Rajang",
                        "valor_verificado": "Rajang Furioso",
                        "resolucion": "Corregido con nombre español verificado en Kiranico ES",
                    }
                )
            nombre_en = db_m["name_en"]
            hp_base = int(db_m["base_hp"])
        else:
            db_mid = None  # type: ignore[assignment]
            clase = "Grande"
            nombre_es = "Ahtal-Neset"
            nombre_en = "Ahtal-Neset"
            hp_base = 23000

        mon_hz_list: list[dict[str, Any]] = []
        mon_pt_list: list[dict[str, Any]] = []
        mon_st_list: list[dict[str, Any]] = []
        mon_wk_list: list[dict[str, Any]] = []
        mon_al_list: list[str] = []
        num_hz_states = 0

        if is_large:
            body = raw_mon_blocks[slug]
            secs = re.split(
                r"(?m)^#{2,5}\s+(Datos de daño|Partes del cuerpo|Estado anormal)\s*$", body
            )
            sec_map = {secs[i]: secs[i + 1] for i in range(1, len(secs), 2)}

            # 2A. Datos de daño (Hitzones por estado A, B, C)
            hz_tables = parse_tables_strict(sec_map["Datos de daño"])
            num_hz_states = len(hz_tables)
            db_hz_candidates = db_hz_by_mid.get(db_mid, []) if db_mid is not None else []

            for t_idx, (_, rows) in enumerate(hz_tables):
                st_code = chr(ord("A") + t_idx)
                if num_hz_states == 1:
                    cond_es, cond_en = ("Normal", "Normal")
                else:
                    cond_es, cond_en = STATE_CONDITIONS.get(slug, {}).get(
                        st_code, (f"Estado {st_code}", f"State {st_code}")
                    )

                for r_idx, r in enumerate(rows):
                    hz_pk += 1
                    raw_part = r[0]
                    cut, imp, shot = int(r[1]), int(r[2]), int(r[3])
                    # Atención al orden en Kiranico ES: Lla(4), Agu(5), Ray=Trueno(6), Con=Hielo(7), Dra(8), Aturd(9), Fat(10)
                    fire, water, thunder, ice, dragon = (
                        int(r[4]),
                        int(r[5]),
                        int(r[6]),
                        int(r[7]),
                        int(r[8]),
                    )
                    ko_val, exh_val = int(r[9]), int(r[10])

                    # Buscar correspondencia exacta de valores en mhgu.db para nombre en inglés
                    matched_en: str | None = None
                    k_vec = (cut, imp, shot, fire, water, ice, thunder, dragon, ko_val)
                    for dr in db_hz_candidates:
                        d_vec = (
                            int(dr["cut"]),
                            int(dr["impact"]),
                            int(dr["shot"]),
                            int(dr["fire"]),
                            int(dr["water"]),
                            int(dr["ice"]),
                            int(dr["thunder"]),
                            int(dr["dragon"]),
                            int(dr["ko"]),
                        )
                        if k_vec == d_vec:
                            matched_en = dr["body_part"]
                            break

                    part_es, part_en, resolved_flag, internal_flag, note = resolve_part_name(
                        slug, st_code, r_idx, raw_part, matched_en
                    )

                    if note and ("Corregido" in note or "Resuelto" in note or "tradujo" in note):
                        audit_rows.append(
                            {
                                "id_auditoria": len(audit_rows) + 1,
                                "dominio": "hitzonas",
                                "entidad_id": f"{slug}:{st_code}[{r_idx}]",
                                "nombre_entidad": nombre_es,
                                "fuente_afectada": "Kiranico ES (Datos de daño)",
                                "campo": "nombre_parte_es",
                                "valor_erroneo": raw_part,
                                "valor_verificado": part_es,
                                "resolucion": note,
                            }
                        )

                    elem_pairs = [
                        ("Fuego", fire),
                        ("Agua", water),
                        ("Hielo", ice),
                        ("Trueno", thunder),
                        ("Dragon", dragon),
                    ]
                    best_el_name, best_el_val = max(elem_pairs, key=lambda x: x[1])
                    if best_el_val == 0:
                        best_el_name = "Ninguno"

                    hz_rec = {
                        "id_hitzona": hz_pk,
                        "id_monstruo": idx_pos,
                        "estado_tabla": st_code,
                        "condicion_estado_es": cond_es,
                        "condicion_estado_en": cond_en,
                        "indice_parte": r_idx,
                        "nombre_parte_es": part_es,
                        "nombre_parte_en": part_en,
                        "nombre_parte_kiranico_es": raw_part,
                        "nombre_resuelto": resolved_flag,
                        "es_slot_interno": internal_flag,
                        "corte": cut,
                        "impacto": imp,
                        "disparo": shot,
                        "fuego": fire,
                        "agua": water,
                        "hielo": ice,
                        "trueno": thunder,
                        "dragon": dragon,
                        "aturdimiento": ko_val,
                        "fatiga": exh_val,
                        "wex_corte": 1 if (cut >= 45 and not internal_flag) else 0,
                        "wex_impacto": 1 if (imp >= 45 and not internal_flag) else 0,
                        "wex_disparo": 1 if (shot >= 45 and not internal_flag) else 0,
                        "mejor_elemento": best_el_name,
                        "mejor_elemento_valor": best_el_val,
                        "notas": note,
                    }
                    hitzonas_rows.append(hz_rec)
                    mon_hz_list.append(hz_rec)

            # 2B. Partes del cuerpo (Tambaleo, Rotura/Corte, Extracto de kinsecto)
            if "Partes del cuerpo" in sec_map:
                pt_tables = parse_tables_strict(sec_map["Partes del cuerpo"])
                seen_left_wingblade = False
                for _, rows in pt_tables:
                    for p_idx, r in enumerate(rows):
                        pt_pk += 1
                        p_name = r[0]
                        # Corrección de errata en Nargacuga / Nargacuga Argénteo: segunda 'Hoja de ala (Izquierda)' -> Derecha
                        if slug in ("6a856", "63506") and p_name == "Hoja de ala (Izquierda)":
                            if seen_left_wingblade:
                                p_name = "Hoja de ala (Derecha)"
                                audit_rows.append(
                                    {
                                        "id_auditoria": len(audit_rows) + 1,
                                        "dominio": "partes_cuerpo",
                                        "entidad_id": f"{slug}:parte[{p_idx}]",
                                        "nombre_entidad": nombre_es,
                                        "fuente_afectada": "Kiranico ES (Partes del cuerpo)",
                                        "campo": "nombre_parte_es",
                                        "valor_erroneo": "Hoja de ala (Izquierda)",
                                        "valor_verificado": "Hoja de ala (Derecha)",
                                        "resolucion": "Segunda hoja alar simétrica corregida a Derecha",
                                    }
                                )
                            seen_left_wingblade = True

                        stag_raw = r[1].replace("\\[", "[").replace("\\]", "]")
                        m_stag = re.match(r"^(\d+)(?:\s*\[(\d+)\])?", stag_raw)
                        tambaleo = int(m_stag.group(1)) if m_stag else 0
                        rotura = int(m_stag.group(2)) if (m_stag and m_stag.group(2)) else None

                        ext_raw = r[2].replace("\\[", "[").replace("\\]", "]")
                        m_ext = re.search(r"\[([RNBV])\]", ext_raw)
                        ext_map = {"R": "Rojo", "N": "Naranja", "B": "Blanco", "V": "Verde"}
                        extracto = ext_map[m_ext.group(1)] if m_ext else ""

                        pt_rec = {
                            "id_parte_cuerpo": pt_pk,
                            "id_monstruo": idx_pos,
                            "indice_parte": p_idx,
                            "nombre_parte_es": p_name,
                            "tambaleo": tambaleo,
                            "umbral_rotura_corte": rotura,
                            "extracto_kinsecto": extracto,
                        }
                        partes_rows.append(pt_rec)
                        mon_pt_list.append(pt_rec)

            # 2C. Estado anormal (8 estados por monstruo grande)
            if "Estado anormal" in sec_map:
                st_tables = parse_tables_strict(sec_map["Estado anormal"])
                for _, rows in st_tables:
                    for r in rows:
                        st_pk += 1
                        code = r[0]
                        st_es, st_en = STATUS_META[code]
                        ini = int(r[1]) if r[1] else 0
                        inc = int(r[2].replace("+", "")) if r[2] else 0
                        mx = int(r[3]) if r[3] else 0
                        dmg = int(r[4]) if r[4] else 0
                        dur = int(r[5].replace("Seg", "").strip()) if r[5] else 0
                        m_red = re.match(r"^-?(\d+)/(\d+)Seg$", r[6].strip())
                        red_val = int(m_red.group(1)) if m_red else 0
                        red_sec = int(m_red.group(2)) if m_red else 0
                        inmune = 1 if (ini == 0 and mx == 0) else 0

                        st_rec = {
                            "id_estado": st_pk,
                            "id_monstruo": idx_pos,
                            "estado_codigo": code,
                            "estado_es": st_es,
                            "estado_en": st_en,
                            "inicial": ini,
                            "aumento": inc,
                            "maximo": mx,
                            "dano": dmg,
                            "duracion_seg": dur,
                            "reduccion_valor": red_val,
                            "reduccion_intervalo_seg": red_sec,
                            "inmune": inmune,
                        }
                        estados_rows.append(st_rec)
                        mon_st_list.append(st_rec)

            # 2D. Trampas, bombas y aflicciones desde mhgu.db
            if db_mid is not None:
                for wr in db_weak_by_mid.get(db_mid, []):
                    wk_pk += 1
                    wk_rec = {
                        "id_debilidad": wk_pk,
                        "id_monstruo": idx_pos,
                        "estado_en": wr["state"],
                        "fuego": int(wr["fire"]),
                        "agua": int(wr["water"]),
                        "hielo": int(wr["ice"]),
                        "trueno": int(wr["thunder"]),
                        "dragon": int(wr["dragon"]),
                        "veneno": int(wr["poison"]),
                        "paralisis": int(wr["paralysis"]),
                        "sueno": int(wr["sleep"]),
                        "trampa_escollo": int(wr["pitfall_trap"]),
                        "trampa_choque": int(wr["shock_trap"]),
                        "bomba_luz": int(wr["flash_bomb"]),
                        "bomba_sonica": int(wr["sonic_bomb"]),
                        "bomba_boñiga": int(wr["dung_bomb"]),
                        "carne": int(wr["meat"]),
                    }
                    debilidades_rows.append(wk_rec)
                    mon_wk_list.append(wk_rec)

                for ail in db_ail_by_mid.get(db_mid, []):
                    al_pk += 1
                    aflicciones_rows.append(
                        {"id_afliccion": al_pk, "id_monstruo": idx_pos, "afliccion_en": ail}
                    )
                    mon_al_list.append(ail)

        mon_rec = {
            "id_monstruo": idx_pos,
            "kiranico_slug": slug,
            "mhgu_db_id": db_mid,
            "clase": clase,
            "es_monstruo_grande": is_large,
            "nombre_es": nombre_es,
            "nombre_kiranico_es": kir_es_name,
            "nombre_en": nombre_en,
            "nombre_ja": ja_name,
            "hp_base": hp_base,
            "estados_hitzone": num_hz_states,
            "tiene_datos_combate": is_large,
        }
        monstruos_rows.append(mon_rec)
        hitzonas_json_monsters.append(
            {
                **mon_rec,
                "hitzonas": mon_hz_list,
                "partes_cuerpo": mon_pt_list,
                "estados_anormales": mon_st_list,
                "efectividad_trampas_objetos": mon_wk_list,
                "aflicciones": mon_al_list,
            }
        )

    # =========================================================================
    # 3. ESCRIBIR BASE DE DATOS SQLITE (data/mhgu_elemental_bow.sqlite)
    # =========================================================================
    OUT_SQLITE.parent.mkdir(parents=True, exist_ok=True)
    if OUT_SQLITE.exists():
        OUT_SQLITE.unlink()

    conn = sqlite3.connect(OUT_SQLITE)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.executescript(
        """
        CREATE TABLE arcos_ramas (
            id_arma INTEGER PRIMARY KEY,
            kiranico_slug TEXT NOT NULL UNIQUE,
            mhgu_db_family INTEGER NOT NULL UNIQUE,
            nombre_base_es TEXT NOT NULL,
            nombre_base_kiranico_es TEXT NOT NULL,
            nombre_base_en TEXT NOT NULL,
            nombre_base_ja TEXT NOT NULL,
            id_arma_padre INTEGER REFERENCES arcos_ramas(id_arma),
            nivel_ramificacion_padre INTEGER,
            niveles_totales INTEGER NOT NULL,
            nombre_final_es TEXT NOT NULL,
            nombre_final_kiranico_es TEXT NOT NULL,
            nombre_final_en TEXT NOT NULL,
            rareza_final INTEGER NOT NULL,
            categoria_arma TEXT NOT NULL,
            elemento_final TEXT NOT NULL,
            raw_final INTEGER NOT NULL,
            elemento_valor_final INTEGER NOT NULL,
            slots_final INTEGER NOT NULL
        );

        CREATE TABLE arcos_niveles (
            id_nivel INTEGER PRIMARY KEY,
            id_arma INTEGER NOT NULL REFERENCES arcos_ramas(id_arma),
            nivel INTEGER NOT NULL,
            es_mejora_final INTEGER NOT NULL CHECK (es_mejora_final IN (0, 1)),
            mhgu_db_id INTEGER NOT NULL UNIQUE,
            nombre_es TEXT NOT NULL,
            nombre_kiranico_es TEXT NOT NULL,
            nombre_en TEXT NOT NULL,
            rareza INTEGER NOT NULL,
            raw INTEGER NOT NULL,
            elemento TEXT NOT NULL,
            elemento_valor INTEGER NOT NULL,
            afinidad INTEGER NOT NULL,
            afinidad_frenesi INTEGER,
            afinidad_texto TEXT NOT NULL,
            defensa INTEGER NOT NULL,
            tiro_arco_es TEXT NOT NULL,
            tiro_arco_en TEXT NOT NULL,
            carga1 TEXT NOT NULL,
            carga2 TEXT NOT NULL,
            carga3 TEXT NOT NULL,
            carga4 TEXT NOT NULL,
            carga1_tipo TEXT NOT NULL,
            carga1_nivel INTEGER,
            carga2_tipo TEXT NOT NULL,
            carga2_nivel INTEGER,
            carga3_tipo TEXT NOT NULL,
            carga3_nivel INTEGER,
            carga4_tipo TEXT NOT NULL,
            carga4_nivel INTEGER,
            num_cargas_naturales INTEGER NOT NULL,
            requiere_load_up INTEGER NOT NULL CHECK (requiere_load_up IN (0, 1)),
            slots INTEGER NOT NULL CHECK (slots BETWEEN 0 AND 3),
            mascara_recubrimientos INTEGER NOT NULL,
            power_1 INTEGER NOT NULL CHECK (power_1 IN (0, 1)),
            power_2 INTEGER NOT NULL CHECK (power_2 IN (0, 1)),
            elemento_1 INTEGER NOT NULL CHECK (elemento_1 IN (0, 1)),
            elemento_2 INTEGER NOT NULL CHECK (elemento_2 IN (0, 1)),
            corto_alcance INTEGER NOT NULL CHECK (corto_alcance IN (0, 1)),
            veneno INTEGER NOT NULL CHECK (veneno IN (0, 1)),
            paralisis INTEGER NOT NULL CHECK (paralisis IN (0, 1)),
            sueno INTEGER NOT NULL CHECK (sueno IN (0, 1)),
            fatiga INTEGER NOT NULL CHECK (fatiga IN (0, 1)),
            explosivo INTEGER NOT NULL CHECK (explosivo IN (0, 1)),
            pintura INTEGER NOT NULL CHECK (pintura IN (0, 1)),
            UNIQUE (id_arma, nivel)
        );

        CREATE TABLE monstruos (
            id_monstruo INTEGER PRIMARY KEY,
            kiranico_slug TEXT NOT NULL UNIQUE,
            mhgu_db_id INTEGER UNIQUE,
            clase TEXT NOT NULL CHECK (clase IN ('Grande', 'Desviante', 'Pequeno')),
            es_monstruo_grande INTEGER NOT NULL CHECK (es_monstruo_grande IN (0, 1)),
            nombre_es TEXT NOT NULL,
            nombre_kiranico_es TEXT NOT NULL,
            nombre_en TEXT NOT NULL,
            nombre_ja TEXT NOT NULL,
            hp_base INTEGER NOT NULL,
            estados_hitzone INTEGER NOT NULL,
            tiene_datos_combate INTEGER NOT NULL CHECK (tiene_datos_combate IN (0, 1))
        );

        CREATE TABLE monstruo_hitzonas (
            id_hitzona INTEGER PRIMARY KEY,
            id_monstruo INTEGER NOT NULL REFERENCES monstruos(id_monstruo),
            estado_tabla TEXT NOT NULL CHECK (estado_tabla IN ('A', 'B', 'C')),
            condicion_estado_es TEXT NOT NULL,
            condicion_estado_en TEXT NOT NULL,
            indice_parte INTEGER NOT NULL,
            nombre_parte_es TEXT NOT NULL,
            nombre_parte_en TEXT NOT NULL,
            nombre_parte_kiranico_es TEXT NOT NULL,
            nombre_resuelto INTEGER NOT NULL CHECK (nombre_resuelto IN (0, 1)),
            es_slot_interno INTEGER NOT NULL CHECK (es_slot_interno IN (0, 1)),
            corte INTEGER NOT NULL,
            impacto INTEGER NOT NULL,
            disparo INTEGER NOT NULL,
            fuego INTEGER NOT NULL,
            agua INTEGER NOT NULL,
            hielo INTEGER NOT NULL,
            trueno INTEGER NOT NULL,
            dragon INTEGER NOT NULL,
            aturdimiento INTEGER NOT NULL,
            fatiga INTEGER NOT NULL,
            wex_corte INTEGER NOT NULL CHECK (wex_corte IN (0, 1)),
            wex_impacto INTEGER NOT NULL CHECK (wex_impacto IN (0, 1)),
            wex_disparo INTEGER NOT NULL CHECK (wex_disparo IN (0, 1)),
            mejor_elemento TEXT NOT NULL,
            mejor_elemento_valor INTEGER NOT NULL,
            notas TEXT NOT NULL,
            UNIQUE (id_monstruo, estado_tabla, indice_parte)
        );

        CREATE TABLE monstruo_partes (
            id_parte_cuerpo INTEGER PRIMARY KEY,
            id_monstruo INTEGER NOT NULL REFERENCES monstruos(id_monstruo),
            indice_parte INTEGER NOT NULL,
            nombre_parte_es TEXT NOT NULL,
            tambaleo INTEGER NOT NULL,
            umbral_rotura_corte INTEGER,
            extracto_kinsecto TEXT NOT NULL,
            UNIQUE (id_monstruo, indice_parte)
        );

        CREATE TABLE monstruo_estados (
            id_estado INTEGER PRIMARY KEY,
            id_monstruo INTEGER NOT NULL REFERENCES monstruos(id_monstruo),
            estado_codigo TEXT NOT NULL,
            estado_es TEXT NOT NULL,
            estado_en TEXT NOT NULL,
            inicial INTEGER NOT NULL,
            aumento INTEGER NOT NULL,
            maximo INTEGER NOT NULL,
            dano INTEGER NOT NULL,
            duracion_seg INTEGER NOT NULL,
            reduccion_valor INTEGER NOT NULL,
            reduccion_intervalo_seg INTEGER NOT NULL,
            inmune INTEGER NOT NULL CHECK (inmune IN (0, 1)),
            UNIQUE (id_monstruo, estado_codigo)
        );

        CREATE TABLE monstruo_debilidades_resumen (
            id_debilidad INTEGER PRIMARY KEY,
            id_monstruo INTEGER NOT NULL REFERENCES monstruos(id_monstruo),
            estado_en TEXT NOT NULL,
            fuego INTEGER NOT NULL,
            agua INTEGER NOT NULL,
            hielo INTEGER NOT NULL,
            trueno INTEGER NOT NULL,
            dragon INTEGER NOT NULL,
            veneno INTEGER NOT NULL,
            paralisis INTEGER NOT NULL,
            sueno INTEGER NOT NULL,
            trampa_escollo INTEGER NOT NULL,
            trampa_choque INTEGER NOT NULL,
            bomba_luz INTEGER NOT NULL,
            bomba_sonica INTEGER NOT NULL,
            bomba_boñiga INTEGER NOT NULL,
            carne INTEGER NOT NULL
        );

        CREATE TABLE monstruo_aflicciones (
            id_afliccion INTEGER PRIMARY KEY,
            id_monstruo INTEGER NOT NULL REFERENCES monstruos(id_monstruo),
            afliccion_en TEXT NOT NULL
        );

        CREATE TABLE auditoria_discrepancias (
            id_auditoria INTEGER PRIMARY KEY,
            dominio TEXT NOT NULL,
            entidad_id TEXT NOT NULL,
            nombre_entidad TEXT NOT NULL,
            fuente_afectada TEXT NOT NULL,
            campo TEXT NOT NULL,
            valor_erroneo TEXT NOT NULL,
            valor_verificado TEXT NOT NULL,
            resolucion TEXT NOT NULL
        );

        CREATE INDEX idx_arcos_niveles_arma ON arcos_niveles(id_arma);
        CREATE INDEX idx_arcos_niveles_final ON arcos_niveles(es_mejora_final, elemento);
        CREATE INDEX idx_hitzonas_monstruo ON monstruo_hitzonas(id_monstruo, estado_tabla);
        CREATE INDEX idx_hitzonas_wex_disparo ON monstruo_hitzonas(wex_disparo, disparo DESC);

        CREATE VIEW v_arcos_finales AS
        SELECT
            r.id_arma,
            r.kiranico_slug,
            r.categoria_arma,
            n.nivel AS nivel_final,
            n.nombre_es,
            n.nombre_en,
            n.rareza,
            n.raw,
            n.elemento,
            n.elemento_valor,
            n.afinidad_texto,
            n.defensa,
            n.tiro_arco_es,
            n.carga1,
            n.carga2,
            n.carga3,
            n.carga4,
            n.carga3_tipo,
            n.carga4_tipo,
            n.requiere_load_up,
            n.slots,
            n.power_1,
            n.power_2,
            n.elemento_1,
            n.elemento_2,
            n.corto_alcance,
            n.veneno,
            n.paralisis,
            n.sueno,
            n.fatiga,
            n.explosivo
        FROM arcos_ramas r
        JOIN arcos_niveles n ON r.id_arma = n.id_arma AND n.es_mejora_final = 1;

        CREATE VIEW v_cobertura_cuarto_disparo AS
        SELECT
            CASE WHEN carga4_tipo = '' THEN 'Sin 4ta carga' ELSE carga4_tipo END AS tipo_cuarto_disparo,
            SUM(CASE WHEN elemento = 'Ninguno' THEN 1 ELSE 0 END) AS raw_sin_elemento,
            SUM(CASE WHEN elemento = 'Fuego' THEN 1 ELSE 0 END) AS fuego,
            SUM(CASE WHEN elemento = 'Agua' THEN 1 ELSE 0 END) AS agua,
            SUM(CASE WHEN elemento = 'Hielo' THEN 1 ELSE 0 END) AS hielo,
            SUM(CASE WHEN elemento = 'Trueno' THEN 1 ELSE 0 END) AS trueno,
            SUM(CASE WHEN elemento = 'Dragon' THEN 1 ELSE 0 END) AS dragon,
            SUM(CASE WHEN elemento = 'Explosion' THEN 1 ELSE 0 END) AS explosion,
            COUNT(*) AS total
        FROM v_arcos_finales
        GROUP BY tipo_cuarto_disparo;

        CREATE VIEW v_hitzonas_arco_wex AS
        SELECT
            m.id_monstruo,
            m.nombre_es AS monstruo_es,
            m.nombre_en AS monstruo_en,
            m.clase,
            h.estado_tabla,
            h.condicion_estado_es,
            h.indice_parte,
            h.nombre_parte_es,
            h.disparo,
            h.wex_disparo,
            h.fuego,
            h.agua,
            h.hielo,
            h.trueno,
            h.dragon,
            h.mejor_elemento,
            h.mejor_elemento_valor
        FROM monstruo_hitzonas h
        JOIN monstruos m ON h.id_monstruo = m.id_monstruo
        WHERE h.es_slot_interno = 0;
        """
    )

    def insert_dicts(table: str, rows: list[dict[str, Any]]) -> None:
        if not rows:
            return
        cols = list(rows[0].keys())
        placeholders = ", ".join(["?"] * len(cols))
        sql = f"INSERT INTO {table} ({', '.join(cols)}) VALUES ({placeholders})"
        conn.executemany(sql, [[r[c] for c in cols] for r in rows])

    # Insertar ramas con id_arma_padre en dos pasos para respetar FK autorreferencial con cualquier orden
    ramas_no_parent = [{**r, "id_arma_padre": None} for r in arcos_ramas_rows]
    insert_dicts("arcos_ramas", ramas_no_parent)
    for r in arcos_ramas_rows:
        if r["id_arma_padre"] is not None:
            conn.execute(
                "UPDATE arcos_ramas SET id_arma_padre = ? WHERE id_arma = ?",
                (r["id_arma_padre"], r["id_arma"]),
            )

    insert_dicts("arcos_niveles", arcos_niveles_rows)
    insert_dicts("monstruos", monstruos_rows)
    insert_dicts("monstruo_hitzonas", hitzonas_rows)
    insert_dicts("monstruo_partes", partes_rows)
    insert_dicts("monstruo_estados", estados_rows)
    insert_dicts("monstruo_debilidades_resumen", debilidades_rows)
    insert_dicts("monstruo_aflicciones", aflicciones_rows)
    insert_dicts("auditoria_discrepancias", audit_rows)

    conn.commit()
    conn.close()

    # =========================================================================
    # 4. EXPORTAR CSV NORMALIZADOS (data/csv/)
    # =========================================================================
    write_csv(OUT_CSV_DIR / "arcos_ramas.csv", list(arcos_ramas_rows[0].keys()), arcos_ramas_rows)
    write_csv(OUT_CSV_DIR / "arcos_niveles.csv", list(arcos_niveles_rows[0].keys()), arcos_niveles_rows)
    write_csv(
        OUT_CSV_DIR / "arcos_ultima_mejora_corregido.csv",
        list(arcos_final_corr_rows[0].keys()),
        arcos_final_corr_rows,
    )
    write_csv(OUT_CSV_DIR / "monstruos.csv", list(monstruos_rows[0].keys()), monstruos_rows)
    write_csv(OUT_CSV_DIR / "monstruo_hitzonas.csv", list(hitzonas_rows[0].keys()), hitzonas_rows)
    write_csv(OUT_CSV_DIR / "monstruo_partes.csv", list(partes_rows[0].keys()), partes_rows)
    write_csv(OUT_CSV_DIR / "monstruo_estados.csv", list(estados_rows[0].keys()), estados_rows)
    write_csv(
        OUT_CSV_DIR / "auditoria_discrepancias.csv",
        list(audit_rows[0].keys()),
        audit_rows,
    )

    # =========================================================================
    # 5. EXPORTAR JSON ESTRUCTURADOS (data/json/arcos.json y hitzonas.json)
    # =========================================================================
    OUT_JSON_DIR.mkdir(parents=True, exist_ok=True)
    raw_hashes = {
        p.name: sha256_file(p)
        for p in sorted(RAW_KIRANICO.glob("*.md"))
    }
    raw_hashes[RAW_MHGU_SUBSET.name] = sha256_file(RAW_MHGU_SUBSET)

    arcos_json = {
        "esquema_version": "2.0.0",
        "juego": "Monster Hunter Generations Ultimate (MHGU / MHXX)",
        "Nota_alcance": "Estadísticas completas de progresión y combate para las 107 ramas de arco (735 niveles). Excluye materiales de creación/mejora por diseño.",
        "fuentes": [
            "https://mhxx.kiranico.com/es/yumi",
            "GatheringHallStudios/MHGenDatabase (MIT)",
        ],
        "hashes_entradas_sha256": raw_hashes,
        "totales": {
            "ramas_arcos": len(arcos_ramas_rows),
            "niveles_arcos": len(arcos_niveles_rows),
        },
        "ramas": arcos_json_branches,
    }
    (OUT_JSON_DIR / "arcos.json").write_text(
        json.dumps(arcos_json, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    hitzonas_json = {
        "esquema_version": "2.0.0",
        "juego": "Monster Hunter Generations Ultimate (MHGU / MHXX)",
        "fuentes": [
            "https://mhxx.kiranico.com/es",
            "GatheringHallStudios/MHGenDatabase (MIT)",
        ],
        "regla_weakness_exploit": "Punto Débil (Tenderizer) activo cuando el hitzone efectivo del tipo de daño es >= 45 (para arco: disparo >= 45).",
        "hashes_entradas_sha256": raw_hashes,
        "totales": {
            "monstruos_totales": len(monstruos_rows),
            "monstruos_grandes": sum(1 for m in monstruos_rows if m["es_monstruo_grande"] == 1),
            "monstruos_pequenos": sum(1 for m in monstruos_rows if m["es_monstruo_grande"] == 0),
            "filas_hitzonas": len(hitzonas_rows),
            "filas_partes_cuerpo": len(partes_rows),
            "filas_estados_anormales": len(estados_rows),
        },
        "monstruos": hitzonas_json_monsters,
    }
    (OUT_JSON_DIR / "hitzonas.json").write_text(
        json.dumps(hitzonas_json, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print("Construcción completada con éxito:")
    print(f"  SQLite : {OUT_SQLITE.relative_to(ROOT)}")
    print(f"  Arcos  : {len(arcos_ramas_rows)} ramas, {len(arcos_niveles_rows)} niveles")
    print(
        f"  Monstr.: {len(monstruos_rows)} totales ({sum(m['es_monstruo_grande'] for m in monstruos_rows)} grandes, "
        f"{sum(1 - m['es_monstruo_grande'] for m in monstruos_rows)} pequeños)"
    )
    print(
        f"  Tablas : {len(hitzonas_rows)} hitzonas, {len(partes_rows)} partes, "
        f"{len(estados_rows)} estados, {len(audit_rows)} auditorías"
    )


if __name__ == "__main__":
    main()
