# Auditoría del balance elemental de arcos MHGU — v0.3

Paquete de revisión para analizar las estimaciones, las builds, el modelo y la propuesta de balance v0.3. Se preparó el 28 de noviembre de 2026 a partir de la auditoría local. La autorización para subir estos artefactos al repositorio se dio después de generar los resultados; el manifiesto de entrada conserva las condiciones registradas durante esa ejecución.

## Qué contiene

- `docs/`: auditoría del modelo, validación de builds, comparación de daño y propuesta v0.4.
- `audit_v03/`: datos estructurados y resultados finales verificados.
- `audit_v03/sim_results_verified.json.gz`: archivo íntegro de simulación, comprimido sin alterar su contenido al descomprimirlo. Su SHA-256 esperado figura en `input_manifest_final_v3.json`.
- `audit_v03/sim_results_index.json` y `audit_v03/sim_profiles/`: índice, resúmenes y vistas JSON por perfil para lectura rápida; incluye los 15 perfiles elementales (Rapid, Spread y Pierce × cinco elementos).
- `audit_v03/real_builds_verified.json` y `equal_slot_builds_verified.json`: perfiles de equipo y parejas con presupuesto de ranuras equiparado.
- `audit_v03/raw_heavy.json`: perfil Raw/Heavy evaluado en los escenarios A/B/C.
- `audit_v03/pre_audit_reproduction.json`: reproducción de las cifras que estaban publicadas antes de esta auditoría.
- `audit_v03/sensitivity_v04.json`: pruebas de sensibilidad usadas para orientar la propuesta v0.4.
- `audit_v03/test_results.txt` y `tests/test_damage_model_audit.py`: registro y fuente de las 14 pruebas de la auditoría.
- `damage_model.py`, la copia previa congelada y `scripts/`: modelo y scripts de análisis usados.
- `simulacion_v03_builds_equivalentes.md`: informe preliminar preservado para comparar con la auditoría.

## Lectura recomendada

1. Empezar por `docs/AUDITORIA_SIMULACION_V03.md` para conocer fórmulas, supuestos y límites.
2. Revisar `docs/VALIDACION_BUILDS_V03.md` junto con los dos JSON de builds.
3. Consultar `docs/RESULTADOS_BALANCE_V03.md` y el índice/perfiles de simulación.
4. Usar `docs/PROPUESTA_BALANCE_V04.md` como propuesta de medición; no presenta multiplicadores definitivos para v0.4.

## Límites de interpretación y reproducción

Estos números son daño modelado, no mediciones del ejecutable MHGU Recomp y no representan DPS. El modelo no mide cadencia, stamina, animaciones ni trayectorias reales. Los resultados dependen de los supuestos y escenarios descritos en los informes; las builds no incorporan talismanes porque la tabla local no estaba disponible. El registro de 14 pruebas corresponde a la ejecución ya documentada en `test_results.txt`.

Las bases SQLite locales no se incluyen en este paquete. Para reproducir los scripts, se necesitan `DB/mhgu_elemental_bow.sqlite` y `DB/mhgu_armaduras_joyas.sqlite` junto a `damage_model.py`, con los SHA-256 registrados en `audit_v03/input_manifest_final_v3.json`. Los scripts esperan la estructura de directorios de este paquete y escriben resultados bajo `audit_v03/`. No se incluyen datos ni archivos del juego.

Para recuperar el JSON íntegro de simulación, descomprima `audit_v03/sim_results_verified.json.gz` como `audit_v03/sim_results_verified.json`; el SHA-256 resultante debe coincidir con la entrada correspondiente del manifiesto.
