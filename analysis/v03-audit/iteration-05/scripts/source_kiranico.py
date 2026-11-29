from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sqlite3
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = Path("C:/Users/Mariana/Documents/SIMULADORELEMENTAL/DB/mhgu_elemental_bow.sqlite")
SOURCE_NAME = "Kiranico MHGU"
VERSION_STATUS = "MHGU domain label; Hyper/MHXX references require region/version confirmation"
ELEMENT_CODES = {
    "Fir": "Fuego", "Wat": "Agua", "Ice": "Hielo", "Thn": "Trueno",
    "Drn": "Dragon", "Dra": "Dragon", "Non": "Ninguno", "None": "Ninguno",
}
COATING_CODES = {
    "Pow1": "power_1", "Pow2": "power_2", "Ele1": "elemento_1",
    "Ele2": "elemento_2", "CRan": "corto_alcance", "Psn": "veneno",
    "Par": "paralisis", "Sle": "sueno", "Exh": "explosivo", "Bla": "pintura",
}
ROMAN_RARITIES = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5,
                  "VI": 6, "VII": 7, "VIII": 8, "IX": 9, "X": 10, "XI": 11}


@dataclass
class Cell:
    tag: str
    events: list[tuple[str, str]] = field(default_factory=list)
    anchor_open: bool = False

    @property
    def text(self) -> str:
        parts = [value for kind, value in self.events if kind == "data"]
        return " ".join("".join(parts).split())


@dataclass
class Row:
    attrs: dict[str, str]
    cells: list[Cell]


class TableParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.rows: list[Row] = []
        self.title_parts: list[str] = []
        self.in_title = False
        self.row: Row | None = None
        self.cell: Cell | None = None
        self.tr_depth = 0
        self.primary_depth = 0
        self.primary_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = {key: value or "" for key, value in attrs}
        if tag == "title":
            self.in_title = True
        if tag == "tr":
            self.tr_depth += 1
            if self.tr_depth == 1:
                self.row = Row(attributes, [])
        elif tag in {"td", "th"} and self.row is not None and self.tr_depth == 1:
            self.cell = Cell(tag)
            self.row.cells.append(self.cell)
        if self.cell is not None:
            if tag == "a" and attributes.get("href", "").startswith(("/item/", "/category/")):
                self.cell.events.append(("anchor_start", attributes["href"]))
                self.cell.anchor_open = True
            elif tag in {"div", "br", "p"}:
                self.cell.events.append(("data", " | "))
            if tag == "span" and "text-primary" in attributes.get("class", "").split():
                self.primary_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False
        if self.cell is not None:
            if tag == "a" and self.cell.anchor_open:
                self.cell.events.append(("anchor_end", ""))
                self.cell.anchor_open = False
            if tag == "span" and self.primary_depth:
                self.primary_depth -= 1
            if tag in {"td", "th"}:
                self.cell = None
        if tag == "tr" and self.tr_depth:
            self.tr_depth -= 1
            if self.tr_depth == 0 and self.row is not None:
                self.rows.append(self.row)
                self.row = None

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)
        if self.cell is not None:
            self.cell.events.append(("data", data))
            if self.primary_depth:
                self.primary_parts.append(data)


def _parse_materials(cell: Cell) -> list[dict[str, Any]]:
    events = cell.events
    result: list[dict[str, Any]] = []
    is_scrap = False
    i = 0
    while i < len(events):
        kind, value = events[i]
        if kind == "data" and "―" in value:
            is_scrap = True
        if kind != "anchor_start":
            i += 1
            continue
        href = value
        name_parts: list[str] = []
        i += 1
        while i < len(events) and events[i][0] != "anchor_end":
            if events[i][0] == "data":
                name_parts.append(events[i][1])
            i += 1
        name = " ".join("".join(name_parts).split())
        tail_parts: list[str] = []
        i += 1
        while i < len(events) and events[i][0] != "anchor_start":
            if events[i][0] == "data":
                tail_parts.append(events[i][1])
            i += 1
        tail = " ".join("".join(tail_parts).split())
        quantity_match = re.search(r"(?:x\s*|:\s*)(\d+)", tail, re.IGNORECASE)
        quantity = int(quantity_match.group(1)) if quantity_match else None
        result.append({
            "name": name or "unknown",
            "quantity": quantity if quantity is not None else "unknown",
            "unit": "category_points" if "/category/" in href else "item",
            "href": href,
            "scrap": is_scrap,
        })
        is_scrap = is_scrap or "―" in tail
    return result


