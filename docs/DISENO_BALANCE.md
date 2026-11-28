# Diseño de balance propuesto

**Versión de diseño:** 0.3  
**Estado:** reemplaza la clasificación híbrida anterior. Propuesta inicial; no está aplicada al juego.

## 1. Filosofía

No queremos arcos híbridos. Cada rama será raw o elemental según su tercera carga y tipo de elemento:

- Rapid/Spread/Pierce con Fuego/Agua/Hielo/Trueno/Dragón: especialistas elementales. Raw ×0.70 y elemento elevado por bandas. Solo Element Coatings.
- Cualquier arco Heavy: especialista físico. Raw sin reducción; si tenía elemento, se reduce a un valor testimonial de 3. Solo Power Coatings.
- Arcos con Ninguno: especialistas raw, se mantienen sus estadísticas. Solo Power Coatings.
- Explosión: categoría Blast separada, no entra en la fórmula de los cinco elementos normales.

La tercera carga define la identidad y la cuarta carga debe coincidir con ella conservando su nivel.

## 2. Datos que determinan la cobertura

La tercera carga define las cuatro familias: 37 Rapid, 30 Spread, 29 Pierce y 11 Heavy. Entre las 107 ramas, hay 50 ramas elementales Rapid/Spread/Pierce, cinco Heavy con elemento, 46 raw puros y seis Blast.

No vamos a inventar Heavy/Dragón porque Heavy no será un tipo elemental. Para variedad elemental, las prioridades son Pierce/Agua (una sola rama) y combinaciones poco pobladas de Rapid/Spread (como Rapid/Fuego o Spread/Hielo).

## 3. Estadísticas de armas

### 3.1 Especialistas elementales Rapid, Spread y Pierce

La rama se clasifica mirando la mejora final. Su raw se reduce ×0.70 en todos los niveles. El elemento se multiplica según el elemento final de la rama:

| Elemento final | Factor elemental |
|---|---:|
| ≤20 | ×2.00 |
| 21–30 | ×1.75 |
| 31–40 | ×1.50 |
| >40 | ×1.30 |

El mismo factor se aplica a todos los niveles para mantener una progresión coherente. Se redondean los campos de estadísticas al entero más cercano (mitades hacia arriba). Afinidad, defensa, slots y niveles de carga se conservan inicialmente.

La reducción del 30% pretende que una build raw no pueda utilizar el arco elemental casi como un arco físico y recibir elemento de regalo. El aumento elemental es intencionalmente mayor que la propuesta anterior.

### 3.2 Heavy físico

Todos los arcos cuya tercera carga sea Heavy conservan raw ×1.00. Los que tenían Fuego, Agua, Trueno o Dragón reducen su elemento a 3 (escala del archivo), como valor testimonial. Los que ya eran raw permanecen en elemento 0.

No recibirán Element Coatings ni bono elemental de Shot Up. Tendrán Power Coating Lv. 1 y Lv. 2 según su progreso.

### 3.3 Raw puro

Las ramas sin elemento conservan raw, afinidad, carga y elemento en 0. Se completa selectivamente Power Coating Lv. 2 en las ramas físicas que lo necesiten.

### 3.4 Blast

Las seis ramas Blast permanecen fuera de la clasificación elemental normal. No se sube Blast con los factores de Fuego/Agua/Hielo/Trueno/Dragón. Se conserva y se revisa aparte.

## 4. Recubrimientos

La distribución será excluyente:

| Familia | Power Lv. 1/2 | Element Lv. 1/2 |
|---|---|---|
| Elemental Rapid/Spread/Pierce | No | Sí |
| Raw puro | Sí | No |
| Heavy físico | Sí | No |
| Blast | Según rama | No |

Element Coating Lv. 1 y Lv. 2 pasan de 20 a 50 usos. Sus multiplicadores se conservan en ×1.35 y ×1.50. Power Coating mantiene capacidad 50 y multiplicadores ×1.35/×1.50.

Los recubrimientos de nivel 2 se desbloquean de acuerdo con el progreso de la rama; no se entregan indiscriminadamente desde la primera mejora.

## 5. Multiplicador elemental de Power Shot

No se cambian los multiplicadores elementales de carga de flechas normales: 0.70/0.85/1.00/1.125 para cargas 1–4.

La propuesta añade **×1.10 relativo al coeficiente elemental actual** del movimiento Power Shot/follow-up (剛射 y seguimientos), solo para el componente de daño elemental. No aumenta motion values raw, número de flechas, distancia crítica ni consumo de stamina.

En Valor hay coeficientes separados para sus Power Shots. Una referencia comunitaria de MHGU-Rebalanced-Mod documenta un par 1.0 + 1.3 y su propia modificación a 0.6 + 0.8. Si Recomp mantiene el par base 1.0 + 1.3, el ×1.10 relativo lo dejaría en 1.10 + 1.43. Es un ejemplo de cálculo, no un valor confirmado del binario local.

**Seguridad del cambio:** no modificar directamente un parámetro compartido de elemento y estados. El README de MHGU-Rebalanced-Mod aclara que su “ailment modifier” afecta tanto elemento como estados. El bono ×1.10 debe aislarse para daño elemental; no debe aumentar veneno, parálisis, sueño, agotamiento o Blast. Si la ruta técnica solo expone un multiplicador compartido, el bono no se aplica hasta poder separar el componente elemental.

## 6. Habilidades de armadura

Los multiplicadores raw de tipo de flecha se conservan; se añade un bono elemental pequeño cuando la habilidad coincide con una rama elemental:

| Habilidad | Efecto raw conservado | Nuevo efecto elemental |
|---|---:|---:|
| Normal/Rapid Up | ×1.10 | ×1.05 en arcos Rapid elementales |
| Pierce Up | ×1.10 | ×1.05 en arcos Pierce elementales |
| Pellet/Spread Up | ×1.30 | ×1.05 en arcos Spread elementales |
| Heavy Up | ×1.10 | Ninguno; Heavy es físico |

El bono ×1.05 no se aplica a los arcos Heavy, raw puros ni Blast. No se copia el ×1.30 raw de Spread al elemento.

Se mantienen los valores actuales de Element Atk Up, ataques elementales específicos, Critical Element, Attack Up, Focus y Load Up. No se redistribuyen los puntos de habilidad de las piezas de armadura en esta versión: el dataset no contiene una tabla editable de puntos por armadura.

## 7. Cuarta carga e identidad

Para todos los registros de cada rama que ya tengan cuarta carga:

`carga4_tipo = carga3_tipo`

Se conserva `carga4_nivel` y se actualiza el valor codificado mediante el encoder verificado. Los registros sin cuarta carga permanecen sin ella.

## 8. Progresión completa

Todas las modificaciones de raw, elemento, cuarta carga y recubrimientos deben cubrir los 735 registros reales de nivel. El factor raw/elemento de una rama se decide con su mejora final y se aplica a toda la rama.

La primera pasada debe mantener una ruta útil en progreso inicial, intermedio y final:
- Los elementos bajos de una rama temprana también se benefician del factor elemental.
- Los arcos raw no pierden raw para financiar elemento.
- Los niveles de coating superiores se habilitan gradualmente.
- El cuarto disparo no cambia de familia al obtener Load Up.

## 9. Límites

- No se modifican hitzones de monstruos.
- No se aumentan los motion values físicos base de las flechas.
- No se nerfea Attack Up para otras armas.
- No se aumentan los estados de forma accidental al subir el coeficiente elemental de Power Shot.
- Los números son una propuesta de diseño; no implican una simulación o balance validado.
