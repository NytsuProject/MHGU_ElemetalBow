# Diseño de balance propuesto

**Versión de diseño:** 0.1  
**Estado:** propuesta inicial; ningún valor de esta página está aplicado al juego.

## 1. Filosofía

El arco debe ganar variedad y valor de build, no una ventaja absoluta sobre las demás armas.

- **Raw:** mucho daño físico, sin elemento gratuito. La build invierte en ataque, afinidad y el tipo de flecha.
- **Elemental:** raw deliberadamente menor, elemento superior y acceso útil a recubrimientos elementales. La build invierte en el elemento correcto y aprovecha los hitzones.
- **Híbrido:** solo como excepción con compromisos claros. No debe igualar el raw de un arco raw y además sumar un elemento competitivo.
- **Rapid, Pierce, Spread y Heavy:** todos deben tener opciones raw y elementales utilizables. No hace falta que rindan igual en todos los monstruos ni a todas las distancias.
- **Progresión:** revisar las ramas completas para que el arco elegido tenga sentido antes del endgame, no solo en su última mejora.

El objetivo no es que todos los arcos sean iguales. Es que haya elecciones reales y que la especialización sea visible en las estadísticas.

## 2. Qué hace actualmente cada parte del daño

Las referencias de arco para MHGen/MHGU separan el daño físico del elemental. Como modelo de trabajo:

- El **raw** incorpora raw verdadero, afinidad, habilidad del tipo de flecha, modificador de carga, distancia crítica, recubrimiento de poder, motion value y hitzone Shot.
- El **elemento** incorpora el elemento del arma, crítico elemental si está activo, modificador elemental de carga, recubrimiento elemental y número de impactos. No usa automáticamente el motion value físico ni la afinidad normal.

Los modificadores de carga publicados como referencia son:

| Carga | Raw | Elemento |
|---|---:|---:|
| 1 | ×0.40 | ×0.70 |
| 2 | ×1.00 | ×0.85 |
| 3 | ×1.50 | ×1.00 |
| 4 | ×1.70 | ×1.125 |

Los tipos tampoco tienen el mismo comportamiento: Rapid concentra impactos, Pierce atraviesa varias partes, Spread reparte varios impactos a corta distancia y Heavy concentra el daño físico en un impacto. Eso ya crea diferencias naturales en cuánto aprovechan el elemento.

**Decisión:** no multiplicar el elemento por todo el motion value físico. Eso confundiría dos componentes distintos y podría crear resultados extremos. Se reutilizará la identidad de la habilidad del tipo de flecha, con un multiplicador elemental controlado.

## 3. Reglas iniciales de la fórmula

### 3.1 Habilidad del tipo de flecha

Cuando el cazador tenga activa la habilidad correspondiente, el disparo recibirá un bono elemental nuevo y moderado:

| Habilidad existente | Tipo de flecha | Efecto raw actual que se conserva | Bono elemental nuevo propuesto |
|---|---|---:|---:|
| Normal/Rapid Up | Rapid | ×1.10 | ×1.05 |
| Pierce Up | Pierce | ×1.10 | ×1.05 |
| Pellet/Spread Up | Spread | ×1.30 | ×1.05 |
| Heavy Up | Heavy | ×1.10 | ×1.05 |

Los modificadores raw se conservan como están. La propuesta añade **×1.05 solo al componente elemental** cuando la habilidad coincide con el tipo del arco. No se copia el multiplicador raw completo al elemento: Spread ya recibe un ×1.30 raw, y trasladar ese ×1.30 al elemento podría volverlo dominante porque el daño elemental se calcula por impactos y no con el motion value raw.

La fórmula conocida separa el cálculo raw (que incluye Shot-Type Up) del elemental (que no lo incluye en MHGen/MHGU, según la guía técnica citada más abajo). El ×1.05 nuevo es una decisión del mod, no una mecánica vanilla. Se aplica igual a los cuatro tipos para no crear otra ventaja de familia.

Este es el cambio principal para que una armadura especializada en un tipo de flecha también aporte algo a una build elemental, sin quitarle el multiplicador raw a la build física.

### 3.2 Habilidades elementales y raw

- Mantener operativas las habilidades existentes de elemento general y de Fuego/Agua/Hielo/Trueno/Dragón.
- No aumentar globalmente Attack Up: debe seguir siendo una inversión de raw.
- Mantener Critical Element como la vía para que la afinidad mejore el daño elemental; la afinidad por sí sola no debe dar elemento crítico gratis.
- No modificar Focus ni Load Up en la primera pasada.

No se propone todavía cambiar el reparto de puntos de cada pieza de armadura: el dataset recibido no contiene las tablas de armaduras. En la primera pasada se conservan los puntos de skill de las piezas y se modifica el efecto que produce la habilidad al activarse. Además del ×1.05 elemental de Shot Up, se mantienen las habilidades Element Atk Up, Fire/Water/Thunder/Ice/Dragon Atk y Critical Element en sus efectos actuales. Attack Up no se debilita. Si el ajuste no basta, la siguiente perilla debe ser el efecto bow-only de Element Atk Up, no regalar más raw a las armas elementales.

