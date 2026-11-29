# Materiales fuente del informe MHGU/MHXX — Beta 0.6.0 PREVIEW

Este ZIP se genera a partir de los archivos realmente versionados en la rama `iteration-08-correccion-hitzones` de `NytsuProject/MHGU_ElemetalBow`.

## Contenido
- Datos de arcos, niveles y ramas.
- Catálogo de habilidades y sus efectos.
- Datos de monstruos, partes e hitzones.
- Modelo de daño v4/v5 y parámetros relacionados.
- Documentación de progresión, reglas de balance, supuestos y resultados resumidos de I05/I07/I08.

El modelo v4 contiene la tabla estática `SHOT_MVS` y los coeficientes `CHARGE_RAW` / `CHARGE_ELEMENT` utilizados por ese modelo. Los documentos I07/I08 dejan claro qué partes se consideran supuestos y qué partes son datos locales.

## Referencias del informe que no están versionadas con esos nombres
El HTML del informe enumera estos cuatro archivos del paquete Beta 0.5.0:
- `README_BETA_0.5.0_PREVIEW.md`
- `tree_balance.csv`
- `changes.csv`
- `effective_charge_element_scaling.csv`

No están presentes en la rama consultada. Tampoco se encontraron como archivos independientes el informe técnico de multiplicadores ni la tabla comunitaria de MV/contactos. No se han creado sustitutos ficticios ni renombrado otros ficheros para simular que son los originales.

## Alcance
Este es un paquete de soporte y trazabilidad con los materiales disponibles en el repositorio. No es el paquete binario instalable de la Beta 0.6.0, no reconstruye los cuatro ficheros ausentes de la Beta 0.5.0 y no convierte la proyección teórica en una medición empírica de DPS.
