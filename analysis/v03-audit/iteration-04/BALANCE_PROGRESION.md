# Balance por progresión — Iteración 04

Fecha: 2026-11-28.  
Estado: análisis de candidatos experimentales; no certifica fabricabilidad ni autoriza implementación.

## 1. Alcance y calidad de la comparación

Se reevaluaron las 29 parejas de builds de Iteración 03 con los paquetes v0.3, integral, E, F y G. Cada pareja usa armas dentro de la misma ventana proxy de rareza, armaduras y joyas filtradas por desbloqueo local, sin talismán y con igual gasto de ranuras.

| Etapa proxy | Rareza | Parejas disponibles | Perfiles sin pareja |
|---|---:|---:|---:|
| Bajo rango | 1–3 | 14/15 | Spread/Hielo |
| Alto rango | 4–6 | 5/15 | 10 perfiles |
| G regular | 7–10 | 6/15 | 9 perfiles |
| Desviante | 11 | 4/15 | 11 perfiles |

Las 29 parejas están marcadas `not_equivalent`. Veintitrés comparten solo 1 de 7 roles; las seis de G regular comparten 0, 2 o 3 roles. Igual gasto de ranuras no corrige diferencias de habilidades, nivel de habilidad, rareza exacta ni acceso a recetas.

La base local no contiene recetas ni desbloqueos completos de armas. Estas etapas son aproximaciones por rareza, no una línea temporal demostrada de misiones. Los perfiles sin pareja no se cuentan como victoria ni derrota.

## 2. Resultados en ruta anatómica

La ruta es un supuesto configurable de exposición, no una trayectoria medida. Cada fila resume víctorias, ventaja media y mínimo.

| Etapa | Paquete | Victorias | Media | Mínimo |
|---|---|---:|---:|---:|
| Bajo | Integral I03 | 13/14 | +34,7907% | +0,0000% |
| Bajo | E | 9/14 | +10,8906% | −15,9593% |
| Bajo | F | 12/14 | +22,4365% | −4,9236% |
| Bajo | G | 12/14 | +21,3536% | −12,7900% |
| Alto | Integral I03 | 5/5 | +17,6317% | +11,3024% |
| Alto | E | 4/5 | +8,9009% | −2,5838% |
| Alto | F | 5/5 | +17,9059% | +13,0988% |
| Alto | G | 5/5 | +19,8463% | +4,9478% |
| G regular | Integral I03 | 5/6 | +8,7794% | −7,4429% |
| G regular | E | 2/6 | −4,6033% | −16,9680% |
| G regular | F | 5/6 | +4,3032% | −8,5571% |
| G regular | G | 2/6 | +4,1862% | −12,7306% |
| Desviante | Integral I03 | 3/4 | +24,9549% | −3,2785% |
| Desviante | E | 2/4 | −0,8140% | −11,9020% |
| Desviante | F | 3/4 | +16,7573% | −3,4186% |
| Desviante | G | 3/4 | +6,7546% | −5,4310% |

Totales:

| Paquete | Ruta: victorias/media | Objetivo fijo: victorias/media |
|---|---:|---:|
| v0.3 | 7/29; −7,8234% | 6/29; −7,7545% |
| Integral I03 | 26/29; +25,0940% | 28/29; +25,1325% |
| E | 17/29; +5,7275% | 18/29; +6,1517% |
| F | 25/29; +17,1203% | 26/29; +17,0899% |
| G | 22/29; +15,5282% | 21/29; +16,5947% |

F es la mejor referencia de progresión por cobertura y magnitud. G no mejora a F en progresión: reduce el exceso de Pierce, pero pierde cobertura de Spread. E controla mejor la magnitud de Pierce, pero deja Rapid/Trueno y varias parejas Spread por debajo de Raw.

## 3. Diferencia respecto de las rutas históricas de Iteración 03

Iteración 04 corrigió el `defaultHitzoneId` de las rutas para que pertenezca al monstruo seleccionado. Iteración 03 reutilizaba la zona objetivo como fallback incluso cuando el monstruo de esa zona no era el monstruo evaluado. El escenario de objetivo fijo no cambia; la ruta sí.

| Integral I03 | Histórico | Runner corregido |
|---|---:|---:|
| Ruta objetivo B | 13/15; +60,36% | 13/15; +56,2762% |
| Bajo rango | 14/14; +38,91% | 13/14; +34,7907% |
| Alto rango | 5/5; +20,59% | 5/5; +17,6317% |
| G regular | 5/6; +11,76% | 5/6; +8,7794% |
| Desviante | 4/4; +27,99% | 3/4; +24,9549% |

Los valores históricos se conservan como evidencia de Iteración 03. Para decidir sobre E/F/G se usan los valores corregidos de Iteración 04. La caída no invalida el catálogo de 762 hitzones favorables, cuyas claves y daño elemental coinciden con Iteración 03.

## 4. Lectura por etapa

### Bajo rango

G divide el resultado por familia:

