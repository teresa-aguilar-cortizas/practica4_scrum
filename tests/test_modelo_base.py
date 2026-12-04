import numpy as np
import pytest

from src.metricas import calcular_metricas
from src.modelo_base import ModeloBaseSerie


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