# Protocolo de validación en MHGU Recomp — Iteración 05

Fecha: 2026-11-28.  
Estado: protocolo preparado; ninguna prueba se ha ejecutado. Este documento no confirma ninguna mecánica del juego ni autoriza cambios.

## 1. Reglas de ejecución

- No instalar ni modificar archivos del juego bajo las restricciones actuales.
- Usar primero una partida y build controladas con el juego sin modificar; registrar todas las habilidades y niveles activos.
- Mantener constante el arco, la mejora, la build, el monstruo, la zona, la distancia y la secuencia dentro de cada comparación.
- Separar daño físico, daño elemental y daño total cuando el juego permita observarlos. Si no lo permite, marcar la limitación; no estimar un componente como si fuera observado.
- Registrar cada impacto y cada liberación, no solo el total de la misión.
- Repetir cada medición y registrar variabilidad; no presentar una sola observación como prueba definitiva.
- Clasificar cada mecánica como `confirmada_por_juego`, `hipotesis_compatible_con_simulacion`, `contradicha_por_juego` o `pendiente_de_prueba`.
- No ajustar parámetros del modelo después de observar los resultados de una prueba prevista como validación. Si se ajustan, la ejecución pasa a ser calibración y requiere un split nuevo.
- Conservar registros anteriores; una repetición inválida se anota, no se borra.

La fase con un mod candidato queda fuera de este protocolo hasta recibir autorización. Si se autoriza más adelante, exigirá copia de seguridad, hashes antes/después, un solo cambio por ejecución y un plan de reversión comprobado.

### 1.1. Requisitos previos

| Requisito | Evidencia exigida |
|---|---|
| Versión y región | Versión exacta de MHGU, build de Recomp, plataforma y región |
| Estado del juego | Confirmar si está sin modificar; si no, identificar build y cambios |
| Progresión | Fabricabilidad, mejora, desbloqueo y disponibilidad del arco en esa versión |
| Identidad del arma | ID local, nombre, rama, `id_nivel` y nivel de mejora |
| Equivalencia de build | Los siete roles solicitados alcanzan exactamente su tier en ambas builds |
| Build | Piezas, joyas, amuleto y habilidades activas con niveles exactos |
| Objetivo | Monstruo, misión, rango, estado y debilidad elemental observada |
| Exposición | Hitzone o ruta anatómica prevista, distancia y proporción de impactos |
| Predicción sellada | Configuración, hash, predicción por ataque y banda objetivo antes de ejecutar |
| Instrumentación | Método para registrar impactos, fallos, rebotes, tiempo y recubrimiento |

Una pareja que no cumpla la equivalencia de build puede servir para medir mecánicas del arma por separado, pero no para atribuir a este la diferencia total frente a Raw.

## 2. Ficha de registro

Cada prueba debe completar estos campos:

| Campo | Valor requerido |
|---|---|
| Identificador de prueba | `R05-XX` |
| Fecha y versión de Recomp | Fecha, commit/build y plataforma |
| Arco | ID local, nombre, rama y nivel de mejora |
| Estadísticas | Raw, elemento, afinidad, ranuras y cargas |
| Build | Piezas, joyas, habilidades y niveles exactos |
| Monstruo y misión | ID/nombre, rango y estado |
| Zona y distancia | Hitzone, distancia y posición |
| Recubrimiento | Tipo, nivel, capacidad inicial y consumo observado |
| Ataque | Carga, tipo, nivel, Power Shot y número de impactos |
| Secuencia | Número de liberaciones y orden de ataques |
| Resultado esperado | Predicción del modelo v5 y fuente del dato |
| Resultado observado | Daño físico, elemental y total; tiempo y fallos |
| Diferencia | Absoluta y porcentual contra la predicción |
| Conclusión | Estado de confirmación y desviaciones |

## 3. Pruebas de fórmula y componentes

### R05-01 — Raw mostrado, Raw verdadero y distancia

- Comparar el mismo ataque a distancia crítica y fuera de ella.
- Registrar Raw mostrado, distancia, motion value supuesto y daño físico.
- Objetivo: determinar la relación entre Raw mostrado y Raw usado por el juego.
- No dar por válida una fórmula hasta explicar el redondeo y la distancia.

### R05-02 — Afinidad positiva y negativa

