# Plan de implementación

**Estado:** planificación; todavía no se ha modificado ningún recurso del juego.

## 1. Situación actual

El repositorio contiene la documentación del rediseño v0.3. El trabajo será sobre 735 registros reales de nivel en 107 ramas, con un inventario resumen de mejoras finales publicado en `reference/arcos_ultima_mejora.csv`.

## 2. Clasificación obligatoria

La clasificación depende del tipo de la tercera carga de la mejora final y del tipo de elemento:

1. **Elemental:** Rapid/Spread/Pierce + Fuego/Agua/Hielo/Trueno/Dragón. Raw ×0.70 y elemento según bandas; sin Power Coatings; Element Coatings según progresión.
2. **Físico Heavy:** Heavy. Raw ×1.00; si tenía elemento, valor testimonial 3; sin Element Coatings; Power Coatings.
3. **Raw puro:** elemento Ninguno. Raw y elemento sin cambio; Power Coatings.
4. **Blast:** tipo Explosión. Mantener separado del daño elemental normal; no aplicar factores elementales.

No se crea una categoría híbrida.

## 3. Estadísticas por nivel

Para cada rama elemental, leer el elemento de su mejora final y elegir el factor:
- 0–20: ×2.00
- 21–30: ×1.75
- 31–40: ×1.50
- >40: ×1.30

Aplicar raw ×0.70 y el mismo factor elemental en cada nivel. Redondear al entero más cercano (mitades hacia arriba) y mantener los demás campos intactos.

Para Heavy con elemento, fijar el valor testimonial en 3 en cada nivel donde el elemento exista; conservar tipo y raw. No modificar raw puro ni Blast en esta pasada.

## 4. Cargas

Para cada fila con cuarta carga:
- establecer `carga4_tipo = carga3_tipo`;
- conservar `carga4_nivel`;
- regenerar `carga4_raw` con el encoder confirmado.

Las filas sin cuarta carga continúan sin ella. No cambiar niveles 1–3.

## 5. Recubrimientos

- Elemental Rapid/Spread/Pierce: bloquear Power Lv. 1 y 2; mantener/habilitar Element Lv. 1 y 2 gradualmente, alineados con el progreso de la rama.
- Raw puro y Heavy: bloquear Element Lv. 1 y 2; habilitar Power Lv. 1 y 2 según progreso.
- Blast: mantener su recubrimiento Blast y opciones físicas específicas de la rama; sin Element Coatings.

Element Lv. 1 y 2 se ajustan a capacidad 50. No se modifican los multiplicadores de recubrimiento.

## 6. Power Shot y habilidades

El objetivo es aplicar ×1.10 relativo al coeficiente **solo elemental** del movimiento Power Shot/follow-up. Antes de editar se debe identificar si el dato de Recomp separa daño elemental de estados. Si el campo también afecta veneno/parálisis/sueño/agotamiento/Blast, no se modificará directamente.

Shot Up mantiene su multiplicador raw original y recibe ×1.05 elemental solo para Rapid/Spread/Pierce elemental correspondiente. Heavy Up no obtiene bono elemental. No se cambian los puntos de habilidad ni Attack Up.

## 7. Registro de cambios

Cada cambio debe quedar registrado por `id_arma` + `nivel`:
- raw original/nuevo;
- elemento original/nuevo;
- carga 3/4 antes/después y nivel de carga;
- recubrimientos antes/después;
- motivo y regla aplicada.

Conservar `registro_hex` y bytes desconocidos salvo que la estructura haya sido demostrada. Guardar archivos de entrada intactos.

## 8. Secuencia de trabajo

1. Mapear los campos CSV con `weapon10LevelData.w10d` y confirmar encoder.
2. Producir un parche de prueba de lectura/escritura para un registro.
3. Generar la tabla de cambios completa de 735 filas.
4. Aplicar las reglas de estadísticas y recubrimientos.
5. Localizar el parámetro del Power Shot y confirmar si elemento/estado comparten coeficiente.
6. Generar recursos modificados y documentación de cambios.

No se requiere simulación exhaustiva de DPS. Sí se necesita confirmar que los bytes que se cambian son los campos correctos y que el archivo resultante puede ser leído por Recomp.