## 4. Reglas iniciales para estadísticas de armas

La clasificación se hará por **rama completa**, usando el elemento de la última mejora como referencia. El multiplicador elegido para la rama se aplicará a sus niveles anteriores para conservar una progresión coherente.

### 4.1 Arcos sin elemento: especialistas raw

- Conservar elemento en 0.
- Conservar su identidad de raw; no recibir un elemento adicional.
- Favorecer el acceso a Power Coating Lv. 2 en representantes de los cuatro tipos de flecha.
- Mantener diferencias entre raw, afinidad, slots y cargas.

### 4.2 Arcos elementales: especialistas elementales

Primera regla de partida, sujeta a ajuste manual por arma:

| Elemento de la última mejora de la rama | Raw de la rama | Elemento de la rama |
|---|---:|---:|
| 18 o menos | ×0.92 | ×1.20 |
| 19–25 | ×0.92 | ×1.12 |
| 26 o más | ×0.92 | ×1.05 |

La regla busca tres cosas: reducir la ventaja raw de un arco elemental en una build física, levantar los valores elementales bajos y evitar inflar demasiado armas que ya tienen mucho elemento.

**Excepción de híbridos fuertes:** si la última mejora tiene raw de 320 o más y elemento de 20 o más, partir de ×0.88 de raw en vez de ×0.92. El elemento se conserva en su banda correspondiente. Es una regla para revisar casos como Hamal Bow, Beyond the Firmaments, Archbeast Avatar, Elderfrost Marksman y Orcus Sagittus; no afirma que todos estén desbalanceados.

### 4.3 Explosión

Las seis armas clasificadas como Explosión quedan fuera de las reglas de Fuego/Agua/Hielo/Trueno/Dragón. Explosión es un estado/efecto distinto y se revisará por separado para no tratar su valor como elemento normal.

### 4.4 Identidad de disparo fija: cuarta carga igual a tercera

La identidad de cada arco la define el tipo de la **tercera carga**. La cuarta carga no debe cambiar de familia de flecha al activar Load Up.

Regla obligatoria para todos los niveles de todas las ramas:

- Si existe `carga4_tipo`, establecer `carga4_tipo = carga3_tipo`.
- Conservar `carga4_nivel`: la cuarta carga puede seguir siendo una carga más potente, pero debe conservar el mismo tipo de flecha que la tercera.
- Sincronizar el campo codificado `carga4_raw` con el nuevo tipo y el nivel conservado, una vez confirmado el encoder binario. No se debe cambiar solo el campo descriptivo y dejar un valor binario antiguo.
- Si `carga4_tipo` no existe en el registro original, dejar la cuarta carga ausente. No inventar una cuarta carga donde el juego no la define.
- Aplicar esta regla desde el primer nivel de la rama, no solo en su mejora final.

Así, un arco Rapid sigue siendo Rapid con y sin Load Up; la habilidad mejora el acceso a una cuarta carga, no cambia la especialidad del arma.

### 4.5 Rebalanceo de toda la progresión

Los ajustes de raw, elemento, recubrimientos y patrón de cargas se aplican a **cada registro de nivel** de cada rama.

La clasificación raw/elemental de una rama se define por su mejora final, pero la modificación se propaga a todos sus niveles. Se conserva cualquier valor cero: una mejora temprana sin elemento no recibe elemento inventado. Cuando el elemento ya existe, se aplica el ajuste elemental definido para esa rama.

La primera pasada no se limitará a comparar las armas finales. También revisará las opciones tempranas e intermedias para que haya alternativas raw y elementales utilizables durante la progresión. La calidad de una rama no se decidirá únicamente por su valor final: se debe evitar que sus mejoras intermedias queden obsoletas frente a una rama disponible mucho antes.

La tabla completa de niveles es la fuente de trabajo; `reference/arcos_ultima_mejora.csv` es solo un resumen de las mejoras finales y no sirve como único archivo de edición.

## 5. Recubrimientos

Las referencias consultadas indican que Power Lv. 1 y Lv. 2 tienen capacidad 50, mientras que Element Lv. 1 y Lv. 2 tienen capacidad 20. La primera modificación global propuesta es:

