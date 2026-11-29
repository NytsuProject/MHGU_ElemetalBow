# Validación pendiente en MHGU Recomp

Fecha: 2026-11-28.  
Estado: ninguna implementación definitiva está autorizada. Este documento enumera las comprobaciones necesarias antes de aprobar un paquete.

## 1. Fórmula de daño y componentes

Verificar en Recomp o con documentación técnica fiable:

- Relación entre Raw mostrado, Raw verdadero y multiplicador de distancia crítica.
- Orden de truncamiento entre Raw, motion value, recubrimiento, distancia, hitzone, afinidad y multiplicador de misión.
- Cálculo independiente del elemento y ausencia de bonificadores físicos sobre el elemento.
- Efecto de la afinidad y de Crítico elemental sobre el elemento.
- Bandas elementales ≤20, 21–30, 31–40 y >40, y si el multiplicador se aplica a toda la rama usando la mejora final.
- Redondeo de Raw y elemento tras los cambios experimentales.

El simulador usa una fórmula de componentes auditada, pero una coincidencia numérica con Iteración 03 no demuestra que la fórmula coincida con Recomp.

## 2. Cargas y tipos de disparo

Comprobar para C1, C2, C3 y C4:

- Tipo y nivel real de cada carga en las ramas seleccionadas.
- Motion values y número de impactos de Rapid, Spread y Pierce.
- Si C4 puede retipificarse al tipo de C3 conservando su nivel.
- Qué disparo utiliza exactamente Power Shot y si depende de la carga siguiente.
- Efecto de Carga+ sobre la carga máxima y sobre Power Shot.
- Coste de stamina, cadencia, animación, tiempo de recuperación y viabilidad de las secuencias.

Las sensibilidades C1–C4 del modelo son comparativas. No certifican que una secuencia pueda ejecutarse con la cadencia supuesta.

## 3. Habilidades

Verificar:

- Niveles reales activados por las builds de Iteración 02; una habilidad de nivel inferior no cuenta como objetivo cumplido.
- Separación entre Ataque+/Ataque elemental y entre habilidades físicas y elementales.
- Efecto de Normal/salva+, Disparo certero, Maza, Crítico elemental y Potenciador crítico.
- Shot Up elemental y Power Shot elemental son propuestas del proyecto, no mecánicas originales confirmadas.
- True Shot Up y Valor no deben filtrarse al elemento si Recomp no lo hace.
- Acceso a recubrimientos mediante habilidades y compatibilidad con los recubrimientos innatos del arma.

## 4. Recubrimientos

Es la validación de mayor prioridad porque las ablaciones muestran una dependencia elevada.

Comprobar:

- Capacidad real de Element Coating y Power Coating en Recomp.
- Consumo por liberación, por impacto o por otra unidad.
- Si el recubrimiento se agota y el arco continúa sin recubrimiento como supone el modelo.
- Multiplicadores reales de Element Coating 1/2 y Power Coating 1/2.
- Exclusividad entre familias de recubrimientos en arcos elementales.
- Si las habilidades de recubrimiento permiten usar Element Coating cuando se ha desactivado experimentalmente.
- Daño durante el recubrimiento y daño medio después de agotarlo.
- Número de recubrimientos disponibles por misión y coste de inventario.

No aprobar capacidad 20 o 50, ni ×1,35/×1,45/×1,50/×1,60, solo porque mejoren la simulación.

## 5. Hitzones y rutas

- Confirmar hitzones elementales y físicas del estado A de los monstruos usados.
- Medir trayectorias reales de Rapid, Spread y Pierce; las rutas del simulador son tokens anatómicos configurables.
- Registrar impactos que atraviesan varias zonas en Pierce.
- Medir proporción de impactos favorables, fallos, rebotes y cambios de posición.
- No usar una sola zona favorable como estimación de una cacería completa.

## 6. Builds y progresión

- Confirmar fabricabilidad de las armas y materiales de cada ventana de rareza.
- Confirmar desbloqueos de Gremio y Aldea para armaduras y joyas.
- Revalidar las builds optimizadas con las mecánicas de Recomp y con talismanes si se incorporan.
- Diferenciar igual gasto de ranuras, roles equivalentes y niveles exactos de habilidad.
- Completar las etapas sin pareja disponible sin convertirlas artificialmente en victorias o derrotas.

La base local no contiene una tabla completa de recetas/desbloqueos de armas. La progresión actual es una aproximación por rareza.

## 7. Protocolo de validación recomendado

1. Elegir un arco Raw y uno elemental de la misma ventana de rareza.
2. Registrar build, joyas, habilidades activas y niveles exactos.
3. Medir una secuencia fija de 60 liberaciones con y sin recubrimiento.
4. Repetir contra una zona moderada, clara y muy alta, y contra una zona neutral/resistente.
5. Separar daño físico, daño elemental y daño total cuando el juego permita observarlos.
6. Registrar consumo de recubrimiento, stamina, tiempo, fallos y trayectoria.
7. Repetir C1–C4 y Power Shot con la misma build.
8. Comparar los resultados con las predicciones del paquete candidato y registrar desviaciones.
9. No implementar el paquete hasta resolver las desviaciones materiales.

## 8. Criterio de aprobación

Un paquete solo podrá pasar a implementación si:

- La build elemental especializada gana en daño total contra debilidades reales moderadas, claras y muy altas.
- Rapid no queda sistemáticamente por debajo de Raw.
- Spread y Pierce no mantienen ventajas desproporcionadas.
- Raw conserva utilidad contra objetivos neutrales o resistentes.
- La ventaja aparece en Bajo, Alto, G regular y contenido especial disponible.
- Las mecánicas de recubrimiento, carga y habilidades usadas por el paquete están confirmadas.
- Las builds son fabricables y sus habilidades se interpretan correctamente.
