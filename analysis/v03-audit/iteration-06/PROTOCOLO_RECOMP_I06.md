# Protocolo de validación en MHGU Recomp — Iteración 06

Fecha: 2026-11-28.
Estado: **procedimiento preparado; ninguna prueba ejecutada**. No confirma mecánicas ni autoriza cambios.

## 1. Objeto y límites

Este protocolo amplía `iteration-05/PROTOCOLO_RECOMP.md`. Su finalidad es medir el comportamiento del juego sin modificar Recomp, el juego ni las armas. No implementa el balance, no aprueba I05 y no cambia bandas, Raw, elemento, afinidad, motion values, cargas, C4, recubrimientos, habilidades ni hitzones.

No se ha ejecutado ninguna prueba desde este entorno. Todos los casos quedan en `not_tested`. Una predicción del simulador no es una observación de Recomp.

## 2. Preparación obligatoria

1. Registrar versión exacta de MHGU, build de Recomp, plataforma, región y que el juego está sin modificar.
2. Verificar en la herrería la identidad y disponibilidad del arco candidato; el ID canónico no prueba acceso en la partida del usuario.
3. Elegir una build controlada y registrar piezas, amuleto, joyas, habilidades activas y niveles. Una build vacía es legal, pero debe declararse como tal.
4. Fijar monstruo, estado, hitzone, distancia, carga, tipo, nivel, recubrimiento y secuencia.
5. Calcular y sellar la predicción antes de observar el resultado: modelo, configuración, hash y componentes.
6. Preparar captura de pantalla o vídeo y un método para contar impactos, críticos, rebotes y fallos.
7. No cambiar una variable entre la línea base y su tratamiento.

## 3. Registro y granularidad

`REGISTRO_OBSERVACIONES_RECOMP.csv` admite una fila por impacto, por grupo homogéneo de impactos o por secuencia. `impactCount` y `releasesRepresented` deben describir exactamente los daños observados y predichos de esa fila. No es necesario cientos de golpes: las pruebas de redondeo usan 20 impactos y las comparaciones de habilidades se repiten solo hasta observar suficientes críticos y no críticos.

Cada repetición conserva captura, versión, build, condiciones y daño por componente. Si el juego no permite separar físico y elemental, se registra el total y se marca el componente como no observable; no se estima como observado.

## 4. Batería preparada

| Mecánica | Casos preparados | Qué aíslan |
|---|---:|---|
| Raw, distancia, hitzone, afinidad, Critical Boost, redondeo | 10 | Factor físico, críticos y truncamiento |
| Elemento, conversión, hitzone, afinidad, Critical Element, Element Attack, redondeo | 11 | Componente elemental sin asumir bandas v0.3 |
| C1–C4 Rapid/Spread/Pierce y Heavy | 13 | Tipo, nivel, impactos, daño por impacto y total |
| Retipificación C4 | 2 | Si C4 adopta C3 conservando nivel C4 |
| Power Shot, Shot Up y Attack Up | 10 | Separación física/elemental |
| Recubrimientos | 9 | Compatibilidad, capacidad, consumo, agotamiento y componentes |

Los motion values incluidos en los casos son **supuestos del modelo**, no valores confirmados. Deben sustituirse por evidencia observada solo en una decisión futura registrada.

## 5. Pruebas físicas

- `I06-R01/R02`: mismo arco y ataque dentro/fuera de distancia crítica.
- `I06-R03/R04`: mismo arco y ataque contra dos hitzones físicas distintas.
- `I06-R05/R06/R07`: afinidad positiva, cero y negativa; normalizar por Raw mostrado y contar críticos.
- `I06-R08/R09`: mismos golpes con y sin Critical Boost; separar críticos de no críticos.
- `I06-R10`: impactos nominalmente idénticos para inferir redondeo y truncamiento.

No combinar distancia, afinidad y hitzone en una misma comparación causal.

## 6. Pruebas elementales

- `I06-E01–E04`: cubrir elemento mostrado ≤20, 21–30, 31–40 y >40. No asumir la conversión v0.3.
- `I06-E05/E06`: medir el componente elemental en dos hitzones; la diferencia física se registra, no se atribuye al elemento.
- `I06-E07/E08`: Critical Element con suficientes críticos elementales.
- `I06-E09/E10`: Element Attack frente a la misma build sin la habilidad.
- `I06-E11`: impactos idénticos para redondeo/truncamiento elemental.

Una banda v0.3 solo puede marcarse `hypothesis_supported` si varias repeticiones la respaldan. No se cambia durante I06.

## 7. Cargas y C4

Medir C1, C2, C3 y C4 en las tres familias y Heavy. Registrar tipo y nivel mostrados, número de impactos, daño de cada impacto y total. Para C4:

1. Medir C3 y C4 sin modificar el arma.
2. Comparar el tipo observado de C4 con su tipo almacenado y con C3.
3. Si C4 se comporta como C3, comprobar que conserva el nivel numérico de C4.
4. No aplicar `retypeC4` como mecánica confirmada hasta completar `I06-C4A/C4B`.

## 8. Habilidades y recubrimientos

Power Shot físico y elemental se prueban por separado. Shot Up, Critical Boost, Critical Element, Attack Up y Element Attack requieren builds que difieran solo en la habilidad investigada.

Para recubrimientos registrar compatibilidad, capacidad inicial, consumo por liberación e impacto, daño activo y primer impacto sin recubrimiento. Las capacidades 20 y multiplicadores ×1,35/×1,50 de I05 siguen siendo hipótesis.

## 9. Estados permitidos

| Estado | Uso |
|---|---|
| `confirmed_runtime` | Reproducido en Recomp con variables controladas y evidencia suficiente |
| `partially_confirmed` | Una parte queda demostrada y otra sigue sin resolver |
| `hypothesis_supported` | Compatible con observaciones, pero no prueba la mecánica completa |
| `hypothesis_rejected` | Contradice la hipótesis de forma reproducible |
| `inconclusive` | Faltan controles, componentes o repeticiones |
| `not_tested` | Solo existe procedimiento; no se ejecutó |

Nunca usar `confirmed_runtime` para una prueba preparada, una simulación o una única captura ambigua.

## 10. Criterio de salida

Una mecánica queda confirmada solo con identidad, build, versión, monstruo, zona, secuencia, repeticiones y evidencia registradas. El error del modelo se descompone por componente solo cuando físico y elemental son observables. Cualquier ajuste posterior exige una decisión explícita, una versión nueva del modelo y una validación nueva; el importador nunca modifica parámetros.
