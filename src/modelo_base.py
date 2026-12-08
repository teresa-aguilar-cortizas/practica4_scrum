import numpy as np
import pandas as pd


def generar_predicciones_validacion_y_horizonte(
    modelo,
    serie_validacion: pd.Series | np.ndarray | list[float],
    horizonte: int,
    columna_fecha: str = "fecha",
    frecuencia: str | None = None,
    ultima_fecha: pd.Timestamp | str | None = None,
) -> dict[str, np.ndarray | pd.DataFrame]:
    """Genera predicciones sobre validación y sobre un horizonte futuro."""
    if isinstance(serie_validacion, pd.DataFrame):
        if "demanda" not in serie_validacion.columns:
            raise ValueError("El DataFrame de validación debe contener la columna 'demanda'.")
        valores_val = np.asarray(serie_validacion["demanda"], dtype=float)
    else:
        valores_val = np.asarray(serie_validacion, dtype=float)

    if valores_val.size == 0 or not np.isfinite(valores_val).all():
        raise ValueError("La serie de validación debe ser no vacía y tener valores finitos.")

    if horizonte < 1:
        raise ValueError("El horizonte debe ser mayor o igual a 1.")

    pred_validacion = np.asarray(modelo.predecir(len(valores_val)), dtype=float)
    pred_horizonte = np.asarray(modelo.predecir(horizonte), dtype=float)

    resultado: dict[str, np.ndarray | pd.DataFrame] = {
        "validacion": pred_validacion,
        "horizonte": pred_horizonte,
    }

    if ultima_fecha is not None and frecuencia is not None:
        fechas_futuras = pd.date_range(
            start=pd.Timestamp(ultima_fecha),
            periods=horizonte + 1,
            freq=frecuencia,
        )[1:]
        resultado["horizonte_df"] = pd.DataFrame(
            {columna_fecha: fechas_futuras, "prediccion": pred_horizonte}
        )

    return resultado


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
    