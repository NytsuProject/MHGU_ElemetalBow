# Ingesta de observaciones manuales — Iteración 06

## 1. Qué hace

El script `scripts/import_observations_i06.py` valida filas manuales, compara predicción y observación, y produce errores por componente, carga, arma y recubrimiento. No carga ni modifica el modelo, no cambia parámetros y no sobrescribe entregables publicados.

## 2. Flujo

1. Copiar `REGISTRO_OBSERVACIONES_RECOMP.csv` a una carpeta de trabajo del usuario.
2. Rellenar una fila por impacto, grupo homogéneo de impactos o secuencia completa.
3. Usar `impactCount` y `releasesRepresented` para indicar exactamente qué daño agregado contiene la fila.
4. Registrar la predicción sellada y su hash antes de introducir el resultado observado.
5. Ejecutar:

```bash
python analysis/v03-audit/iteration-06/scripts/import_observaciones_i06.py --input ruta/al/registro.csv --output-dir analysis/v03-audit/iteration-06/results/ingesta_001
```

El directorio de salida debe estar vacío o no existir. El script no lo sobrescribe.

## 3. Campos obligatorios

- Identidad: `observationId`, `testId`, `repetition`, `observationGranularity`.
- Versión: `recompVersion`, `recompBuildHash`, `platform`, `region`, `gameUnmodified=true`.
- Arco: `bowLevelId`, `bowName`, `branchId`, `upgradeLevel`, Raw, elemento y afinidad mostrados.
- Build: `buildId`, `armorIdsJson`, `jewelsJson`, `activeSkillsJson`, `skillsVerified=true`.
- Objetivo: `monsterId`, `monster`, `hitzoneId`, `part`, `monsterState`.
- Ataque: `charge`, `shotType`, `shotLevel`, `coating`, `impactCount`, `releasesRepresented`.
- Predicción: `predictionId`, `predictionSource`, `predictionConfigSha256`, total predicho.
- Observación: total observado y `evidencePath` existente.
- Estado: `observationStatus=valid` para filas que entran en el cálculo.

Los JSON deben ser listas/objetos válidos. Una build sin habilidades se representa con `activeSkillsJson=[]`; no se deja vacío si `skillsVerified=true`.

## 4. Componentes y diferencias

Si ambos componentes están disponibles, se calculan error absoluto y porcentual para físico, elemental y total. Si faltan, el total se compara y el componente queda `component_unavailable`; no se inventa.

- Diferencia absoluta: `observado − predicho`.
- Diferencia porcentual: `(observado − predicho) / predicho × 100`; es `null` si la predicción es cero.
- Coincidencia: `match_within_tolerance`, `mismatch` o `prediction_zero`.
- Tolerancias por defecto: 1 punto de daño absoluto o 1% relativo; configurables con `--absolute-tolerance` y `--relative-tolerance`.

Una fila es inválida si faltan campos, los JSON no parsean, los daños son negativos/no finitos, los componentes no suman al total dentro de tolerancia, el hash de predicción no es SHA-256 o no existe la evidencia. Las filas inválidas se conservan en la salida con motivos; no se eliminan silenciosamente.

## 5. Salidas

- `OBSERVACIONES_VALIDADAS.csv`: una fila por observación con diferencias y estados.
- `RESUMEN_ERRORES.csv`: métricas globales.
- `ERROR_POR_COMPONENTE.csv`, `ERROR_POR_CARGA.csv`, `ERROR_POR_ARMA.csv`, `ERROR_POR_RECUBRIMIENTO.csv`: recuentos y errores agregados.
- `RESUMEN_INGESTA.json`: configuración, hashes, válidos/inválidos y estado general.

## 6. Decisión humana

El resultado de la ingesta es evidencia para una decisión, no una actualización automática. Toda hipótesis modificada debe registrarse con fecha, responsable, motivo, hash anterior/nuevo y consecuencia sobre la predeclaración. Si se ajustan parámetros, esos datos pasan a calibración y no pueden reutilizarse como validación independiente.
