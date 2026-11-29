# Continuidad de ejecución — Iteración 06

## Estado de entrada

- Rama: `iteration-06-recomp-validation`.
- Base: `iteration-05-stage-family` en `a0fdecdbea559d870cfb05a7d75cd7935fce66a7`.
- I05 permanece intacto.
- No se ha ejecutado ninguna prueba manual ni calibración I06.
- No se ha hecho commit, push, merge ni PR de I06.

## Orden recomendado

1. **Piloto Recomp:** ejecutar Raw/distancia, hitzone elemental, C4 y Power Shot elemental. Registrar versión, build y evidencia.
2. **Ingesta:** importar el piloto y revisar `RESUMEN_ERRORES.csv` y `ERROR_POR_COMPONENTE.csv`.
3. **Mecánicas:** completar solo los casos necesarios para explicar las desviaciones; no calibrar con la validación prospectiva.
4. **Builds:** buscar un vector objetivo común para cada pareja. Si no existe tras una búsqueda documentada, registrar `no_equivalent_build_available`; no usar ranuras como atajo.
5. **Progresión:** herrero de Recomp para las 20 excepciones; adjuntar captura, materiales y desbloqueo. Mantener `unknown` sin evidencia.
6. **Predeclaración:** verificar los gates de 72/105. Si se cumplen, evaluar una sola vez con parámetros congelados.
7. **Decisión:** actualizar hipótesis solo con registro explícito y nueva versión; no sobrescribir I05.

## Comandos de verificación

```bash
python analysis/v03-audit/iteration-06/scripts/audit_iteration_05_i06.py --check
python analysis/v03-audit/iteration-06/scripts/generate_i06_templates.py --check
python -m unittest discover -s analysis/v03-audit/iteration-06/tests -v
```

## Condición para una Iteración 07

No abrir otra ronda de balance hasta que exista error por componente explicado, builds equivalentes demostradas y progresión MHGU verificada. La validación 72/105 no puede reutilizarse para ajustar los mismos parámetros.
