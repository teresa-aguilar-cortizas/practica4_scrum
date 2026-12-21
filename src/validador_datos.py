from __future__ import annotations

import numpy as np
import pandas as pd


def _validar_x(X: object, nombre: str) -> pd.DataFrame:
    if not isinstance(X, pd.DataFrame):
        raise ValueError(f"{nombre} debe ser un DataFrame de pandas.")
    if X.empty:
        raise ValueError(f"{nombre} no puede estar vacío.")
    if X.isna().any().any():
        raise ValueError(f"{nombre} contiene valores nulos o NaN.")

    datos_numericos = X.select_dtypes(include=[np.number])
    if not datos_numericos.empty:
        valores = datos_numericos.to_numpy()
        if np.isinf(valores).any():
            raise ValueError(f"{nombre} contiene valores infinitos.")

    return X


def _validar_y(y: object, nombre: str) -> np.ndarray:
    if y is None:
        raise ValueError(f"{nombre} no puede ser None.")

    if isinstance(y, pd.DataFrame):
        raise ValueError(f"{nombre} debe ser una Serie de pandas o un array de numpy, no un DataFrame.")

    if isinstance(y, pd.Series):
        if y.empty:
            raise ValueError(f"{nombre} no puede estar vacío.")
        if y.isna().any():
            raise ValueError(f"{nombre} contiene valores nulos o NaN.")
        array = y.to_numpy()
    elif isinstance(y, np.ndarray):
        if y.size == 0:
            raise ValueError(f"{nombre} no puede estar vacío.")
        if y.ndim != 1:
            raise ValueError(f"{nombre} debe ser un vector unidimensional (1D).")
        array = y
    else:
        raise ValueError(f"{nombre} debe ser una Serie de pandas o un array de numpy.")

    if np.issubdtype(array.dtype, np.number):
        if np.isnan(array).any():
            raise ValueError(f"{nombre} contiene valores nulos o NaN.")
        if np.isinf(array).any():
            raise ValueError(f"{nombre} contiene valores infinitos.")

    return array


def validar_datos_entrenamiento(
    X_train: pd.DataFrame,
    X_test: pd.DataFrame,
    y_train: pd.Series | np.ndarray,
    y_test: pd.Series | np.ndarray,
) -> bool:
    """Valida coherencia, columnas, longitudes y limpieza de datos de entrenamiento y prueba."""
    x_train_df = _validar_x(X_train, "X_train")
    x_test_df = _validar_x(X_test, "X_test")

    y_train_arr = _validar_y(y_train, "y_train")
    y_test_arr = _validar_y(y_test, "y_test")

    if list(x_train_df.columns) != list(x_test_df.columns):
        raise ValueError("Las columnas de X_train y X_test no coinciden.")

    if len(x_train_df) != len(y_train_arr):
        raise ValueError("La longitud de X_train e y_train no coincide.")

    if len(x_test_df) != len(y_test_arr):
        raise ValueError("La longitud de X_test e y_test no coincide.")

    return True