#!/usr/bin/env python3
"""
Servidor web ligero de descargas y consulta rápida para la base de datos de Armaduras y Joyas de MHGU.
Escucha en 0.0.0.0:8000 y utiliza enlaces con target="_blank" + respaldo directo a GitHub (main)
para evitar el bloqueo de descargas dentro de iframes con sandbox (sin allow-downloads).
"""

from __future__ import annotations

import io
import json
import os
import sqlite3
import urllib.parse
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DOCS_DIR = ROOT / "docs"
DB_PATH = DATA_DIR / "mhgu_armaduras_joyas.sqlite"
GH_RAW_BASE = "https://github.com/NytsuProject/MHGU_ElemetalBow/raw/main/data"

DOWNLOAD_FILES: dict[str, tuple[Path, str, str]] = {
    "mhgu_armaduras_joyas.sqlite": (
        DATA_DIR / "mhgu_armaduras_joyas.sqlite",
        "application/octet-stream",
        f"{GH_RAW_BASE}/mhgu_armaduras_joyas.sqlite",
    ),
    "mhgu_armaduras_joyas_pack.zip": (
        DATA_DIR / "mhgu_armaduras_joyas_pack.zip",
        "application/zip",
        f"{GH_RAW_BASE}/mhgu_armaduras_joyas_pack.zip",
    ),
    "mhgu_elemental_bow.sqlite": (
        DATA_DIR / "mhgu_elemental_bow.sqlite",
        "application/octet-stream",
        f"{GH_RAW_BASE}/mhgu_elemental_bow.sqlite",
    ),
    "armaduras_artillero.csv": (
        DATA_DIR / "csv" / "armaduras_artillero.csv",
        "text/csv; charset=utf-8",
        f"{GH_RAW_BASE}/csv/armaduras_artillero.csv",
    ),
    "armaduras_familias.csv": (
        DATA_DIR / "csv" / "armaduras_familias.csv",
        "text/csv; charset=utf-8",
        f"{GH_RAW_BASE}/csv/armaduras_familias.csv",
    ),
    "armadura_puntos_habilidad.csv": (
        DATA_DIR / "csv" / "armadura_puntos_habilidad.csv",
        "text/csv; charset=utf-8",
        f"{GH_RAW_BASE}/csv/armadura_puntos_habilidad.csv",
    ),
    "armadura_materiales.csv": (
        DATA_DIR / "csv" / "armadura_materiales.csv",
        "text/csv; charset=utf-8",
        f"{GH_RAW_BASE}/csv/armadura_materiales.csv",
    ),
    "joyas.csv": (
        DATA_DIR / "csv" / "joyas.csv",
        "text/csv; charset=utf-8",
        f"{GH_RAW_BASE}/csv/joyas.csv",
    ),
    "joya_recetas.csv": (
        DATA_DIR / "csv" / "joya_recetas.csv",
        "text/csv; charset=utf-8",
        f"{GH_RAW_BASE}/csv/joya_recetas.csv",
    ),
    "arboles_habilidad.csv": (
        DATA_DIR / "csv" / "arboles_habilidad.csv",
        "text/csv; charset=utf-8",
        f"{GH_RAW_BASE}/csv/arboles_habilidad.csv",
    ),
    "habilidades_activadas.csv": (
        DATA_DIR / "csv" / "habilidades_activadas.csv",
        "text/csv; charset=utf-8",
        f"{GH_RAW_BASE}/csv/habilidades_activadas.csv",
    ),
    "auditoria_armaduras_joyas.csv": (
        DATA_DIR / "csv" / "auditoria_armaduras_joyas.csv",
        "text/csv; charset=utf-8",
        f"{GH_RAW_BASE}/csv/auditoria_armaduras_joyas.csv",
    ),
    "armaduras_artillero.json": (
        DATA_DIR / "json" / "armaduras_artillero.json",
        "application/json; charset=utf-8",
        f"{GH_RAW_BASE}/json/armaduras_artillero.json",
    ),
    "joyas_y_habilidades.json": (
        DATA_DIR / "json" / "joyas_y_habilidades.json",
        "application/json; charset=utf-8",
        f"{GH_RAW_BASE}/json/joyas_y_habilidades.json",
    ),
}


