# Progresión completa y coherencia de cargas

**Estado:** requisito obligatorio de diseño e implementación.

## 1. Fuente y alcance

La extracción contiene 735 registros reales en `arcos/arcos_niveles.csv`, distribuidos en 107 ramas. Cada rama tiene entre 3 y 15 niveles. El inventario [arcos_ultima_mejora.csv](../reference/arcos_ultima_mejora.csv) es solo un resumen; no es la fuente de edición.

## 2. Identidad de arco

La tercera carga define la identidad de toda la rama y no cambia dentro de ella. La cuarta carga deberá tener el mismo tipo cuando exista:

`carga4_tipo_nuevo = carga3_tipo`

Se conserva el nivel numérico de la cuarta carga. No se sube automáticamente su nivel en esta fase; una subida de nivel sería una modificación adicional de poder.

Los 18 registros que no tienen cuarta carga continúan sin ella. Se debe sincronizar el campo `carga4_raw` usando el encoder correcto.

## 3. Nueva clasificación

- Rapid/Spread/Pierce con Fuego/Agua/Hielo/Trueno/Dragón: elemental especializado; raw ×0.70 y elemento por bandas de su mejora final. Solo recubrimientos Element.
- Heavy: físico; raw ×1.00 y cualquier elemento existente se reduce a valor testimonial 3. Solo recubrimientos Power.
- Ninguno: raw puro, estadísticas conservadas. Solo recubrimientos Power.
- Blast: categoría de estado separada; no usa factores elementales normales.

## 4. Aplicar a toda la progresión

Cada cambio se aplica a los registros de todos los niveles de la rama, no solo a la mejora final. El factor elemental se determina con la estadística elemental de la mejora final y se aplica a todos los niveles.

Se debe conservar:
- Afinidad, defensa y ranuras.
- Nivel de carga de cada flecha.
- Los campos y bytes reservados/no documentados.
- La progresión de desbloqueo de recubrimientos.

Se debe registrar por `id_arma` y `nivel` el antes/después de raw, elemento, cargas y recubrimientos.

## 5. Criterio de cierre

v0.3 no se considera completa hasta que:
- Se hayan procesado los 735 registros.
- Los tipos tercero/cuarto coincidan en todas las filas con cuarta carga.
- Los campos descriptivos y binarios estén sincronizados.
- No existan Power Coatings en ramas elementales ni Element Coatings en ramas físicas/Heavy.
- Los arcos Heavy tengan raw intacto y, cuando corresponda, elemento testimonial.
- La cobertura de progreso inicial, medio y final sea visible en el changelog.