def _parse_level_row(cells: list[Cell]) -> dict[str, Any] | None:
    if len(cells) != 7:
        return None
    first = cells[0].text
    level_match = re.search(r"\bLV\s*(\d+)\b", first, re.IGNORECASE)
    raw_match = re.search(r"\d+", cells[1].text)
    rarity_match = re.search(r"\bRare\s+(\d+|[IVXLCDM]+)\b", cells[6].text, re.IGNORECASE)
    if not level_match or not raw_match or not rarity_match:
        return None
    rarity_token = rarity_match.group(1).upper()
    rarity = int(rarity_token) if rarity_token.isdigit() else ROMAN_RARITIES.get(rarity_token)
    if rarity is None:
        return None
    element_match = re.search(r"\b(Fir|Wat|Ice|Thn|Drn|Dra|Non|None)\s+(\d+)\b", cells[2].text)
    affinity_match = re.search(r"([+-]?\d+)%", cells[2].text)
    charges = re.findall(r"(Rapid|Spread|Pierce|Heavy)\s*Lv\s*(\d+)", cells[3].text, re.IGNORECASE)
    if len(charges) != 4:
        charges = []
    available = " ".join(cells[4].text.split())
    slot_count = len(re.findall(r"[◯○]", cells[5].text))
    result = {
        "level": int(level_match.group(1)),
        "displayName": first[:level_match.start()].strip(),
        "raw": int(raw_match.group()),
        "element": ELEMENT_CODES.get(element_match.group(1), "unknown") if element_match else "unknown",
        "elementValue": int(element_match.group(2)) if element_match else "unknown",
        "affinity": int(affinity_match.group(1)) if affinity_match else 0,
        "affinityDisplayed": affinity_match.group(0) if affinity_match else "0%",
        "charges": [{"type": kind.title(), "level": int(value)} for kind, value in charges],
        "coatingsText": available,
        "slotsDisplay": cells[5].text,
        "slotCount": slot_count,
        "rarity": rarity,
    }
    return result


def parse_branch_page(html: str, url: str, fetched_at: str) -> dict[str, Any]:
    parser = TableParser()
    parser.feed(html)
    levels: dict[int, dict[str, Any]] = {}
    for row in parser.rows:
        parsed = _parse_level_row(row.cells)
        if parsed:
            levels[parsed["level"]] = parsed
    for row in parser.rows:
        if len(row.cells) != 4:
            continue
        match = re.search(r"\bLV\s*(\d+)\b", row.cells[0].text, re.IGNORECASE)
        if not match or int(match.group(1)) not in levels:
            continue
        level = levels[int(match.group(1))]
        price_match = re.search(r"[\d,]+", row.cells[1].text)
        level["price"] = int(price_match.group().replace(",", "")) if price_match else "unknown"
        level["createMaterials"] = _parse_materials(row.cells[2])
        level["upgradeMaterials"] = _parse_materials(row.cells[3])
        level["createKey"] = "Key" in row.cells[2].text
        level["upgradeKey"] = "Key" in row.cells[3].text
    return {
        "source": SOURCE_NAME,
        "url": url,
        "fetchedAt": fetched_at,
        "pageTitle": " ".join("".join(parser.title_parts).split()),
        "htmlSha256": hashlib.sha256(html.encode("utf-8")).hexdigest(),
        "versionStatus": VERSION_STATUS,
        "confidence": "source_unique_pending_version_check",
        "levels": [levels[key] for key in sorted(levels)],
    }


def load_branches(db_path: Path) -> list[dict[str, Any]]:
    connection = sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    try:
        rows = connection.execute("""
            SELECT id_arma, kiranico_slug, nombre_base_en, nombre_final_en,
                   id_arma_padre, nivel_ramificacion_padre, niveles_totales
            FROM arcos_ramas ORDER BY id_arma
        """).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


