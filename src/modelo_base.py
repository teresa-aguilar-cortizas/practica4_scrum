import numpy as np
import pandas as pd


class ModeloBaseSerie:
    """Modelo baseline sencillo entrenado sobre el tramo de entrenamiento."""

    def __init__(self, metodo: str = "ultimo", ventana: int = 3):
        if metodo not in {"ultimo", "media_movil"}:
            raise ValueError("El método debe ser 'ultimo' o 'media_movil'.")
        if ventana < 1:
            raise ValueError("La ventana debe ser mayor o igual a 1.")
        self.metodo = metodo
        self.ventana = ventana
        self.valor_prediccion: float | None = None

    def entrenar(self, serie_train: pd.Series | np.ndarray | list[float]) -> "ModeloBaseSerie":
        valores = np.asarray(serie_train, dtype=float)
        if valores.size == 0 or not np.isfinite(valores).all():
            raise ValueError("La serie de entrenamiento debe tener valores finitos y no estar vacía.")

        if self.metodo == "ultimo":
            self.valor_prediccion = float(valores[-1])
        else:
            tramo = valores[-self.ventana :]
            self.valor_prediccion = float(np.mean(tramo))
        return self

    def predecir(self, pasos: int) -> np.ndarray:
        if self.valor_prediccion is None:
            raise RuntimeError("El modelo debe entrenarse antes de predecir.")
        if pasos < 1:
            raise ValueError("El número de pasos a predecir debe ser mayor o igual a 1.")
        return np.full(pasos, self.valor_prediccion, dtype=float)