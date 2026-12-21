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

def _extraer_modelo_inferencia(modelo_cargado: object) -> object:
    if modelo_cargado is None:
        raise ValueError("El modelo cargado no puede ser None.")

    if isinstance(modelo_cargado, dict):
        for clave in ("modelo", "model", "estimator"):
            if clave in modelo_cargado and modelo_cargado[clave] is not None:
                return modelo_cargado[clave]
        raise ValueError("El diccionario del modelo no contiene una clave válida ('modelo' o 'model').")

    return modelo_cargado


def inferir_desde_modelo_cargado(
    modelo_cargado: object,
    *,
    pasos: int | None = None,
    X: pd.DataFrame | np.ndarray | None = None,
    serie_validacion: pd.Series | np.ndarray | list[float] | None = None,
    horizonte: int | None = None,
    columna_fecha: str = "fecha",
    frecuencia: str | None = None,
    ultima_fecha: pd.Timestamp | str | None = None,
) -> np.ndarray | dict[str, np.ndarray | pd.DataFrame]:
    """Tarea #101: conecta un modelo cargado (.pkl) al flujo de inferencia existente."""
    modelo = _extraer_modelo_inferencia(modelo_cargado)

    if serie_validacion is not None and horizonte is not None:
        return generar_predicciones_validacion_y_horizonte(
            modelo=modelo,
            serie_validacion=serie_validacion,
            horizonte=horizonte,
            columna_fecha=columna_fecha,
            frecuencia=frecuencia,
            ultima_fecha=ultima_fecha,
        )

    if pasos is not None and hasattr(modelo, "predecir"):
        pred = np.asarray(modelo.predecir(pasos), dtype=float)
    elif X is not None and hasattr(modelo, "predict"):
        pred = np.asarray(modelo.predict(X), dtype=float).reshape(-1)
    else:
        raise TypeError("El modelo cargado no es compatible con los parámetros de inferencia indicados.")

    if pred.size == 0 or not np.isfinite(pred).all():
        raise ValueError("Las predicciones deben ser no vacías y contener valores finitos.")
    return pred

def _extraer_serie_demanda(
    datos: pd.DataFrame | pd.Series | np.ndarray | list[float],
    nombre: str,
) -> np.ndarray:
    """Extrae y valida una serie numérica finita desde DataFrame, Serie, array o lista."""
    if isinstance(datos, pd.DataFrame):
        if "demanda" not in datos.columns:
            raise ValueError(f"El DataFrame de {nombre} debe contener la columna 'demanda'.")
        valores = np.asarray(datos["demanda"], dtype=float)
    else:
        valores = np.asarray(datos, dtype=float)

    if valores.size == 0 or not np.isfinite(valores).all():
        raise ValueError(f"La serie de {nombre} debe ser no vacía y tener valores finitos.")
    return valores


def entrenar_y_evaluar_en_test(
    serie_train: pd.DataFrame | pd.Series | np.ndarray | list[float],
    serie_test: pd.DataFrame | pd.Series | np.ndarray | list[float],
    *,
    metodo: str = "ultimo",
    ventana: int = 3,
    horizonte: int | None = None,
) -> dict[str, object]:
    """Tarea #102: entrena exclusivamente en train y calcula métricas sobre test."""
    from src.metricas import calcular_metricas

    valores_train = _extraer_serie_demanda(serie_train, "entrenamiento")
    valores_test = _extraer_serie_demanda(serie_test, "test")

    modelo = ModeloBaseSerie(metodo=metodo, ventana=ventana)
    modelo.entrenar(valores_train)

    pred_test = np.asarray(modelo.predecir(len(valores_test)), dtype=float)
    metricas_test = calcular_metricas(valores_test, pred_test)

    resultado: dict[str, object] = {
        "modelo": modelo,
        "predicciones_test": pred_test,
        "metricas": metricas_test,
    }

    if horizonte is not None:
        if horizonte < 1:
            raise ValueError("El horizonte debe ser mayor o igual a 1.")
        resultado["predicciones_horizonte"] = np.asarray(modelo.predecir(horizonte), dtype=float)

    return resultado