def human_size(num_bytes: int) -> str:
    if num_bytes < 1024:
        return f"{num_bytes} B"
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.1f} KB"
    return f"{num_bytes / (1024 * 1024):.2f} MB"


def ensure_zip_exists() -> Path:
    zp = DATA_DIR / "mhgu_armaduras_joyas_pack.zip"
    if zp.exists():
        return zp
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(DATA_DIR / "mhgu_armaduras_joyas.sqlite", "mhgu_armaduras_joyas.sqlite")
        zf.write(DOCS_DIR / "ARMADURAS_Y_JOYAS_ESQUEMA.md", "ARMADURAS_Y_JOYAS_ESQUEMA.md")
        for key, (fpath, _, _) in DOWNLOAD_FILES.items():
            if key.endswith(".csv"):
                zf.write(fpath, f"csv/{key}")
            elif key.endswith(".json"):
                zf.write(fpath, f"json/{key}")
    zp.write_bytes(buf.getvalue())
    return zp


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Descargar Base de Datos — Armaduras y Joyas MHGU</title>
  <style>
    :root {
      --bg: #0d1117;
      --panel: #161b22;
      --panel-2: #1f2630;
      --border: #30363d;
      --text: #e6edf3;
      --muted: #8b949e;
      --gold: #f0b429;
      --gold-hover: #f7c948;
      --emerald: #2ea043;
      --emerald-hover: #3fb950;
      --blue: #58a6ff;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: radial-gradient(circle at top, #1b2230 0%, var(--bg) 55%);
      color: var(--text);
      line-height: 1.5;
    }
    .wrap {
      max-width: 1080px;
      margin: 0 auto;
      padding: 28px 20px 64px;
    }
    .notice {
      background: rgba(88, 166, 255, 0.12);
      border: 1px solid rgba(88, 166, 255, 0.4);
      border-radius: 10px;
      padding: 12px 16px;
      margin-bottom: 18px;
      font-size: 13.5px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
    }
    .notice a {
      color: #ffffff;
      background: #1f6feb;
      padding: 7px 14px;
      border-radius: 8px;
      text-decoration: none;
      font-weight: 700;
      white-space: nowrap;
    }
    .hero {
      background: linear-gradient(135deg, rgba(240,180,41,0.12), rgba(88,166,255,0.08));
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 26px;
      margin-bottom: 24px;
    }
    .badge {
      display: inline-block;
      padding: 4px 10px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 600;
      background: rgba(46, 160, 67, 0.2);
      color: #56d364;
      border: 1px solid rgba(86, 211, 100, 0.35);
      margin-bottom: 10px;
    }
    h1 {
      margin: 0 0 8px;
      font-size: 26px;
      letter-spacing: -0.02em;
    }
    .sub {
      margin: 0 0 20px;
      color: var(--muted);
      font-size: 15px;
    }
    .cta-row {
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
    }
    .btn {
      display: inline-flex;
      align-items: center;
      gap: 10px;
      padding: 13px 20px;
      border-radius: 10px;
      font-weight: 700;
      font-size: 15px;
      text-decoration: none;
      transition: transform 0.12s ease, background 0.15s ease;
      cursor: pointer;
      border: none;
    }
    .btn:hover { transform: translateY(-1px); }
    .btn-primary {
      background: var(--gold);
      color: #11161d;
    }
    .btn-primary:hover { background: var(--gold-hover); }
    .btn-zip {
      background: var(--emerald);
      color: #ffffff;
    }
    .btn-zip:hover { background: var(--emerald-hover); }
    .btn-secondary {
      background: var(--panel-2);
      color: var(--text);
      border: 1px solid var(--border);
    }
    .btn-secondary:hover { border-color: var(--blue); }
    .stats {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 12px;
      margin-bottom: 28px;
    }
    .stat-card {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 16px;
    }
    .stat-num {
      font-size: 24px;
      font-weight: 800;
      color: var(--gold);
    }
    .stat-lbl {
      font-size: 13px;
      color: var(--muted);
    }
    h2 {
      font-size: 18px;
      margin: 28px 0 12px;
    }
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(310px, 1fr));
      gap: 12px;
    }
    .file-card {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px 16px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
    }
    .file-name {
      font-weight: 600;
      font-size: 14px;
      word-break: break-all;
    }
    .file-meta {
      font-size: 12px;
      color: var(--muted);
    }
    .btn-group {
      display: flex;
      gap: 6px;
      flex-shrink: 0;
    }
    .dl-small {
      padding: 7px 11px;
      border-radius: 8px;
      background: var(--panel-2);
      color: var(--blue);
      text-decoration: none;
      font-size: 12.5px;
      font-weight: 600;
      border: 1px solid var(--border);
      white-space: nowrap;
    }
    .dl-small:hover { border-color: var(--blue); }
    .search-box {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px;
      margin-top: 24px;
    }
    .search-controls {
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      margin-bottom: 14px;
    }
    input, select {
      background: var(--bg);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 9px 12px;
      font-size: 14px;
    }
    input { flex: 1; min-width: 220px; }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
    }
    th, td {
      text-align: left;
      padding: 8px 10px;
      border-bottom: 1px solid var(--border);
    }
    th { color: var(--muted); font-weight: 600; }
  </style>
