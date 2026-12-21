import numpy as np
import pandas as pd
import pytest

from src.metricas import calcular_metricas
from src.modelo_base import (
    ModeloBaseSerie,
    entrenar_y_evaluar_en_test,
    generar_predicciones_validacion_y_horizonte,
    inferir_desde_modelo_cargado,
)


def test_modelo_base_ultimo_valor_y_metricas():
    train = [100.0, 120.0, 150.0]
    val = np.array([150.0, 160.0])

    modelo = ModeloBaseSerie(metodo="ultimo").entrenar(train)
    pred = modelo.predecir(len(val))

    assert np.allclose(pred, [150.0, 150.0])
    metricas = calcular_metricas(val, pred)
    assert metricas["MAE"] == pytest.approx(5.0)


def test_modelo_base_media_movil():
    train = [10.0, 20.0, 30.0, 40.0]
    modelo = ModeloBaseSerie(metodo="media_movil", ventana=2).entrenar(train)
    pred = modelo.predecir(3)

    assert np.allclose(pred, [35.0, 35.0, 35.0])


def test_modelo_base_sin_entrenar_lanza_error():
    modelo = ModeloBaseSerie()
    with pytest.raises(RuntimeError):
        modelo.predecir(2)

def test_generar_predicciones_validacion_y_horizonte_con_dataframe():
    modelo = ModeloBaseSerie(metodo="ultimo").entrenar([200.0, 250.0])
    df_val = pd.DataFrame(
        {
            "fecha": ["2026-12-03", "2026-12-04", "2026-12-05"],
            "demanda": [240.0, 260.0, 270.0],
        }
    )

    salida = generar_predicciones_validacion_y_horizonte(
        modelo=modelo,
        serie_validacion=df_val,
        horizonte=2,
        frecuencia="D",
        ultima_fecha="2026-12-05",
    )

    assert len(salida["validacion"]) == 3
    assert np.allclose(salida["validacion"], [250.0, 250.0, 250.0])
    assert len(salida["horizonte"]) == 2
    assert np.allclose(salida["horizonte"], [250.0, 250.0])
    assert list(salida["horizonte_df"]["fecha"]) == [
        pd.Timestamp("2026-12-06"),
        pd.Timestamp("2026-12-07"),
    ]


def test_generar_predicciones_validacion_y_horizonte_entradas_invalidas():
    modelo = ModeloBaseSerie(metodo="ultimo").entrenar([100.0])

    with pytest.raises(ValueError):
        generar_predicciones_validacion_y_horizonte(modelo, [], horizonte=2)

    with pytest.raises(ValueError):
        generar_predicciones_validacion_y_horizonte(modelo, [100.0, 110.0], horizonte=0)


class _EstimadorPredictDummy:
    def predict(self, X):
        return np.full(len(X), 180.0, dtype=float)


def test_inferir_desde_modelo_cargado_dict_y_predict():
    modelo = ModeloBaseSerie(metodo="ultimo").entrenar([100.0, 120.0])
    paquete = {"modelo": modelo, "metadatos": {"version": 1}}

    assert np.allclose(inferir_desde_modelo_cargado(paquete, pasos=2), [120.0, 120.0])
    assert np.allclose(
        inferir_desde_modelo_cargado(_EstimadorPredictDummy(), X=np.zeros((2, 1))),
        [180.0, 180.0],
    )

    with pytest.raises(ValueError):
        inferir_desde_modelo_cargado(None, pasos=1)

    with pytest.raises(TypeError):
        inferir_desde_modelo_cargado(object())


def test_entrenar_y_evaluar_en_test():
    train = pd.DataFrame({"demanda": [100.0, 100.0]})
    test = pd.DataFrame({"demanda": [100.0, 110.0]})

    salida = entrenar_y_evaluar_en_test(train, test, metodo="ultimo", horizonte=2)

    assert np.allclose(salida["predicciones_test"], [100.0, 100.0])
    assert np.allclose(salida["predicciones_horizonte"], [100.0, 100.0])
    assert set(salida["metricas"].keys()) == {"MAE", "RMSE", "MAPE"}
    assert salida["metricas"]["MAE"] == pytest.approx(5.0)