- Rapid: 5/5, +34,7134%. La mejora es amplia y puede superar el intervalo deseado en zonas muy altas.
- Spread: 2/4, −2,7863%. Spread/Agua −12,7900% y Spread/Trueno −4,7011%.
- Pierce: 5/5, +27,3058%. Sigue siendo elevado, aunque menor que F (+46,7512%).

F mantiene 12/14 y reduce Pierce, pero Spread/Agua sigue perdiendo −4,9236%. E hace perder a las cuatro parejas Spread. Una subida global de elemento no distingue estos casos.

### Alto rango

F y G ganan 5/5, con +17,9059% y +19,8463%. E gana 4/5 y +8,9009%. La muestra es pequeña y no representa a los diez perfiles sin pareja. G sitúa Pierce/Trueno en +4,9478%, por debajo del mínimo de +5%, mientras Rapid/Agua y Rapid/Hielo alcanzan +29,0419% y +34,7192%.

### G regular

Es la etapa más débil para Spread:

- F: 3/4 Spread, +0,9486%; pierde Spread/Hielo −8,5571%.
- G: 0/4 Spread, −6,9113%; pierde Fuego −9,3023%, Agua −0,7379%, Hielo −12,7306% y Dragón −4,8744%.
- E: 0/4 Spread, −12,4112%.

G mejora Rapid a 2/2 y +26,3811%, lo que confirma que el problema no es una falta global de potencia, sino una distribución incorrecta entre familias. F es preferible en esta etapa, pero todavía no cumple la regla de victoria individual.

### Desviante

G y F ganan 3/4. G deja Pierce/Trueno en −5,4310%; F lo deja en +5,3848%. Rapid/Trueno pasa de −3,4186% en F a +10,6856% en G. Pierce/Fuego e Hielo se reducen respecto del integral, pero la muestra solo cubre tres perfiles Pierce y un Rapid.

## 5. Pérdidas de G en ruta

| Etapa | Perfil | Objetivo | Banda | Resultado | Split |
|---|---|---|---|---:|---|
| Bajo | Spread/Agua | Glavenus, cola al rojo vivo | Clara | −12,7900% | Calibración |
| Bajo | Spread/Trueno | Seltas, cuerpo | Clara | −4,7011% | Calibración |
| G regular | Spread/Fuego | Khezu, cabeza | Clara | −9,3023% | Validación |
| G regular | Spread/Agua | Glavenus, cola al rojo vivo | Clara | −0,7379% | Calibración |
| G regular | Spread/Hielo | Rajang, cabeza | Muy alta | −12,7306% | Validación |
| G regular | Spread/Dragón | Rathian, cabeza | Clara | −4,8744% | Calibración |
| Desviante | Pierce/Trueno | Seltas, cuerpo | Clara | −5,4310% | Calibración |

Tres rutas están marcadas `ruta_no_favorable` para el elemento a pesar de que G gana: Bajo/Pierce/Fuego (+32,6490%), Bajo/Pierce/Agua (+55,5202%) y Desviante/Pierce/Fuego (+16,0017%). Corresponden a las filas 9613, 9615 y 9647 de `results/RESULTADOS_PAQUETES_EFG.csv`. No deben usarse como prueba de la regla favorable. La clasificación depende de los impactos de cada secuencia, no solo del objetivo nominal.

## 6. Armas seleccionadas y señales de rama

La tabla muestra Raw elemental, valor de elemento y tipos C3→C4. El arco Raw de referencia se indica con su Raw. Son armas seleccionadas por la pantalla previa, no necesariamente las óptimas de build.

