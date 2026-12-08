import pytest

from src.metricas import (
    calcular_mae,
    calcular_rmse,
    calcular_mape,
    calcular_metricas,
)


def test_mae():
    reales = [100, 200, 300]
    predicciones = [110, 180, 330]

    assert calcular_mae(reales, predicciones) == pytest.approx(20)


def test_rmse():
    reales = [100, 200, 300]
    predicciones = [110, 180, 330]

    assert calcular_rmse(reales, predicciones) == pytest.approx(21.60247)


def test_mape():
    reales = [100, 200, 300]
    predicciones = [110, 180, 330]

    assert calcular_mape(reales, predicciones) == pytest.approx(10)


def test_prediccion_perfecta():
    valores = [100, 200, 300]

    assert calcular_metricas(valores, valores) == {
        "MAE": 0.0,
        "RMSE": 0.0,
        "MAPE": 0.0,
    }


def test_distinta_longitud():
    with pytest.raises(ValueError):
        calcular_mae([100, 200], [100])


def test_datos_vacios():
    with pytest.raises(ValueError):
        calcular_mae([], [])


def test_mape_con_ceros():
    assert calcular_mape([0, 100], [10, 110]) == pytest.approx(10)


def test_mape_todos_ceros():
    with pytest.raises(ValueError):
        calcular_mape([0, 0], [10, 20])


def test_datos_no_finitos():
    with pytest.raises(ValueError):
        calcular_rmse([100, float("nan")], [100, 200])