def fetch_branch(branch: dict[str, Any], timeout: int) -> dict[str, Any]:
    url = f"https://mhgu.kiranico.com/weapon/{branch['kiranico_slug']}"
    fetched_at = datetime.now(timezone.utc).isoformat()
    try:
        request = Request(url, headers={"User-Agent": "MHGU-balance-audit/1.0"})
        with urlopen(request, timeout=timeout) as response:
            html = response.read().decode("utf-8")
        parsed = parse_branch_page(html, url, fetched_at)
        return {"branch": branch, "status": "ok", **parsed}
    except HTTPError as error:
        return {"branch": branch, "url": url, "fetchedAt": fetched_at,
                "status": f"http_{error.code}", "levels": []}
    except (URLError, TimeoutError, UnicodeError) as error:
        return {"branch": branch, "url": url, "fetchedAt": fetched_at,
                "status": type(error).__name__, "levels": []}


def _atomic_json(path: Path, data: Any) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(path)


def _write_levels_csv(path: Path, branches: list[dict[str, Any]]) -> None:
    fields = [
        "branchId", "branchSlug", "baseNameEn", "finalNameEn", "level", "displayName",
        "raw", "element", "elementValue", "affinity", "charges", "coatingsText",
        "slotCount", "slotsDisplay", "rarity", "price", "createKey", "upgradeKey",
        "createMaterials", "upgradeMaterials", "url", "fetchedAt", "htmlSha256",
        "versionStatus", "confidence", "status",
    ]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for branch_result in branches:
            branch = branch_result["branch"]
            for level in branch_result.get("levels", []):
                writer.writerow({
                    "branchId": branch["id_arma"], "branchSlug": branch["kiranico_slug"],
                    "baseNameEn": branch["nombre_base_en"], "finalNameEn": branch["nombre_final_en"],
                    "level": level["level"], "displayName": level["displayName"],
                    "raw": level["raw"], "element": level["element"],
                    "elementValue": level["elementValue"], "affinity": level["affinity"],
                    "charges": json.dumps(level["charges"], ensure_ascii=False),
                    "coatingsText": level["coatingsText"], "slotCount": level["slotCount"],
                    "slotsDisplay": level["slotsDisplay"], "rarity": level["rarity"],
                    "price": level.get("price", "unknown"),
                    "createKey": level.get("createKey", "unknown"),
                    "upgradeKey": level.get("upgradeKey", "unknown"),
                    "createMaterials": json.dumps(level.get("createMaterials", []), ensure_ascii=False),
                    "upgradeMaterials": json.dumps(level.get("upgradeMaterials", []), ensure_ascii=False),
                    "url": branch_result["url"], "fetchedAt": branch_result["fetchedAt"],
                    "htmlSha256": branch_result.get("htmlSha256", "unknown"),
                    "versionStatus": VERSION_STATUS, "confidence": branch_result.get("confidence", "unknown"),
                    "status": branch_result["status"],
                })


def run(args: argparse.Namespace) -> None:
    branches = load_branches(args.db)
    if args.only_slug:
        branches = [branch for branch in branches if branch["kiranico_slug"] in args.only_slug]
    if args.limit:
        branches = branches[:args.limit]
    results: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(fetch_branch, branch, args.timeout): branch for branch in branches}
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            print(f"{result['branch']['id_arma']:3d} {result['branch']['nombre_final_en']}: "
                  f"{result['status']} ({len(result.get('levels', []))} levels)", flush=True)
    results.sort(key=lambda item: int(item["branch"]["id_arma"]))
    output_dir = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "EVIDENCIA_KIRANICO_RAMAS.json"
    csv_path = output_dir / "EVIDENCIA_KIRANICO_NIVELES.csv"
    if json_path.exists() or csv_path.exists():
        raise FileExistsError("Las salidas ya existen; conserva la evidencia previa y usa otro directorio.")
    _atomic_json(json_path, {
        "schemaVersion": 2,
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "databaseSha256": hashlib.sha256(args.db.read_bytes()).hexdigest(),
        "source": SOURCE_NAME,
        "versionStatus": VERSION_STATUS,
        "branchCount": len(results),
        "okCount": sum(item["status"] == "ok" for item in results),
        "branches": results,
    })
    _write_levels_csv(csv_path, results)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results" / "external_kiranico_v2")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--timeout", type=int, default=45)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--only-slug", nargs="*", default=[])
    run(parser.parse_args())


if __name__ == "__main__":
    main()
