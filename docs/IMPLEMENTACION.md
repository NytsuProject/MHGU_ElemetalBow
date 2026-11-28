# Plan de implementación

**Estado:** planificación; no se ha editado ningún recurso del juego.

## 1. Situación actual del repositorio

El repositorio estaba vacío. Se inició `main` con documentación:

- `README.md`: objetivo, alcance y enlaces.
- `docs/BASELINE_DATOS.md`: inventario de arcos, recubrimientos y hitzones.
- `docs/DISENO_BALANCE.md`: reglas y constantes propuestas para el primer rebalanceo.

No se ha subido ningún binario original del juego ni se ha creado todavía un parche instalable.

## 2. Archivos de referencia recibidos

El archivo `datos_juego.rar` contiene:

- `arcos/arcos.json`
- `arcos/arcos_base.csv`
- `arcos/arcos_niveles.csv`
- `arcos/original/weapon10BaseData.w10d`
- `arcos/original/weapon10LevelData.w10d`
- `arcos/original/weapon10MsgData_eng.gmd`
- `arcos/original/weaponCreateW10.wcd`
- `arcos/original/weaponProcessW10.wpd`
- `hitzonas/hitzonas.json`, los JSON por monstruo, CSV, esquema y manifiesto.

Los nombres de los campos de las exportaciones JSON/CSV son útiles como referencia, pero algunos campos de reserva y bytes crudos no tienen semántica documentada. No se modificarán por intuición.

## 3. Flujo técnico propuesto

### Paso A — fijar baseline

1. Conservar intacta la extracción de referencia.
2. Trabajar sobre los **735 registros reales** de `arcos_niveles.csv` (107 ramas; excluir únicamente el registro vacío ID 0).
3. Registrar SHA-256 de cada recurso original que se vaya a editar.
4. Mantener una tabla de cambios por `id_arma` y nivel con valores original y propuesto.
5. Mantener `registro_hex` y campos desconocidos sin cambios salvo que su función esté demostrada.

### Paso B — primera pasada de recursos

Primero se localizará cómo MHGU Recomp carga y reemplaza los datos de armas y objetos. Después se prepararán cambios puntuales para **cada nivel de cada rama**, no solo la mejora final:

- raw y elemento por nivel de cada rama;
- compatibilidad con Power Lv. 2 y Element Lv. 2;
- capacidad de Element Coating Lv. 1/Lv. 2;
- fijar `carga4_tipo = carga3_tipo` en todos los niveles que ya tengan cuarta carga, manteniendo `carga4_nivel` y actualizando su valor codificado con el encoder verificado.

No se tocarán las cadenas de nombres ni las tablas de hitzones en esta pasada.

### Paso C — fórmula elemental del arco

La sinergia `Shot Up → Element ×1.10` requiere encontrar el lugar exacto donde Recomp calcula o modifica el daño del arco. Antes de implementar:

1. identificar si el proyecto permite cambiar una tabla de datos o requiere un hook/código;
2. confirmar que el efecto se limita al componente elemental del arco;
3. evitar alterar la fórmula elemental de otras armas;
4. mantener separados Power Coating, Critical Distance y afinidad normal del daño elemental, salvo Critical Element.

Si no existe una ruta aislada y segura, se deja la fórmula intacta y se continúa con las estadísticas y recubrimientos.

### Paso D — armaduras y hitzones

- Armaduras: solicitar/extraer la tabla de skills y puntos de las piezas de artillero antes de tocar armaduras.
- Hitzones: resolver nombres anatómicos e índices de partes y verificar tablas secundarias antes de generar un parche.
- No introducir cambios globales de hitzones como atajo para mejorar al arco.

## 4. Regla de progreso y tipo de disparo

La tercera carga es la identidad de la rama. En la extracción, su tipo permanece constante a lo largo de las 107 ramas. El tipo de la cuarta carga difiere de la tercera en 471 de 717 registros que sí tienen cuarto disparo, repartidos en 69 ramas. La implementación debe eliminar ese cambio en todos los niveles. Los 18 registros donde no existe cuarta carga se dejan ausentes.

Cada ajuste de estadísticas se aplica a todos los niveles de la rama. Una revisión de v0.1 no puede estar cerrada si solo cambió la mejora final o si los niveles de entrada/intermedios de una rama elemental quedan sin una opción razonable. El CSV de última mejora se usa como resumen, nunca como fuente única de edición.

## 5. Tabla de cambios obligatoria

Cada modificación de arma deberá quedar registrada con:

| Campo | Contenido |
|---|---|
| `id_arma` | ID estable de la rama |
| `nivel` | Nivel de la rama |
| `nombre` | Nombre registrado en ese nivel |
| `raw_original` / `raw_nuevo` | Valores antes y después |
| `elemento_original` / `elemento_nuevo` | Valores antes y después |
| `recubrimientos_originales` / `recubrimientos_nuevos` | Disponibilidad antes y después |
| `motivo` | Raw specialist, elemental specialist, coverage, etc. |
| `versión` | Versión del mod donde se aplica |

Los datos desconocidos se conservan byte por byte. Los archivos de juego nunca se sobrescriben en el directorio de origen.

## 6. Versionado rápido

- `v0.1`: primera tanda de armas y recubrimientos.
- `v0.2`: sinergia elemental de habilidades de tipo de flecha, si hay una ruta técnica confirmada.
- `v0.3`: correcciones de cobertura por elemento/tipo de flecha.
- `v0.4`: habilidades/puntos de armaduras.
- `v0.5`: hitzones opcionales, solo después de resolver sus límites.

Los cambios deben ser pequeños y reversibles. No se exige una simulación exhaustiva. Sí se conservará una comprobación estructural básica de los archivos producidos y una comparación de los valores previstos para no publicar recursos corruptos.

## 7. Lo que no se hará en esta etapa

- No modificar los ejecutables de Recomp.
- No modificar archivos de armas sin identificar su estructura binaria y la ruta correcta de instalación.
- No subir recursos originales extraídos del juego.
- No afirmar que una combinación es meta ni que el balance está demostrado.
- No hacer una simulación completa de DPS ni una auditoría exhaustiva de todas las builds.
- No cambiar el daño de otras armas, ni aplicar buffs generales de hitzones.

## 8. Próximo hito

**Preparar el parche de datos v0.1** después de mapear los 735 registros de progresión al binario, confirmar la codificación de la cuarta carga y su sincronización con `carga3_tipo`, y confirmar dónde debe instalarse el recurso modificado en MHGU Recomp.