</head>
<body>
  <div class="wrap">
    <div class="notice">
      <span>💡 <strong>Nota:</strong> El visor integrado usa un iframe protegido; todos los botones abren la descarga en una pestaña externa para que tu navegador guarde el archivo sin bloqueo.</span>
      <a href="./" target="_blank" rel="noopener noreferrer">↗ Abrir portal en pestaña completa</a>
    </div>

    <div class="hero">
      <div class="badge">✓ Triple Validación 100 % (mhgu.db + Kiranico ES + Athena ASS)</div>
      <h1>Base de Datos de Armaduras y Joyas — MHGU Elemental Bow</h1>
      <p class="sub">
        Catálogo completo en español, inglés y japonés de todas las armaduras equipables con Arco/Artillero
        (Rango Bajo, Alto, G y Desviantes), las 242 joyas fabricables y los 205 árboles de habilidad.
      </p>
      <div class="cta-row">
        <a class="btn btn-primary" href="__GH_SQLITE_URL__" target="_blank" rel="noopener noreferrer">
          ⬇ Descargar Armaduras y Joyas (.sqlite · __STANDALONE_SIZE__)
        </a>
        <a class="btn btn-zip" href="__GH_ZIP_URL__" target="_blank" rel="noopener noreferrer">
          ⬇ Descargar Paquete Completo (.zip · SQLite + CSV + JSON · __ZIP_SIZE__)
        </a>
        <a class="btn btn-secondary" href="__GH_UNIFIED_URL__" target="_blank" rel="noopener noreferrer">
          ⬇ Base Unificada Completa (.sqlite · __UNIFIED_SIZE__)
        </a>
      </div>
    </div>

    <div class="stats">
      <div class="stat-card">
        <div class="stat-num">3.430</div>
        <div class="stat-lbl">Piezas MHGU (+93 DLC MHXX JP)</div>
      </div>
      <div class="stat-card">
        <div class="stat-num">242</div>
        <div class="stat-lbl">Joyas fabricables (100 % catálogo)</div>
      </div>
      <div class="stat-card">
        <div class="stat-num">205 / 326</div>
        <div class="stat-lbl">Árboles / Habilidades activadas</div>
      </div>
      <div class="stat-card">
        <div class="stat-num">0 errores</div>
        <div class="stat-lbl">176 notas de auditoría documentadas</div>
      </div>
    </div>

    <h2>Archivos individuales (CSV y JSON)</h2>
    <div class="grid">
      __FILE_CARDS__
    </div>

    <div class="search-box">
      <h2 style="margin-top:0">Explorador rápido en vivo (Armaduras y Joyas)</h2>
      <div class="search-controls">
        <select id="kind">
          <option value="armors">Armaduras de Artillero / Ambos</option>
          <option value="decorations">Joyas fabricables (242)</option>
        </select>
        <input id="q" type="text" placeholder="Buscar por nombre o habilidad (ej. Neset, Hayabusa, Carga veloz, Perforar+, Crítico)..." />
      </div>
      <div style="overflow-x:auto">
        <table>
          <thead id="thead"></thead>
          <tbody id="tbody"></tbody>
        </table>
      </div>
    </div>
  </div>

  <script>
    const kindEl = document.getElementById('kind');
    const qEl = document.getElementById('q');
    const thead = document.getElementById('thead');
    const tbody = document.getElementById('tbody');

    async function runSearch() {
      const kind = kindEl.value;
      const q = encodeURIComponent(qEl.value.trim());
      const res = await fetch(`api/search?kind=${kind}&q=${q}`);
      const data = await res.json();
      if (kind === 'armors') {
        thead.innerHTML = '<tr><th>Nombre (ES)</th><th>Parte</th><th>Rareza</th><th>Defensa</th><th>Res (F/A/R/H/D)</th><th>Ranuras</th><th>Habilidades</th></tr>';
        tbody.innerHTML = data.rows.map(r => `
          <tr>
            <td><strong>${r.nombre_es}</strong><br><span style="color:#8b949e;font-size:11px">${r.nombre_en} · ${r.tipo_cazador}</span></td>
            <td>${r.parte}</td>
            <td>R${r.rareza} (${r.rango})</td>
            <td>${r.defensa_base} → ${r.defensa_max}</td>
            <td>${r.res_fuego}/${r.res_agua}/${r.res_rayo}/${r.res_hielo}/${r.res_draco}</td>
            <td>${r.ranuras_formato}</td>
            <td>${r.resumen_habilidades_es}</td>
          </tr>
        `).join('');
      } else {
        thead.innerHTML = '<tr><th>Joya (ES)</th><th>Rareza</th><th>Ranuras</th><th>Efecto de Habilidad</th><th>Desbloqueo</th></tr>';
        tbody.innerHTML = data.rows.map(r => `
          <tr>
            <td><strong>${r.nombre_es}</strong><br><span style="color:#8b949e;font-size:11px">${r.nombre_en} · ${r.nombre_ja}</span></td>
            <td>R${r.rareza}</td>
            <td>${r.ranuras_formato}</td>
            <td>${r.resumen_habilidades_es}</td>
            <td>Aldea ★${r.desbloqueo_aldeana_estrellas ?? '-'} / RC ${r.desbloqueo_gremio_hr ?? '-'}</td>
          </tr>
        `).join('');
      }
    }
    kindEl.addEventListener('change', runSearch);
    qEl.addEventListener('input', runSearch);
    runSearch();
  </script>