- Element Coating Lv. 1: capacidad **20 → 50**.
- Element Coating Lv. 2: capacidad **20 → 50**.
- Mantener los multiplicadores actuales de Element Coating: Lv. 1 ×1.35 y Lv. 2 ×1.50.
- No cambiar los multiplicadores de Power Coating.
- Ampliar Element Coating Lv. 2 en arcos elementales elegidos de cada elemento y tipo de flecha.
- Ampliar Power Coating Lv. 2 en arcos raw elegidos de Rapid, Pierce, Spread y Heavy.
- Para especializar las armas, evitar que una misma rama tenga simultáneamente Element Lv. 2 y Power Lv. 2: el elemental recibe E2 y el raw recibe P2. Se puede conservar P1 en algunas ramas elementales como opción de emergencia, pero no P2.
- No habilitar Element Coating en arcos puramente raw.
- No dar automáticamente todos los recubrimientos de rango 2 a todas las armas: las opciones deben distinguir familias y progresión.

El inventario actual señala 20 arcos elementales sin Element Lv. 2 y 15 arcos raw sin Power Lv. 2. Esos dos grupos son el punto de partida para ampliar disponibilidad.

## 6. Variedad de tipos y elementos

La cobertura deseada a largo plazo es una matriz de **5 elementos × 4 tipos de flecha**, además de opciones raw para los cuatro tipos. No significa que cada combinación deba ser la mejor en cualquier enfrentamiento.

Prioridades de cobertura detectadas en el baseline:

- Crear una opción Heavy/Hielo, combinación que no existe en las mejoras finales actuales.
- Añadir alternativas Pierce/Agua, que actualmente cuenta con una sola rama.
- Mantener buenas rutas elementales para Rapid y Spread, que ya tienen una cobertura más amplia.
- No concentrar los arcos raw buenos únicamente en Rapid/Pierce; los cuatro tipos deben conservar opciones raw.
- Considerar la progresión completa, afinidad, slots y recubrimientos antes de elegir los representantes de cada combinación.

La identidad se define por la tercera carga. La cuarta carga no será una familia diferente: si existe, tendrá el mismo tipo que la tercera y podrá conservar su nivel de carga. Queremos variedad entre arcos, no cambios de especialidad dentro de un mismo arco al activar Load Up.


### Huecos prioritarios de cobertura detectados

El inventario por identidad de tercera carga sí registra Heavy/Trueno (Archbeast Avatar). No existe Heavy/Hielo y Pierce/Agua aparece una sola vez. La primera selección debe priorizar la creación de una ruta Heavy/Hielo y una segunda opción Pierce/Agua antes de aumentar estadísticas a familias que ya tienen varias opciones.

Como precedente de implementación, el mod comunitario [MHGU-Rebalanced-Mod](https://github.com/Potobc/MHGU-Rebalanced-Mod) también subió la capacidad de Element Coating de 20 a 50 y redistribuyó accesos a recubrimientos en arcos elementales. La propuesta de este repositorio toma ese cambio como referencia técnica, pero conserva sus propias reglas de especialización raw/elemento y su objetivo de evitar una ventaja global del arco.

## 7. Hitzones de monstruos

**No se modifican en la primera versión.**

La extracción cubre 137 monstruos, pero aún no resuelve los nombres anatómicos de las partes y no verifica la semántica de las tablas secundarias. Además, tocar hitzones puede mejorar el daño elemental de todas las armas, no solo del arco.

Una futura fase podrá considerar pequeños aumentos selectivos de hitzones elementales solo cuando:
1. las partes estén identificadas de forma fiable;
2. la tabla que se edite esté verificada;
3. el cambio no cree una ventaja general desproporcionada para todas las armas elementales.

No se aplicará un aumento global indiscriminado.

## 8. Límite de poder

Para evitar que el arco quede por encima del resto de armas:

- Los cambios de fórmula son exclusivos del componente elemental del arco.
- No se aumenta el raw base global de los arcos.
- Los arcos elementales pierden raw y los raw puros no reciben elemento.
- No se suben hitzones globales en la primera versión.
- Se conserva el modificador base de carga y el efecto actual de Power Coating.
- Los cambios se aplican por rama, en incrementos pequeños y reversibles.

## 9. Cómo se ajustará en la práctica

No se hará una batería de simulaciones ni una optimización exhaustiva. Se trabajará con versiones pequeñas:

1. **v0.1 — base jugable:** aplicar raw/elemento y recubrimientos a todos los niveles de las 107 ramas; fijar el tipo de la cuarta carga al de la tercera en cada registro que ya tenga cuarta carga.
2. **v0.2 — habilidad de tipo de flecha:** aplicar el ×1.10 elemental cuando esté activa la habilidad correspondiente, si la ruta técnica de Recomp permite modificar esa parte de la fórmula de forma aislada.
3. **v0.3 — cobertura:** corregir las combinaciones de elemento/tipo de flecha que sigan sin opción.
4. **v0.4 — armaduras:** revisar puntos de habilidad de piezas artillero cuando se disponga de sus tablas.
5. **v0.5 — hitzones opcionales:** solo con nombres de partes y tablas verificadas.

Los números de este documento son valores iniciales de diseño, no afirmaciones de balance demostrado. Cada ajuste posterior debe explicar qué arma o familia corrige y por qué.