- Repetir una secuencia con afinidad positiva, negativa y cero.
- Registrar frecuencia de críticos y daño físico.
- Objetivo: aislar el efecto de afinidad sin cambiar build ni zona.

### R05-03 — Critical Boost y Critical Element

- Probar sin habilidades, con Critical Boost y con Critical Element por separado.
- Registrar daño físico crítico y daño elemental crítico.
- Objetivo: comprobar si Critical Element modifica el elemento, en qué orden y con qué truncamiento.
- Está prohibido aplicar al elemento un multiplicador crítico solo porque mejora el ajuste del simulador.

### R05-04 — Bandas elementales y truncamiento

- Usar arcos con elemento en ≤20, 21–30, 31–40 y >40.
- Mantener monstruo, zona y build equivalentes.
- Objetivo: verificar multiplicadores de banda, uso del elemento final de rama y orden de redondeo.

## 4. Pruebas de cargas y daño

### R05-05 — Tipos y niveles C1–C4

- Registrar tipo y nivel real de cada carga en cada arco de prueba.
- Medir daño e impactos de C1, C2, C3 y C4 sin Power Shot.
- Objetivo: sustituir motion values y niveles supuestos por evidencia observada.

### R05-06 — Retipificación de C4

- En arcos donde C3 y C4 difieran, medir ambos sin alterar el arma.
- Objetivo: determinar si C4 puede comportarse como el tipo de C3 conservando su nivel.
- La regla sigue siendo experimental hasta que esta prueba la confirme.

### R05-07 — Motion values e impactos

- Medir una secuencia fija por familia Rapid, Spread y Pierce.
- Registrar número de impactos, daño por impacto y daño total.
- Objetivo: calibrar motion values por tipo y nivel sin confundir impactos múltiples con un multiplicador global.

### R05-08 — Power Shot

- Identificar qué disparo activa Power Shot y si depende de la carga siguiente.
- Comparar con y sin Power Shot usando la misma build.
- Objetivo: validar el componente físico y cualquier componente elemental propuesto.

### R05-09 — Shot Up

- Probar niveles relevantes de Shot Up y habilidades afines.
- Objetivo: comprobar alcance físico/elemental y niveles exactos; no filtrar True Shot Up ni Valor al elemento sin evidencia.

## 5. Pruebas de recubrimientos

### R05-10 — Element Coating 1 y 2

- Medir daño con y sin Element Coating 1/2.
- Objetivo: obtener multiplicadores reales y comprobar compatibilidad con habilidades.

### R05-11 — Power Coating 1 y 2

- Medir daño físico con y sin Power Coating 1/2.
- Objetivo: mantenerlo como sistema independiente del elemento.

### R05-12 — Capacidad y consumo

- Registrar capacidad inicial, consumo por liberación o impacto y recubrimientos disponibles en misión.
- Objetivo: comprobar si el consumo es por liberación, impacto u otra unidad.

### R05-13 — Agotamiento

- Ejecutar una secuencia que agote el recubrimiento.
- Registrar daño antes, durante y después del agotamiento.
- Objetivo: validar la continuidad del arma y el daño medio modelado.

## 6. Pruebas de habilidades, hitzones y secuencias

### R05-14 — Habilidades físicas y elementales

- Probar Ataque+/Ataque elemental, Normal/salva+, Disparo certero, Maza y habilidades relevantes por separado.
- Objetivo: verificar niveles activos y separación real entre componentes.

### R05-15 — Hitzones y distribución de impactos

- Medir una ruta real de Rapid, Spread y Pierce contra zonas moderadas, claras, muy altas y neutrales/resistentes.
- Registrar impactos por zona, rebotes, fallos y cambios de posición.
- Objetivo: calcular exposición elemental ponderada y proporción de impactos favorables.
- No clasificar una ruta como muy favorable solo por una hitzone nominal.

## 7. Comparación final Raw frente a elemental

### 7.1. Condiciones