| Etapa | Perfil | Arma elemental | Raw/elemento | C3→C4 | Raw de referencia |
|---|---|---|---:|---|---:|
| Bajo | Rapid/Fuego | Ashen Vainglory | 300/26 | Rapid4→Heavy5 | Tigrex Vibrissa 360 |
| Bajo | Rapid/Agua | Elysian Manna | 260/32 | Rapid5→Rapid5 | Tigrex Vibrissa 360 |
| Bajo | Rapid/Hielo | Fullpelt Bow | 260/32 | Rapid4→Spread4 | Tigrex Vibrissa 360 |
| Bajo | Rapid/Trueno | Ultrasonic | 270/33 | Rapid4→Spread4 | Tigrex Vibrissa 360 |
| Bajo | Rapid/Dragón | Hamal Bow | 360/30 | Rapid3→Heavy4 | Tigrex Vibrissa 360 |
| Bajo | Spread/Fuego | Great Kut-Ku Stave | 270/25 | Spread3→Pierce4 | Ethereal Ediacca 320 |
| Bajo | Spread/Agua | Kingpincer Warbow | 260/26 | Spread4→Spread4 | Sharpshooter 300 |
| Bajo | Spread/Trueno | Khezu Que C'est | 260/26 | Spread4→Rapid4 | Ethereal Ediacca 320 |
| Bajo | Spread/Dragón | Untergang | 260/22 | Spread3→Rapid4 | Sharpshooter 300 |
| Bajo | Pierce/Fuego | Rubescent Saule | 300/22 | Pierce4→Pierce4 | Avidya Bow 310 |
| Bajo | Pierce/Agua | Drothdymion | 300/24 | Pierce4→Pierce4 | Avidya Bow 310 |
| Bajo | Pierce/Hielo | Arko Du (W) | 240/33 | Pierce3→Rapid4 | Avidya Bow 310 |
| Bajo | Pierce/Trueno | Arko Du (Y) | 260/34 | Pierce4→Pierce4 | Avidya Bow 310 |
| Bajo | Pierce/Dragón | Fatalis Bow | 310/20 | Pierce4→Spread4 | Avidya Bow 310 |
| Alto | Rapid/Agua | Absolute Deviance | 330/18 | Rapid4→Spread4 | Fluctus 310 |
| Alto | Rapid/Hielo | Cobalt Wildfire | 300/25 | Rapid4→Spread4 | Fluctus 310 |
| Alto | Spread/Hielo | Amber Arc Valanga | 270/20 | Spread3→Pierce3 | Aged Bow 380 |
| Alto | Spread/Dragón | L'Innocence | 280/15 | Spread4→Rapid4 | Aged Bow 380 |
| Alto | Pierce/Trueno | Beastczar Thunderbow | 300/22 | Pierce4→Pierce4 | Ursa Major 340 |
| G regular | Rapid/Trueno | Orcus Sagittus | 320/21 | Rapid4→Pierce5 | Scylla Webdart 320 |
| G regular | Rapid/Dragón | Triumph and Testament | 300/35 | Rapid4→Rapid5 | Scylla Webdart 320 |
| G regular | Spread/Fuego | Hecate Moonsculptor | 260/32 | Spread4→Heavy5 | Devil's Counsel 330 |
| G regular | Spread/Agua | Heedful Elizabeth | 250/30 | Spread5→Pierce5 | Devil's Counsel 330 |
| G regular | Spread/Hielo | Ukanlos Worldreaver | 340/13 | Spread4→Spread5 | Devil's Counsel 330 |
| G regular | Spread/Dragón | Heavensfall | 250/26 | Spread5→Pierce3 | Devil's Counsel 330 |
| Desviante | Rapid/Trueno | Zilvolt Bow | 300/25 | Rapid4→Rapid4 | Grimclaw Roar 360 |
| Desviante | Pierce/Fuego | Firewaltz Bow | 270/31 | Pierce4→Pierce5 | Rustrazor Striker 350 |
| Desviante | Pierce/Hielo | Elderfrost Marksman | 320/20 | Pierce4→Heavy5 | Sunlight Gale 320 |
| Desviante | Pierce/Trueno | Thundercrash | 330/19 | Pierce4→Rapid4 | Rustrazor Striker 350 |

Señales que justifican una revisión de rama, no un cambio aprobado:

- Cuatro de los cinco Rapid de Bajo tienen Raw 260–300 frente a 360 en la referencia; Hamal Bow ya tiene Raw 360. Zilvolt Bow mantiene 300 frente a 360 en Desviante. El déficit físico parece una palanca más útil que otro aumento elemental global.
- Ukanlos Worldreaver combina Raw 340 con elemento 13 y afinidad −30; su problema no es falta de Raw.
- Hecate Moonsculptor y Heedful Elizabeth tienen déficit físico amplio, pero Spread ya está sobrepotenciado en el catálogo. Subir su Raw sin reducir otros bonos puede empeorar el exceso.
- Firewaltz Bow, Elderfrost Marksman y Thundercrash necesitan revisión por elemento, afinidad, secuencia o habilidades; sus resultados no autorizan una receta universal.

## 7. Mejoras intermedias y tipos de disparo

La base disponible no incluye la curva de mejoras de cada arma. Por tanto, no se puede identificar un nodo concreto que deba adelantar o retrasar potencia sin inventar datos. A nivel de etapa sí se puede afirmar:

1. Rapid necesita recuperar potencia antes en Bajo y G regular.
2. Spread necesita corrección en G regular antes de cualquier mejora global de etapa.
3. Pierce no debe recibir la subida global de F en Bajo, donde supera +46% de media.
4. Desviante necesita una revisión específica de Pierce/Trueno.

No se recomienda cambiar tipos de disparo todavía. El modelo ya retipifica C4 al tipo de C3 conservando su nivel; por eso el tipo almacenado de C4 no cambia el resultado mientras esa regla sea válida. Primero hay que validar la regla en Recomp. Si no fuera aplicable, los candidatos a revisar son Ashen Vainglory, Fullpelt Bow, Ultrasonic, Hecate Moonsculptor, Heedful Elizabeth, Elderfrost Marksman y Thundercrash, cuyos C3 y C4 difieren.

## 8. Conclusión

Ningún paquete garantiza la especialización elemental durante toda la progresión. F es la mejor base para cobertura; G reparte mejor Rapid, pero crea pérdidas de Spread en Bajo/G regular y de Pierce/Trueno en Desviante. La siguiente iteración debe usar deltas por etapa y familia, completar las parejas faltantes y verificar recetas/desbloqueos antes de aprobar números.
