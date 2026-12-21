# Informe final de pruebas — HU #48 (TG-91)

## 1. Objetivo

El objetivo de este informe es recopilar y evaluar los resultados
de las pruebas realizadas sobre la aplicación y comprobar el
correcto funcionamiento de sus principales funcionalidades.

Para su elaboración se han utilizado los casos definidos en
`docs/plan_pruebas.md` y los resultados recogidos en
`docs/resultados_pruebas.md`.

## 2. Resultados de las pruebas automatizadas

Tras incorporar los últimos cambios de develop, se ha ejecutado
nuevamente la batería de pruebas mediante pytest, obteniendo
los siguientes resultados:

- Pruebas ejecutadas: 62.
- Pruebas superadas: 62.
- Pruebas fallidas: 0.
- Porcentaje de éxito: 100 %.
- Tiempo de ejecución: 1,83 segundos.
- Avisos detectados: 1.

## 3. Resultados de las pruebas funcionales

Se han realizado comprobaciones adicionales mediante la interfaz
gráfica, complementando las pruebas automatizadas del equipo.

Se ha comprobado satisfactoriamente la carga de archivos CSV,
la visualización de la demanda histórica, la generación de
predicciones, la consulta de información del modelo, la cancelación
de selectores y la detección de datos inválidos en el visualizador.

Las predicciones obtenidas con los datos de ejemplo coinciden
con los valores esperados.

El detalle de las pruebas iniciales se encuentra recogido en
`docs/resultados_pruebas.md`. Algunas comprobaciones relacionadas
con la integración gráfica de las predicciones y la gestión
de archivos de modelos quedan pendientes de validación completa.

## 4. Incidencias y correcciones

Durante la ejecución de las pruebas automatizadas no se han
detectado fallos que hayan requerido modificaciones en el código.

Se ha identificado un aviso de pandas (`UserWarning`) durante
la conversión de fechas mediante `pd.to_datetime`, debido a
la ausencia de un formato explícito.

Este aviso no impide la ejecución satisfactoria de las pruebas.

## 5. Conclusiones

Los resultados obtenidos son satisfactorios, habiéndose superado
el 100 % de las 62 pruebas automatizadas ejecutadas.

Las comprobaciones manuales adicionales permiten confirmar el
correcto funcionamiento de las funcionalidades verificadas.

La lógica interna del sistema presenta resultados satisfactorios
en los escenarios evaluados, aunque quedan algunas comprobaciones
de integración gráfica pendientes.