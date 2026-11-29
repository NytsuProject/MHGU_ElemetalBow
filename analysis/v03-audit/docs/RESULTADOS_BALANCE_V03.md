# Resultados corregidos del balance v0.3

## Cómo leer las cifras

Los resultados son daño esperado modelado, no lecturas de MHGU Recomp. Cada test compara la misma misión (×1,0), distancia física ×1,5, estado A y 60 liberaciones individuales; una secuencia consiste en disparo cargado C3 + Power Shot. El coating automático se optimiza dentro del modelo y se consume inicialmente a una unidad por liberación. No es DPS.

Escenario A apila todos los impactos en la zona de matchup seleccionada y es un techo. B recorre zonas anatómicas configurables de un monstruo, no trayectorias observadas. C promedia cinco matchups fijos (Khezu cabeza, Glavenus cabeza, Rajang cabeza, Seltas cuerpo, Rathian cabeza) y usa la misma zona para Raw y elemental; en cada uno los impactos recorren distintas partes por patrón. Los cinco no representan toda la lista de monstruos y las rutas no son mediciones.

## Resultados por perfil

En A, el porcentaje es elemental v0.3 frente a Raw v0.3 sobre 60 liberaciones; en B se mantiene el mismo criterio con impactos distribuidos. En C se muestra cuántos de cinco matchups gana el elemental y la media de su diferencia porcentual.

| Perfil | Elem. A original→v0.3 (60) | Raw A original→v0.3 (60) | A: Elem/Raw v0.3 | B: Elem/Raw v0.3 | C gana | C media |
|---|---|---|---|---|---|---|
| Rapid/Fuego | 10890→10030 | 12368→11747 | -14.62% | -14.34% | 0/5 | -40.25% |
| Rapid/Agua | 9922→8880 | 8388→8015 | +10.79% | +5.36% | 0/5 | -36.17% |
| Rapid/Hielo | 8720→8020 | 9198→8784 | -8.69% | -8.69% | 0/5 | -37.84% |
| Rapid/Trueno | 12780→10645 | 12368→11747 | -9.38% | -11.94% | 0/5 | -38.54% |
| Rapid/Dragon | 9450→10360 | 10802→10264 | +0.94% | -6.81% | 0/5 | -39.21% |
| Spread/Fuego | 8250→10800 | 9090→11760 | -8.16% | -2.22% | 0/5 | -39.01% |
| Spread/Agua | 8390→11090 | 6150→8010 | +38.45% | +23.83% | 1/5 | -30.02% |
| Spread/Hielo | 9009→8169 | 6780→8760 | -6.75% | -6.75% | 0/5 | -35.50% |
| Spread/Trueno | 12600→10800 | 7980→8910 | +21.21% | +13.94% | 2/5 | -20.04% |
| Spread/Dragon | 10160→10250 | 8010→10260 | -0.10% | +1.31% | 1/5 | -41.79% |
| Pierce/Fuego | 11325→10700 | 8850→8850 | +20.90% | +64.65% | 2/5 | -14.13% |
| Pierce/Agua | 8000→8500 | 6038→6038 | +40.79% | +59.27% | 1/5 | -13.85% |
| Pierce/Hielo | 9135→9400 | 6600→6600 | +42.42% | +42.68% | 2/5 | +2.04% |
| Pierce/Trueno | 10200→11610 | 8850→8850 | +31.19% | +28.28% | 2/5 | -16.20% |
| Pierce/Dragon | 9160→9500 | 7725→7725 | +22.98% | +30.35% | 2/5 | -24.05% |

### Porcentaje de victorias por patrón y elemento

Victoria = el daño v0.3 elemental supera estrictamente al Raw por 60 liberaciones en el mismo matchup. C agrega cinco matchups por perfil.

| Patrón | A techo | B distribuido | C generalista |
|---|---|---|---|
| Rapid | 2/5 (40%) | 1/5 (20%) | 0/25 (0%) |
| Spread | 2/5 (40%) | 3/5 (60%) | 4/25 (16%) |
| Pierce | 5/5 (100%) | 5/5 (100%) | 9/25 (36%) |

