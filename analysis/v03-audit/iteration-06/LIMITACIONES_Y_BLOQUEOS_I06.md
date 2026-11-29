# Limitaciones y bloqueos — Iteración 06

## Bloqueos de evidencia

| Bloqueo | Estado | Consecuencia |
|---|---|---|
| Mecánicas Recomp | `not_tested` | No se puede atribuir error a física, elemento, cargas o recubrimientos |
| Versión/región de Recomp | Desconocida | Ningún resultado sería comparable entre ejecuciones |
| Builds equivalentes | 0/29 | Las comparaciones guardadas no aíslan el arco |
| Búsqueda de builds | No ejecutada en I06 | No se puede afirmar `no_equivalent_build_available` |
| Optimizador | Heurístico 300/4/16 | No se puede afirmar optimalidad |
| Talismán | I05 lo omite | Las builds prácticas están limitadas |
| Ranuras | `slotsDelta/slotsOverride` no reoptimizan | No son palanca válida durante I06 |
| Recetas MHGU | 0 verificadas | Fabricabilidad y progresión real son desconocidas |
| Rareza | Proxy de etapa | No equivale a desbloqueo o rango |
| Validación favorable | Solo prospectiva | No existe resultado independiente ejecutado |
| Componentes no observables | Posible en Recomp | El error por componente puede quedar `component_unavailable` |

## Límites de los datos

- Las 172 referencias Hyper pendientes no se promueven a MHGU.
- MHXX y Kiranico corroboran candidatos, no recetas MHGU verificadas.
- Los estados B/C tienen condiciones que deben reproducirse; no son zonas A equivalentes.
- Los motion values de las plantillas proceden del modelo y no son evidencia.
- Las 29 parejas de progresión no se reconstruyeron ni recalibraron.
- Los checkpoints y resultados I05 no se modificaron.

## Decisiones que siguen prohibidas

No implementar el mod, no aprobar I05, no cambiar bandas/estadísticas/motion values/cargas/C4/recubrimientos/habilidades/hitzones y no modificar juego o Recomp. No hacer commit, push, merge ni PR sin autorización.