</body>
</html>
"""


class DownloadHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args) -> None:
        return

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        route = parsed.path.lstrip("/")

        if route == "" or route == "index.html":
            zp = ensure_zip_exists()
            cards_html = []
            for fname, (fpath, _, gh_url) in DOWNLOAD_FILES.items():
                if fname.endswith(".sqlite") or fname.endswith(".zip"):
                    continue
                sz = human_size(fpath.stat().st_size)
                fmt_label = "CSV" if fname.endswith(".csv") else "JSON"
                cards_html.append(
                    f'<div class="file-card">'
                    f'<div><div class="file-name">{fname}</div><div class="file-meta">{fmt_label} · {sz}</div></div>'
                    f'<div class="btn-group">'
                    f'<a class="dl-small" href="download/{fname}" target="_blank" rel="noopener noreferrer">⬇ Descargar</a>'
                    f'<a class="dl-small" href="{gh_url}" target="_blank" rel="noopener noreferrer">GitHub</a>'
                    f"</div></div>"
                )
            page = (
                HTML_TEMPLATE.replace(
                    "__STANDALONE_SIZE__",
                    human_size((DATA_DIR / "mhgu_armaduras_joyas.sqlite").stat().st_size),
                )
                .replace("__ZIP_SIZE__", human_size(zp.stat().st_size))
                .replace(
                    "__UNIFIED_SIZE__",
                    human_size((DATA_DIR / "mhgu_elemental_bow.sqlite").stat().st_size),
                )
                .replace("__GH_SQLITE_URL__", DOWNLOAD_FILES["mhgu_armaduras_joyas.sqlite"][2])
                .replace("__GH_ZIP_URL__", DOWNLOAD_FILES["mhgu_armaduras_joyas_pack.zip"][2])
                .replace("__GH_UNIFIED_URL__", DOWNLOAD_FILES["mhgu_elemental_bow.sqlite"][2])
                .replace("__FILE_CARDS__", "\n".join(cards_html))
            )
            body = page.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if route.startswith("download/"):
            fname = route.split("/", 1)[1]
            ensure_zip_exists()
            if fname in DOWNLOAD_FILES:
                fpath, ctype, _ = DOWNLOAD_FILES[fname]
                raw = fpath.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Content-Disposition", f'attachment; filename="{fname}"')
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return

        if route == "api/search":
            qs = urllib.parse.parse_qs(parsed.query)
            kind = qs.get("kind", ["armors"])[0]
            q = qs.get("q", [""])[0].strip()
            conn = sqlite3.connect(DB_PATH)
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()
            like = f"%{q}%"
            if kind == "decorations":
                if q:
                    cur.execute(
                        """
                        SELECT nombre_es, nombre_en, nombre_ja, rareza, ranuras_formato,
                               resumen_habilidades_es, desbloqueo_aldeana_estrellas, desbloqueo_gremio_hr
                        FROM joyas
                        WHERE nombre_es LIKE ? OR nombre_en LIKE ? OR resumen_habilidades_es LIKE ?
                        ORDER BY es_clave_arco DESC, rareza DESC, id_joya ASC
                        LIMIT 40
                        """,
                        (like, like, like),
                    )
                else:
                    cur.execute(
                        """
                        SELECT nombre_es, nombre_en, nombre_ja, rareza, ranuras_formato,
                               resumen_habilidades_es, desbloqueo_aldeana_estrellas, desbloqueo_gremio_hr
                        FROM joyas
                        WHERE es_clave_arco = 1
                        ORDER BY habilidad_positiva_es ASC, ranuras_requeridas DESC
                        LIMIT 40
                        """,
                    )
            else:
                if q:
                    cur.execute(
                        """
                        SELECT nombre_es, nombre_en, parte, tipo_cazador, rareza, rango,
                               defensa_base, defensa_max, res_fuego, res_agua, res_rayo, res_hielo, res_draco,
                               ranuras_formato, resumen_habilidades_es
                        FROM armaduras_artillero
                        WHERE exclusivo_mhxx_jp = 0
                          AND (nombre_es LIKE ? OR nombre_en LIKE ? OR resumen_habilidades_es LIKE ?)
                        ORDER BY rareza DESC, defensa_max DESC
                        LIMIT 40
                        """,
                        (like, like, like),
                    )
                else:
                    cur.execute(
                        """
                        SELECT nombre_es, nombre_en, parte, tipo_cazador, rareza, rango,
                               defensa_base, defensa_max, res_fuego, res_agua, res_rayo, res_hielo, res_draco,
                               ranuras_formato, resumen_habilidades_es
                        FROM armaduras_artillero
                        WHERE exclusivo_mhxx_jp = 0 AND rareza IN (9, 10, 11)
                        ORDER BY defensa_max DESC, ranuras DESC
                        LIMIT 30
                        """,
                    )
            rows = [dict(r) for r in cur.fetchall()]
            conn.close()
            payload = json.dumps({"rows": rows}, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return

        self.send_error(404, "No encontrado")


def main() -> None:
    port = int(os.environ.get("PORT", "8000"))
    ensure_zip_exists()
    server = ThreadingHTTPServer(("0.0.0.0", port), DownloadHandler)
    print(f"Servidor de descargas activo en http://0.0.0.0:{port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
