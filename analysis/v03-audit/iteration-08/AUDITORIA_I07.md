# Auditoría de I07 — Iteración 08

## Punto de partida

I08 parte de `iteration-07-simulacion-balance`, commit `d6af608761ac6840519d1d233ff2b9d5c35be037`, y trabaja en `iteration-08-correccion-hitzones`. I07 publicó 8.422 escenarios, 33.688 resultados, 80 monstruos, 15 perfiles y 10 celdas etapa × familia. Su cierre fue `NO_ACCEPTABLE_PACKAGE`; B fue el menor score, pero no superó los gates.

No se modifican I07, `main`, las bases SQLite, los CSV canónicos, los JSON de armas, las hitzones originales, MHGU Recomp ni el mod.

## Entradas congeladas verificadas

| Entrada | SHA-256 |
|---|---|
| Modelo v5 | `1ea1e9d145edb63830e9101d087588b679af278531808a7b788c1f11025b4d66` |
| Parámetros I05 | `83d1d40554ce967cdc8efa868e46f61ba433871da1c0eeddd7430aae7ec9f20c` |
| CSV de hitzones | `18a0d0edc5a91224688f92ea34fcca5eb88fa5d5afb570d26094979476f18ebc` |
| Base de armas | `533fc6dc97007f9a66f8099108c9c23630fedd979269b46fe4f5ffdfa6afd868` |
| Base de armadura/joyas | `522384fe5beeb3ee0142c3d691981373141935d9bf20a63a0122c2e7d6265dac` |
| Escenarios I07 | `2077768133bc043b09f84d5546af1f78c7b80faf1fff926c69a526c4fbbf75ca` |
| Resultados I07 | `1c11fc5c582d9f8482c8298c9ef688f19761f3b2300db9fcadfd0832a89cd721` |

Las configuraciones A/B/C se comparan con los JSON publicados y sus hashes; sus `modelConfig` son idénticos. Raw permanece protegido con `allowRawReferenceChanges=false`.

## Defecto metodológico confirmado

`i07_common.eligible_zones()` exigía `disparo >= 45`. Esa condición mezclaba elegibilidad elemental con daño físico. El modelo v4 usa `disparo` exclusivamente para el componente físico y la columna del elemento del arco para el componente elemental; una zona con Disparo bajo podía ser favorable elementalmente.

Recuento recalculado sobre los 80 monstruos publicados:

| Comprobación | Directiva | Recalculado | Coincide |
|---|---:|---:|---|
| Hitzones elegibles sin filtro | 538 | 538 | sí |
| Hitzones con Disparo ≥45 | 136 | 136 | sí |
| Hitzones excluidas por Disparo <45 | 402 | 402 | sí |
| Zonas de Disparo bajo con algún elemento ≥15 | 282 | 282 | sí |
| Monstruos con una zona favorable excluida | 74 | 74 | sí |
| Filas duplicadas de hitzone en el catálogo | 0 | 0 | sí |

Registros favorables excluidos por elemento: Fuego 124, Agua 92, Hielo 94, Trueno 142 y Dragón 83. Los conteos se superponen porque una zona puede ser débil a varios elementos.

## Población

El split I04/I05 contiene 92 IDs tras excluir 72 y 105. I07 solo publicó escenarios ejecutables para 80. I08 congela exactamente esos 80 y registra los 12 restantes como fuera de la población ejecutable publicada: 43, 51, 61, 69, 81, 85, 92, 93, 98, 117, 125, 130. No se incorporan monstruos nuevos.

## Alcance de la auditoría

La corrección es metodológica. No valida mecánicas, motion values, recetas, builds equivalentes fuera del runtime ni correspondencia exacta con MHGU Recomp. La partición validation I05 sigue siendo exploratoria y no independiente.
