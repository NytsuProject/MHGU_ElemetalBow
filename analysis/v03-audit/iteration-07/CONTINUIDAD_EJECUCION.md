# Continuidad de ejecución — Iteración 07

## Estado

I07 es una simulación local reproducible. No hay commit, push, merge, PR ni implementación autorizados. No se han ejecutado pruebas manuales ni modificado Recomp, `main`, I03–I06 o bases de datos.

## Regeneración

Desde la raíz del repositorio:

```bash
python analysis/v03-audit/iteration-07/scripts/simulate_iteration_07.py
# Opcional, para regenerar resúmenes, sensibilidades y manifiesto desde RESULTADOS_SIMULACION_I07.csv:
python analysis/v03-audit/iteration-07/scripts/simulate_iteration_07.py --aggregate-only
python analysis/v03-audit/iteration-07/scripts/generate_i07_reports.py
python analysis/v03-audit/iteration-07/scripts/verify_i07_manifest.py --write
python analysis/v03-audit/iteration-07/scripts/simulate_iteration_07.py --check
python analysis/v03-audit/iteration-07/scripts/generate_i07_reports.py --check
python analysis/v03-audit/iteration-07/scripts/verify_i07_manifest.py --check
python -m unittest discover -s analysis/v03-audit/iteration-07/tests -p 'test_*.py' -v
```

## Orden de lectura

1. `RECOMENDACION_FINAL.md`.
2. `COMPARACION_PAQUETES_I07.csv`.
3. `RESUMEN_POR_ETAPA_FAMILIA_I07.csv`, `RESUMEN_POR_PERFIL_I07.csv` y `COMPARACIONES_RAW_ELEMENTAL_I07.csv`.
4. `SENSIBILIDAD_PARAMETROS_I07.csv`.
5. `SUPUESTOS_Y_LIMITACIONES_I07.md` y `MODELO_SIMULACION_I07.md`.

## Siguiente decisión

No implementar automáticamente el candidato. Primero obtener evidencia Recomp por componente, verificar progresión/recetas y construir o validar builds equivalentes. Cualquier nueva selección debe congelar parámetros y usar una evaluación prospectiva una única vez; 72/105 siguen excluidos de I07.
