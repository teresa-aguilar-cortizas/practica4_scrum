# Informe de resultados de pruebas (TG-104 / HU #48)

## 1. Resumen de ejecución
- **Rama verificada:** `test/TG-103-tests-modelo-metricas` (pendiente de consolidar con el cierre de la PR de TG-103).
- **Ejecución automatizada (`pytest`):** **55/55 pruebas superadas** en 1.78 s.
- **Aviso detectado:** 1 `UserWarning` de `pandas` en `src/selector_csv.py` durante el parseo de fechas con `pd.to_datetime` sin formato explícito (`test_ordenar_y_limpiar_serie_sin_filas_validas`).
- **Referencia:** casos definidos en `docs/plan_pruebas.md` (`PF01`–`PF25`).

## 2. Resultados de la batería automatizada (`pytest`)
| Suite | Estado | Qué verifica |
|---|---|---|
| `tests/test_metricas.py` | Superada | `MAE`, `RMSE`, `MAPE`, predicción perfecta, ceros y errores de entrada. |
| `tests/test_modelo_base.py` | Superada | `ModeloBaseSerie`, predicciones de validación/horizonte, inferencia desde modelo cargado y evaluación en test. |
| `tests/test_selector_csv.py` | Superada (1 warning) | Carga y limpieza de CSV, partición temporal sin fuga y flujo de entrenamiento/predicción con mocks. |
| `tests/test_validador_datos.py` | Superada | Columnas, longitudes, `NaN`, infinitos y `DataFrame` vacío. |
| `tests/test_validador_modelo.py` | Superada | `.pkl`/`.joblib`, inexistentes, extensión inválida, vacíos y corruptos. |

## 3. Seguimiento de pruebas funcionales (`PF01`–`PF25`)
| ID | Funcionalidad | Resultado obtenido / Evidencia | Estado |
|---|---|---|---|
| PF01 | Carga de CSV válido | Cubierto por `test_selector_csv.py`. Pendiente confirmar en GUI con el CSV de ejemplo (5 registros). | Parcial / No ejecutada en GUI |
| PF02 | Preprocesamiento y ordenación | Cubierto por `test_ordenar_y_limpiar_serie_ordena_y_elimina_nulos`. | Superada (automatizada) |
| PF03 | Partición train/test 80/20 | Cubierto por `test_particionar_serie_temporal_respeta_orden_y_sin_fuga`. | Superada (automatizada) |
| PF04 | Visualización histórica | Pendiente de verificar manualmente en la interfaz gráfica. | No ejecutada |
| PF05 | Entrenamiento | Cubierto por `test_modelo_base.py` y `test_selector_csv.py`. | Superada (automatizada) |
| PF06 | Predicción último valor | Cubierto por `test_modelo_base_ultimo_valor_y_metricas` y `test_entrenar_y_evaluar_en_test`. | Superada (automatizada) |
| PF07 | Métricas (`MAE`, `RMSE`, `MAPE`) | Cubierto por `test_metricas.py` y `test_entrenar_y_evaluar_en_test`. | Superada (automatizada) |
| PF08 | Visualización de información del modelo | Pendiente de verificar manualmente en la interfaz gráfica. | No ejecutada |
| PF09 | Visualización de predicciones | Pendiente de verificar manualmente en la interfaz gráfica. | No ejecutada |
| PF10 | Guardado de modelo | Pendiente de verificar manualmente en la interfaz gráfica. | No ejecutada |
| PF11 | Carga de modelo | `test_validador_modelo.py` valida el archivo; falta comprobación completa en GUI. | Parcial |
| PF12 | Reutilización de modelo | Cubierto a nivel de lógica en `test_inferir_desde_modelo_cargado_dict_y_predict`. | Superada (automatizada) |
| PF13 | Cancelación de selector | Cubierto para CSV en `test_cancelar_seleccion`; falta selector de modelos en GUI. | Parcial |
| PF14 | CSV vacío | Cubierto por `test_error_csv_vacio` y `test_leer_y_parsear_csv_vacio_lanza_error`. | Superada (automatizada) |
| PF15 | Columnas incorrectas | Cubierto por `test_error_csv_columnas_faltantes` y `test_leer_y_parsear_csv_sin_columnas_lanza_error`. | Superada (automatizada) |
| PF16 | Fechas inválidas | Cubierto por `test_error_csv_fechas_invalidas` (con `UserWarning` de `pandas`). | Superada (con warning) |
| PF17 | Demanda inválida | Pendiente de confirmar explícitamente en GUI con todos los valores no numéricos. | No ejecutada |
| PF18 | Datos insuficientes | Cubierto por `test_error_entrenamiento` en `test_selector_csv.py`. | Superada (automatizada) |
| PF19 | Solapamiento temporal | Cubierto por la validación temporal de `test_particionar_serie_temporal_respeta_orden_y_sin_fuga`. | Superada (automatizada) |
| PF20 | Entrenamiento sin datos | Cubierto por `test_entrenar_sin_csv`. | Superada (automatizada) |
| PF21 | Predicción sin modelo | Cubierto por `test_predecir_sin_modelo`. | Superada (automatizada) |
| PF22 | Modelo corrupto / vacío | Cubierto por `test_validar_archivo_modelo_corrupto` y `test_validar_archivo_modelo_vacio`. | Superada (automatizada) |
| PF23 | Formato de modelo incorrecto | Cubierto por `test_validar_archivo_modelo_extension_invalida`. | Superada (automatizada) |
| PF24 | Guardado sin modelo | Pendiente de verificar manualmente en la interfaz gráfica. | No ejecutada |
| PF25 | Predicciones inconsistentes | Cubierto por `test_datos_no_finitos` y `test_distinta_longitud` en `test_metricas.py`. | Superada (automatizada) |

## 4. Incidencias y correcciones
- **Warning:** `UserWarning` de `pandas` en `src/selector_csv.py:83` al llamar a `pd.to_datetime(df[columna_fecha], errors="coerce")` sin formato explícito. No bloquea la ejecución ni rompe los tests.
- **Fallos funcionales bloqueantes:** ninguno detectado en la batería automatizada; los casos marcados como `No ejecutada` o `Parcial` quedan pendientes de validación manual en GUI con el resto del equipo.
