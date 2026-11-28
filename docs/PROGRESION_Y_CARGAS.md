# Progresión completa y coherencia de cargas

**Estado:** requisito obligatorio de diseño e implementación. Los valores de balance siguen siendo propuestas; las reglas estructurales de esta página sí quedan fijadas.

## 1. Fuente y alcance real

La extracción contiene 736 filas en `arcos/arcos_niveles.csv`: una fila vacía de ID 0 y **735 registros reales** repartidos entre **107 ramas**. Cada rama cuenta con entre 3 y 15 niveles.

El trabajo de balance debe cubrir todos esos registros. El CSV de última mejora solo sirve para consultar el resultado final de cada rama; no representa por sí mismo la progresión y nunca será la única entrada para generar los cambios.

## 2. Cuarta carga sin cambio de tipo

La tercera carga define la especialidad del arco. Activar Load Up debe permitir usar una cuarta carga más alta, pero no cambiar la familia de flecha.

Regla por registro:

`carga4_tipo_nuevo = carga3_tipo`

Se conserva `carga4_nivel`. Ejemplos:

| Antes | Después |
|---|---|
| Rapid 4 → Spread 4 | Rapid 4 → Rapid 4 |
| Pierce 4 → Rapid 5 | Pierce 4 → Pierce 5 |
| Heavy 3 → Spread 4 | Heavy 3 → Heavy 4 |
| Spread 5 → Pierce 3 | Spread 5 → Spread 3 |

La cuarta carga no tiene que tener el mismo nivel numérico que la tercera; debe conservar el tipo. Load Up seguirá siendo una mejora de acceso/carga y no un cambio de identidad del arco.

Si un registro no tiene cuarta carga, se mantiene sin cuarta carga. No se rellenan huecos automáticamente.

### Evidencia del dataset

- 717 de los 735 registros reales tienen tercer y cuarto tipo definidos.
- 471 de esos 717 tienen tipo distinto en la cuarta carga.
- Los cambios afectan a 69 de las 107 ramas.
- 246 registros ya tienen el mismo tipo en tercera y cuarta carga.
- Los 18 registros restantes no definen una cuarta carga y pertenecen a cuatro ramas.

Además, la extracción muestra que el tipo de la tercera carga es estable dentro de cada rama; el tipo elemental también permanece estable. Por tanto, usar la tercera carga como identidad fija es coherente con los datos existentes.

## 3. Sincronización con el formato binario

En la exportación aparecen tanto campos descriptivos (`carga4_tipo`, `carga4_nivel`) como un campo codificado (`carga4_raw`). Cuando se cambie el tipo, el valor codificado debe regenerarse con el encoder de armas correcto.

No se permite:
- cambiar solo el texto/tipo de carga en el CSV;
- dejar el valor codificado representando el tipo antiguo;
- sobrescribir bytes reservados o desconocidos;
- crear una cuarta carga en los 18 registros donde no existe.

La correspondencia exacta entre las columnas exportadas y los bytes de `weapon10LevelData.w10d` debe confirmarse antes de producir el binario final.

## 4. Ajustes de estadísticas en todos los niveles

Cada cambio de raw, elemento, recubrimientos o patrón de carga debe propagarse a todos los niveles de la rama. La clasificación de una rama raw o elemental se puede decidir mirando su mejora final, pero la aplicación no se limita a ese registro final.

Reglas:

1. Los arcos raw se mantienen sin elemento y conservan su función durante toda su ruta.
2. Los arcos elementales ajustan raw/elemento en todos los niveles donde esos valores estén presentes.
3. Los valores de elemento que sean cero siguen siendo cero; no se crea elemento gratuito en etapas anteriores.
4. Los recubrimientos se revisan por nivel, no se activan solo en la mejora final.
5. Los tipos tercero y cuarto quedan iguales en todas las filas que definan cuarta carga.
6. Se conserva la progresión de nivel de cada carga, afinidad, slots, defensa y otros datos salvo cambios aprobados explícitamente.

## 5. Criterio de competencia durante el juego

No basta con que la mejora final de una rama sea atractiva. La primera pasada debe comprobar que existen rutas raw y elementales utilizables en las fases iniciales, intermedias y finales del progreso.

Se priorizará:
- que el cazador encuentre opciones elementales de diferentes elementos y tipos de flecha antes del endgame;
- que haya arcos raw para Rapid, Pierce, Spread y Heavy en los distintos tramos;
- que las mejoras intermedias no queden eclipsadas inmediatamente por otra rama obtenible mucho antes;
- que los recubrimientos útiles aparezcan en puntos razonables de progresión;
- que los cambios mantengan las identidades de disparo definidas en la tercera carga.

No se exige que todos los arcos sean igual de fuertes ni que cada combinación exista en cada punto del juego. Se exige que la variedad funcional no esté concentrada únicamente en el endgame.

## 6. Qué significa cerrar v0.1

v0.1 no puede considerarse completa hasta que:
- los 735 registros hayan sido considerados;
- el tipo de cuarta carga se haya alineado con la tercera en todos los registros que ya la definan;
- los valores binarios relacionados estén sincronizados con los datos descriptivos;
- haya cambios de estadísticas/recubrimientos a lo largo de la progresión, no solo en las mejoras finales;
- el changelog permita rastrear cada cambio por `id_arma` y `nivel`.

Las comprobaciones serán estructurales y acotadas; no se hará una simulación exhaustiva de DPS.
