# Continuidad de ejecución I08

## Estado

Iteración 08 preparada localmente en `iteration-08-correccion-hitzones`, sin commit, push, merge, PR ni implementación del mod. I07 permanece intacto.

## Orden de ejecución

```bash
python analysis/v03-audit/iteration-08/scripts/simulate_iteration_08.py --mode prepare --sample all_eligible_hitzones
python analysis/v03-audit/iteration-08/scripts/simulate_iteration_08.py --mode prepare --sample representative_no_shot_filter
python analysis/v03-audit/iteration-08/scripts/simulate_iteration_08.py --mode pair --sample all_eligible_hitzones --pair P01
python analysis/v03-audit/iteration-08/scripts/simulate_iteration_08.py --mode pair --sample representative_no_shot_filter --pair P01
python analysis/v03-audit/iteration-08/scripts/simulate_iteration_08.py --mode merge --sample all_eligible_hitzones
python analysis/v03-audit/iteration-08/scripts/simulate_iteration_08.py --mode merge --sample representative_no_shot_filter
python analysis/v03-audit/iteration-08/scripts/simulate_iteration_08.py --mode aggregate
python analysis/v03-audit/iteration-08/scripts/simulate_iteration_08.py --mode verify-pair --sample all_eligible_hitzones --pair P01
python analysis/v03-audit/iteration-08/scripts/simulate_iteration_08.py --mode verify-pair --sample representative_no_shot_filter --pair P01
python analysis/v03-audit/iteration-08/scripts/simulate_iteration_08.py --mode check
python analysis/v03-audit/iteration-08/scripts/generate_i08_reports.py
python analysis/v03-audit/iteration-08/scripts/verify_i08_manifest.py --write
python analysis/v03-audit/iteration-08/scripts/verify_i08_manifest.py --check
python -m unittest discover -s analysis/v03-audit/iteration-08/tests -p test_iteration_08.py -v
```

## Archivos grandes

`RESULTADOS_SIMULACION_I08.csv` y `RESULTADOS_REPRESENTATIVOS_I08.csv` superan el límite de 100 MB por archivo de GitHub y se publican con Git LFS. Después de clonar, ejecutar `git lfs pull` para recuperar su contenido completo; los hashes del manifiesto corresponden al CSV completo, no al puntero LFS.

Los shards por pareja permiten reanudar cálculos largos. El manifiesto de shards conserva hashes; los CSV de shard son intermedios y no son necesarios para leer los resultados fusionados.

## Resultado

Estado: `NO_ACCEPTABLE_PACKAGE`. Mejor paquete: `BALANCE_B_MODERATE`. Escenarios: 48054 principales y 12057 representativos. Resultados: 192216 y 48228.

## Siguiente paso

Revisar los entregables y obtener evidencia Recomp controlada. Cualquier commit, push, PR, fusión o implementación requiere autorización posterior del usuario.