| Elemento | Victorias en C, 15 matchups |
|---|---|
| Fuego | 2/15 (13.3%) |
| Agua | 2/15 (13.3%) |
| Hielo | 2/15 (13.3%) |
| Trueno | 4/15 (26.7%) |
| Dragón | 3/15 (20.0%) |

### Separación del daño por secuencia en escenario A v0.3

Daño por secuencia cargada + Power Shot, con coating seleccionado por el modelo. La pareja usa la zona indicada en `sim_results_verified.json`; Raw comparte esa zona.

El daño total se redondea por resultado físico+elemental y por caso de crítico; puede no ser igual a sumar las expectativas mostradas de raw y elemento.

| Perfil | Elem. por secuencia (raw; elem.; total) | Raw por secuencia (raw; elem.; total) | Elem. 60 acciones (raw; elem.; total) | Coating E | Capacidad |
|---|---|---|---|---|---|
| Rapid/Fuego | 168.0; 219.6; 385.0 | 416.2; 0.0; 415.4 | 5040; 5100; 10030 | element2 | 20 usos |
| Rapid/Agua | 116.9; 235.2; 348.0 | 286.2; 0.0; 283.5 | 3508; 5488; 8880 | element2 | 20 usos |
| Rapid/Hielo | 102.6; 214.8; 314.0 | 312.2; 0.0; 310.6 | 3078; 5004; 8020 | element2 | 20 usos |
| Rapid/Trueno | 168.3; 245.0; 408.5 | 416.2; 0.0; 415.4 | 5049; 5698; 10645 | element2 | 20 usos |
| Rapid/Dragon | 147.0; 260.4; 404.0 | 364.2; 0.0; 363.2 | 4410; 6048; 10360 | element2 | 20 usos |
| Spread/Fuego | 153.6; 271.5; 420.0 | 395.2; 0.0; 392.0 | 4608; 6345; 10800 | element2 | 20 usos |
| Spread/Agua | 103.4; 348.2; 449.0 | 271.7; 0.0; 267.0 | 3102; 8102; 11090 | element2 | 20 usos |
| Spread/Hielo | 109.0; 216.0; 321.9 | 296.4; 0.0; 292.0 | 3270; 5040; 8169 | element2 | 20 usos |
| Spread/Trueno | 158.4; 264.2; 420.0 | 300.8; 0.0; 297.0 | 4752; 6178; 10800 | element2 | 20 usos |
| Spread/Dragon | 123.9; 287.0; 405.0 | 345.8; 0.0; 342.0 | 3717; 6685; 10250 | element2 | 20 usos |
| Pierce/Fuego | 144.0; 280.5; 420.0 | 300.0; 0.0; 295.0 | 4320; 6555; 10700 | element2 | 20 usos |
| Pierce/Agua | 99.0; 245.0; 340.0 | 206.2; 0.0; 201.2 | 2970; 5705; 8500 | element2 | 20 usos |
| Pierce/Hielo | 113.4; 264.0; 370.0 | 225.0; 0.0; 220.0 | 3402; 6150; 9400 | element2 | 20 usos |
| Pierce/Trueno | 139.4; 324.2; 459.0 | 300.0; 0.0; 295.0 | 4182; 7553; 11610 | element2 | 20 usos |
| Pierce/Dragon | 112.0; 269.5; 380.0 | 262.5; 0.0; 257.5 | 3360; 6265; 9500 | element2 | 20 usos |

## Coatings: antes y después de agotarse

El detalle por ataque en el JSON conserva daño con coating y sin coating. Escenario A usa el modelo base 1 unidad por liberación (Pow 50, Elem 20). La siguiente tabla compara tres hipótesis con selección de coating reevaluada: una unidad por liberación; una por secuencia de dos releases; y una por flecha/impacto. Esta última es una sensibilidad contable por impacto, no una mecánica confirmada.