1. Elegir un arco Raw y uno elemental de la misma etapa real de progresión.
2. Confirmar fabricabilidad, mejora, desbloqueo y build equivalente antes de medir.
3. Elegir un objetivo favorable y otro neutral/resistente; registrar la debilidad real de cada hitzone.
4. Ejecutar la misma secuencia de 60 liberaciones por condición y repetición.
5. Registrar cada impacto individual, incluidos fallos, rebotes e impactos que no alcanzan la zona prevista.
6. Separar daño físico, elemental y total; registrar cadencia, stamina, tiempo y aperturas.
7. Comparar objetivo fijo y ruta anatómica por separado.
8. Ejecutar con y sin recubrimiento solo cuando R05-10 a R05-13 hayan establecido su funcionamiento.

### 7.2. Repeticiones

- Primero realizar tres secuencias piloto de 60 liberaciones por condición.
- Usar la varianza piloto para predeclarar el número final de secuencias independientes; no reducirlo después de ver el resultado.
- Cada secuencia final mantiene 60 liberaciones. Si una secuencia se invalida, se repite completa y se conserva el registro inválido.
- No mezclar resultados de builds, versiones, estados del monstruo o recubrimientos distintos.
- Las sensibilidades se ejecutan una variable a la vez; no se interpretan como efectos aditivos ni como diseño factorial.

### 7.3. Cálculo

Por condición y repetición calcular:

- Total físico, elemental y total.
- Ventaja porcentual frente a Raw: `(total elemental − total Raw) / total Raw × 100`.
- Contribución física: `(físico elemental − físico Raw) / total Raw × 100`.
- Contribución elemental: `(elemento elemental − elemento Raw) / total Raw × 100`.
- Proporción elemental: `elemento elemental / total elemental × 100`.
- Victorias, derrotas, media, mediana, p10, mínimo y máximo.
- Medianas por banda moderada, clara y muy alta.
- Impactos favorables, neutrales, resistentes, fallidos y fuera de ruta.
- Desviación contra la predicción sellada, en valor absoluto y porcentual.

No presentar DPS como equivalente al daño por 60 liberaciones. Si se mide DPS, registrar además tiempo real, stamina, cadencia, fallos y aperturas.

### 7.4. Validación no expuesta

I05 no dispone actualmente de un holdout favorable genuinamente inédito. Una validación futura debe seleccionar y sellar el objetivo antes de ajustar parámetros, no reutilizar el monstruo 67 como si fuera inédito.

## 8. Criterios de invalidación

Una repetición se marca `invalida` y se excluye del cálculo final cuando concurra al menos uno de estos motivos:

- Versión, región, build del juego o configuración del arco distintas de las registradas.
- Habilidades, joyas, amuleto o niveles activos distintos de la build declarada.
- Raw mostrado, elemento, afinidad, ranuras o cargas incompatibles con el arma declarada.
- Estado del monstruo, buffs, misión o número de jugadores no controlados.
- Secuencia, distancia o ruta diferente de la prevista sin registro de la desviación.
- Recubrimiento agotado o cambiado en un punto no previsto de la secuencia.
- Impactos, rebotes o fallos sin registro individual.
- Cambio de parámetros o del mod durante la ejecución.
- Datos faltantes que impidan reconstruir físico, elemento y total.
- Resultado atípico sin explicación reproducible; se conserva y se investiga, no se elimina silenciosamente.

Una repetición inválida no se sustituye por otra seleccionada por tener un resultado favorable.

## 9. Criterio de salida y autorización

Una mecánica solo puede marcarse como confirmada si:

- La prueba identifica arco, build, monstruo, zona y secuencia.
- Hay resultado observado reproducible en repeticiones independientes.
- La diferencia contra la hipótesis se explica o se documenta como conflicto.
- No depende de una única observación atípica.
- El resultado se registra sin sobrescribir pruebas anteriores.

Una configuración elemental no puede aprobarse mientras:

- Una mecánica usada siga pendiente o contradicha.
- La progresión o la receta/desbloqueo no estén verificadas para la versión.
- La build Raw y elemental no sean equivalentes.
- Existan pérdidas favorables no explicadas o un p10 negativo.
- Las medianas por banda se desvíen materialmente de sus objetivos sin justificación.
- Una media positiva oculte derrotas individuales.
- La validación dependa de parámetros ajustados con esos mismos resultados.

El balance definitivo sigue bloqueado hasta validar fórmula, cargas, recubrimientos, habilidades, hitzones y progresión real. La ejecución de este protocolo no implica por sí sola autorización para implementar el mod.
