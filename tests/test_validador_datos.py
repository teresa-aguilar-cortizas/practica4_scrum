import numpy as np
import pandas as pd
import pytest

from src.validador_datos import validar_datos_entrenamiento


def _datos_validos():
    X_train = pd.DataFrame({"f1": [1.0, 2.0, 3.0], "f2": [4.0, 5.0, 6.0]})
    X_test = pd.DataFrame({"f1": [7.0, 8.0], "f2": [9.0, 10.0]})
    y_train = pd.Series([0, 1, 0])
    y_test = np.array([1, 0])
    return X_train, X_test, y_train, y_test


def test_validar_datos_entrenamiento_ok():
    X_train, X_test, y_train, y_test = _datos_validos()
    assert validar_datos_entrenamiento(X_train, X_test, y_train, y_test) is True


def test_validar_datos_columnas_distintas():
    X_train, X_test, y_train, y_test = _datos_validos()
    X_test = X_test.rename(columns={"f2": "otra"})

    with pytest.raises(ValueError, match="columnas"):
        validar_datos_entrenamiento(X_train, X_test, y_train, y_test)


def test_validar_datos_longitud_y_train_distinta():
    X_train, X_test, y_train, y_test = _datos_validos()
    y_train_corto = y_train.iloc[:-1]

    with pytest.raises(ValueError, match="y_train"):
        validar_datos_entrenamiento(X_train, X_test, y_train_corto, y_test)


def test_validar_datos_con_nan():
    X_train, X_test, y_train, y_test = _datos_validos()
    X_train.loc[0, "f1"] = np.nan

    with pytest.raises(ValueError, match="nulos|NaN"):
        validar_datos_entrenamiento(X_train, X_test, y_train, y_test)


def test_validar_datos_con_infinito():
    X_train, X_test, y_train, y_test = _datos_validos()
    X_test.loc[0, "f1"] = np.inf

    with pytest.raises(ValueError, match="infinitos"):
        validar_datos_entrenamiento(X_train, X_test, y_train, y_test)


def test_validar_datos_dataframe_vacio():
    X_train, X_test, y_train, y_test = _datos_validos()
    X_vacio = pd.DataFrame(columns=["f1", "f2"])

    with pytest.raises(ValueError, match="vacío"):
        validar_datos_entrenamiento(X_vacio, X_test, y_train, y_test)