| Perfil elemental | 1 por liberación | 1 por secuencia | 1 por impacto |
|---|---|---|---|
| Rapid/Fuego | 10030 (element2) | 10790 | 9456 |
| Rapid/Agua | 8880 (element2) | 9660 | 8291 |
| Rapid/Hielo | 8020 (element2) | 8720 | 7492 |
| Rapid/Trueno | 10645 (element2) | 11450 | 10037 |
| Rapid/Dragon | 10360 (element2) | 11240 | 9695 |
| Spread/Fuego | 10800 (element2) | 11700 | 10080 |
| Spread/Agua | 11090 (element2) | 12280 | 10138 |
| Spread/Hielo | 8169 (element2) | 8913 | 7574 |
| Spread/Trueno | 10800 (element2) | 11700 | 10080 |
| Spread/Dragon | 10250 (element2) | 11200 | 9490 |
| Pierce/Fuego | 10700 (element2) | 11650 | 9940 |
| Pierce/Agua | 8500 (element2) | 9350 | 7820 |
| Pierce/Hielo | 9400 (element2) | 10250 | 8720 |
| Pierce/Trueno | 11610 (element2) | 12690 | 10746 |
| Pierce/Dragon | 9500 (element2) | 10450 | 8740 |

## Hallazgos

- Con builds fabricables sin talismán e igual gasto de ranuras de joyas por pareja, 9/15 perfiles ganan a Raw en el techo A; en B las rutas configuradas pueden cambiar el resultado. El resultado no coincide con los 11/15 del informe preliminar porque cambiaron armas, fórmulas y build legal.
- En los cinco matchups generalistas, 0/5 perfiles tienen media positiva; las victorias individuales son escasas. El cálculo evidencia que el perfil elemental puede especializarse en debilidades favorables, pero pierde al enfrentar resistencias elementales o builds Raw con mayor paquete físico activo.
- Pierce es el bloque más fuerte en el techo A. Spread/Agua y Spread/Trueno también superan Raw allí. Rapid/Fuego, Rapid/Hielo, Rapid/Trueno, Spread/Fuego, Spread/Hielo y Spread/Dragón quedan por debajo en A; Rapid/Dragón está casi empatado (ver tabla, no redondear a un ganador universal).
- Cambiar C4 puede alterar mucho la forma de la secuencia incluso en arcos Raw; no se atribuye ese cambio a multiplicador elemental. Las cifras por secuencia y 60 liberaciones incluyen el agotamiento de recubrimientos según el supuesto activo.
- El escenario C es un set pequeño y deliberadamente mezclado: no modela resistencias por quest, status, daño de partes, break, movimiento, distancia variable ni trayectoria. El archivo JSON guarda por monster la comparación Raw/elemental con zona común.
- No se llama DPS a los acumulados; falta medir cadence/stamina dentro del juego.

## Raw/Heavy independiente

Raw/Heavy no tiene perfil elemental contraparte. En escenario A sus 60 liberaciones bajan de 7.810 a 7.730 (−1,02%) con la variante v0.3; en escenario B suben de 6.795 a 7.730 (+13,76%) por el cambio del patrón C4. En los matchups C, original→v0.3: Khezu 7.200→9.520 (+32,22%); Glavenus 4.875→5.945 (+21,95%); Rajang 6.860→7.140 (+4,08%); Seltas 8.955→8.325 (−7,04%); Rathian 7.455→8.325 (+11,67%). Se conserva como perfil físico independiente, no como una victoria elemental.

### Sensibilidad de coating en builds Raw

Las builds emparejadas reciben Power Coating solo si el arma o las habilidades activas lo habilitan. Cuando la build no puede usar un coating de daño, los tres supuestos dan el mismo total.

| Perfil | Coating v0.3 | 1 por liberación | 1 por secuencia | 1 por impacto |
|---|---|---:|---:|---:|
| Raw/Rapid | power2 | 11747 | 12462 | 9209 |
| Raw/Spread | ninguno | 11760 | 11760 | 11760 |
| Raw/Pierce | ninguno | 8850 | 8850 | 8850 |
| Raw/Heavy | power2 | 7730 | 8190 | 7730 |
