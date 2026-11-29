# Iteración 02 — auditoría corregida de arcos MHGU

Esta carpeta contiene una revisión reproducible de la auditoría v0.3. Corrige la evaluación de niveles de habilidades, vuelve a buscar builds fabricables y recalcula de forma simétrica la sensibilidad de C4. No implementa v0.4 ni cambia los valores definitivos de v0.3.

## Resultado principal

- El criterio anterior contaba como completos algunos objetivos cuyo árbol estaba activo en un nivel menor. Se detectaron 12 falsos positivos al volver a evaluar las builds de Iteración 01.
- Cambió el conjunto de armaduras o joyas de las 19 builds best-found comparadas.
- Ninguna de las 15 parejas elementales/Raw de la modalidad A alcanzó equivalencia completa de los siete objetivos. Hubo 41 coincidencias de rol y nivel objetivo entre 105 oportunidades.
- Ninguna build llegó a 7/7 objetivos dentro de la búsqueda acotada. Esto no demuestra que sea imposible con una búsqueda exhaustiva.
- Las comparaciones de daño siguen siendo estimaciones del modelo. No son DPS ni mediciones ejecutadas dentro de MHGU Recomp.

## Contenido

- **docs/CORRECCION_OPTIMIZADOR_BUILDS.md**: definición de objetivos y corrección del evaluador.
- **docs/VALIDACION_BUILDS_V2.md**: búsqueda de armaduras/joyas, presupuestos y equivalencia.
- **docs/RESULTADOS_BALANCE_V2.md**: armas, perfiles, escenarios y resultados regenerados.
- **docs/SENSIBILIDAD_V2.md**: barrido de un factor a la vez y corrección simétrica de C4.
- **docs/AUDITORIA_FINAL_V03.md**: respuestas a las preguntas de auditoría y límites pendientes.
- **build_optimizer.py** y **damage_model_v2.py**: implementaciones usadas por esta iteración. El modelo raíz no se modifica.
- **scripts/**: regeneración de builds, parejas, simulaciones y sensibilidad.
- **tests/test_audit_iteration_02.py**: pruebas nuevas para habilidades, emparejamiento y sensibilidad.
- **audit_v03_v2/**: resultados y manifiesto de esta iteración. **sensitivity_v2_preview_initial.json** conserva la primera salida preliminar; el resultado corregido y documentado es **sensitivity_v2.json**.

El JSON completo de builds pesa 26,7 MB sin comprimir. También se incluye **real_builds_v2.json.gz**, una copia gzip determinista cuyo contenido al descomprimir es idéntico. Para facilitar la revisión desde GitHub, los cinco JSON de mayor tamaño se almacenan allí como archivos **.json.gz.b64** (Base64 de gzip); sus equivalentes legibles permanecen en el espacio local y los hashes de ambas formas constan en el manifiesto. El contenido se reconstruye con Python:

~~~powershell
python -c "import base64,gzip,pathlib,sys; pathlib.Path(sys.argv[2]).write_bytes(gzip.decompress(base64.b64decode(pathlib.Path(sys.argv[1]).read_bytes())))" ".\analysis\v03-audit\iteration-02\audit_v03_v2\real_builds_v2.json.gz.b64" ".\analysis\v03-audit\iteration-02\audit_v03_v2\real_builds_v2.json"
~~~

La primera auditoría permanece en **audit_v03/**, **scripts/**, **docs/**, **tests/** y **publish_package_v03/**; no se sustituyó ningún archivo de esa auditoría.

## Datos y reproducción

Se usaron las bases locales **DB/mhgu_elemental_bow.sqlite** y **DB/mhgu_armaduras_joyas.sqlite** como solo lectura. Sus SHA-256 coinciden con **audit_v03/input_manifest_final_v3.json**. No se incluyen las bases en esta entrega. No se modificaron archivos de MHGU Recomp.

La referencia publicada para comprobar las entradas es **audit_v03/input_manifest_final_v3.json** (no **input_manifest.json**). La ruta solicitada **analysis/v03-audit/README.md** no estaba en esta copia local, así que se leyó desde la rama de referencia del repositorio y también se revisó **publish_package_v03/README.md**. La copia local no contiene metadatos Git. El paquete de esta iteración se publica en **analysis/v03-audit/iteration-02/** sobre **review/v03-audit-fixes**, sin fusionar ni tocar **main**.

Requisitos observados al generar: Python 3.13.17. Para reproducir, ejecute desde la raíz del proyecto en PowerShell. Use una carpeta nueva para que los scripts no tengan que sobrescribir resultados:

~~~powershell
$Run = ".\analysis\v03-audit\iteration-02\reproduction"
$WeaponDb = ".\DB\mhgu_elemental_bow.sqlite"
$GearDb = ".\DB\mhgu_armaduras_joyas.sqlite"
New-Item -ItemType Directory -Force $Run | Out-Null

python .\analysis\v03-audit\iteration-02\scripts\solve_real_builds_v2.py --weapon-db $WeaponDb --gear-db $GearDb --output "$Run\real_builds_v2.json"
python .\analysis\v03-audit\iteration-02\scripts\match_build_slot_budgets_v2.py --input "$Run\real_builds_v2.json" --output "$Run\equal_slot_builds_v2.json"
python .\analysis\v03-audit\iteration-02\scripts\generate_results_v2.py --weapon-db $WeaponDb --gear-db $GearDb --pairs "$Run\equal_slot_builds_v2.json" --real-builds "$Run\real_builds_v2.json" --baseline-real-builds ".\audit_v03\real_builds_verified.json" --output "$Run\sim_results_v2.json.gz" --index "$Run\sim_results_v2_index.json" --baseline-summary "$Run\baseline_comparison_v2.json"
python .\analysis\v03-audit\iteration-02\scripts\sensitivity_v2.py --weapon-db $WeaponDb --gear-db $GearDb --pairs "$Run\equal_slot_builds_v2.json" --output "$Run\sensitivity_v2.json"
~~~

La batería puede ejecutarse así:

~~~powershell
python -m unittest discover -s .\tests -p test_damage_model_audit.py -v
python -m unittest discover -s .\analysis\v03-audit\iteration-02\tests -v
~~~

Las bases SQLite y los archivos de juego no deben copiarse al repositorio. Los SHA-256, parámetros, scripts, resultados y resumen real de pruebas están en **audit_v03_v2/input_manifest_v2.json** y **audit_v03_v2/test_results_v2.txt**.

Ejecución verificada en esta Iteración 02: 14 pruebas originales y 15 nuevas; 29 aprobadas.

