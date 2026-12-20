# Plan de pruebas funcionales

## 1. Objetivo

El objetivo de este plan de pruebas es verificar el correcto funcionamiento
del segundo incremento del sistema de previsión de demanda eléctrica,
comprobando tanto las funcionalidades desarrolladas en el primer sprint
como las incorporadas durante el segundo.

Se contemplan casos de prueba positivos, destinados a verificar el
comportamiento esperado ante entradas válidas, y negativos, destinados
a comprobar la gestión de errores ante situaciones incorrectas.

## 2. Funcionalidades que se van a probar

- Carga y lectura de archivos CSV.
- Validación de columnas y formatos de datos.
- Preprocesamiento y ordenación de series temporales.
- Partición de datos en entrenamiento y test.
- Entrenamiento de modelos predictivos.
- Generación de predicciones.
- Cálculo de métricas de evaluación.
- Visualización de la demanda histórica.
- Visualización de predicciones frente a observaciones reales.
- Visualización de la descripción y los hiperparámetros del modelo.
- Guardado de modelos predictivos.
- Carga y reutilización de modelos predictivos.
- Gestión de errores y avisos en la interfaz gráfica.

## 3. Datos de prueba

Para comprobar el funcionamiento básico de la aplicación se utilizará
un CSV de ejemplo con las siguientes observaciones:

```csv
fecha,demanda
2026-12-01,10
2026-12-02,20
2026-12-03,30
2026-12-04,40
2026-12-05,50
```

También se utilizarán variantes de este fichero con columnas ausentes,
fechas incorrectas, valores no numéricos, registros desordenados
y datos insuficientes.

## 4. Casos de prueba positivos

| ID | Funcionalidad | Procedimiento | Resultado esperado |
|---|---|---|---|
| PF01 | Carga de CSV | Seleccionar un CSV válido con las columnas fecha y demanda. | El archivo se carga correctamente y se muestran sus registros. |
| PF02 | Preprocesamiento | Cargar un CSV con registros válidos desordenados cronológicamente. | Los datos se ordenan correctamente antes de entrenar. |
| PF03 | Partición train/test | Dividir el CSV de ejemplo con una proporción 80/20. | Se obtienen cuatro registros de entrenamiento y uno de test, sin solapamiento temporal. |
| PF04 | Visualización histórica | Cargar un CSV válido en el visualizador de demanda. | Se representa la demanda eléctrica en función del tiempo. |
| PF05 | Entrenamiento | Cargar datos válidos y pulsar el botón de entrenamiento. | El modelo se entrena utilizando exclusivamente el conjunto train y se informa al usuario del resultado. |
| PF06 | Predicción | Entrenar el modelo de último valor con los cuatro primeros registros del CSV de ejemplo y solicitar dos pasos futuros. | Se generan dos predicciones de valor 40. |
| PF07 | Métricas | Evaluar el modelo de último valor sobre el registro de test del CSV de ejemplo. | Se obtiene MAE = 10, RMSE = 10 y MAPE = 20 %, si se muestran las tres métricas. |
| PF08 | Visualización de información | Consultar la información de un modelo entrenado. | Se muestran su descripción, hiperparámetros y métrica general de evaluación. |
| PF09 | Visualización de predicciones | Consultar la gráfica comparativa tras entrenar el modelo. | Se muestran las predicciones y las observaciones reales correctamente alineadas por paso temporal. |
| PF10 | Guardado de modelo | Guardar un modelo previamente entrenado en una ubicación válida. | Se genera un fichero de modelo válido. |
| PF11 | Carga de modelo | Seleccionar mediante la GUI un modelo guardado previamente. | El modelo se carga y se muestra un aviso de éxito. |
| PF12 | Reutilización de modelo | Cargar un modelo guardado y solicitar predicciones con los mismos parámetros. | El modelo genera resultados equivalentes a los obtenidos antes de guardarlo. |
| PF13 | Cancelación | Abrir el selector de archivos de modelos y cancelar la operación. | El diálogo se cierra sin errores ni modificaciones del modelo activo. |

## 5. Casos de prueba negativos

| ID | Funcionalidad | Procedimiento | Resultado esperado |
|---|---|---|---|
| PF14 | CSV vacío | Seleccionar un fichero CSV sin contenido. | Se muestra un aviso de error y se impide el entrenamiento. |
| PF15 | Columnas incorrectas | Cargar un CSV sin la columna demanda o sin la columna fecha. | Se detecta la ausencia de columnas obligatorias. |
| PF16 | Fechas inválidas | Cargar un CSV en el que todas las fechas sean inválidas. | Se rechazan los datos y se informa al usuario. |
| PF17 | Demanda inválida | Cargar un CSV cuyos valores de demanda sean todos no numéricos e intentar entrenar. | Se impide el entrenamiento y se muestra un error. |
| PF18 | Datos insuficientes | Intentar entrenar con un CSV que contiene un único registro válido. | Se informa de que no existen suficientes registros para realizar la partición. |
| PF19 | Solapamiento temporal | Intentar entrenar con datos que comparten una misma fecha en el límite entre train y test. | Se detecta la partición incorrecta y se impide el entrenamiento. |
| PF20 | Entrenamiento sin datos | Pulsar el botón de entrenamiento sin haber cargado un CSV. | Se muestra un aviso indicando que primero deben cargarse los datos. |
| PF21 | Predicción sin modelo | Solicitar una predicción sin haber entrenado ni cargado un modelo. | Se muestra un mensaje informativo y no se realiza la predicción. |
| PF22 | Modelo corrupto | Seleccionar un fichero de modelo de prueba dañado o vacío. | Se detecta el error de carga sin provocar el cierre de la aplicación. |
| PF23 | Formato de modelo incorrecto | Intentar cargar un archivo que no tenga el formato de modelo admitido. | Se rechaza el fichero y se informa del error. |
| PF24 | Guardado sin modelo | Intentar guardar un modelo sin haberlo entrenado ni cargado previamente. | La operación se impide mediante un aviso o un control deshabilitado. |
| PF25 | Predicciones inconsistentes | Simular predicciones con valores no finitos o una longitud incompatible con las observaciones reales. | Se detecta el error y se impide mostrar métricas incorrectas. |

## 6. Metodología de ejecución

Las pruebas funcionales se realizarán sobre el incremento integrado
del producto, utilizando la interfaz gráfica y, cuando sea necesario,
comprobaciones directas de la lógica interna.

Para cada caso se registrarán:

- Identificador de la prueba.
- Resultado esperado.
- Resultado obtenido.
- Estado: superada, fallida, bloqueada o no ejecutada.
- Incidencias detectadas.
- Correcciones realizadas.
- Resultado de la repetición de la prueba.

Las pruebas funcionales se complementarán con las pruebas automatizadas
desarrolladas mediante Pytest y su ejecución automática mediante
GitHub Actions.

## 7. Criterios de aceptación

Una prueba se considerará superada cuando el comportamiento observado
coincida con el resultado esperado.

Los fallos detectados se documentarán y se corregirán cuando sea posible.
Posteriormente, se repetirán las pruebas afectadas para comprobar que
las correcciones no introducen nuevos errores.

Los resultados definitivos se recogerán en el informe final de pruebas
correspondiente a la tarea TG-91.