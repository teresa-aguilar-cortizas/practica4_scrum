import numpy as np


def validar_datos(reales, predicciones):
    """Comprueba que los datos sean válidos."""
    reales = np.asarray(reales, dtype=float)
    predicciones = np.asarray(predicciones, dtype=float)

    if reales.shape != predicciones.shape:
        raise ValueError("Los datos deben tener las mismas dimensiones")

    if reales.size == 0:
        raise ValueError("Los datos no pueden estar vacíos")

    if not np.isfinite(reales).all():
        raise ValueError("Los valores reales deben ser finitos")

    if not np.isfinite(predicciones).all():
        raise ValueError("Las predicciones deben ser finitas")

    return reales, predicciones


def calcular_mae(reales, predicciones):
    """Calcula el error absoluto medio."""
    reales, predicciones = validar_datos(reales, predicciones)
    return float(np.mean(np.abs(reales - predicciones)))


def calcular_rmse(reales, predicciones):
    """Calcula la raíz del error cuadrático medio."""
    reales, predicciones = validar_datos(reales, predicciones)
    return float(np.sqrt(np.mean((reales - predicciones) ** 2)))


def calcular_mape(reales, predicciones):
    """Calcula el error porcentual absoluto medio."""
    reales, predicciones = validar_datos(reales, predicciones)

    mascara = reales != 0

    if not np.any(mascara):
        raise ValueError("No se puede calcular MAPE con todos ceros")

    errores = np.abs(
        (reales[mascara] - predicciones[mascara]) / reales[mascara]
    )

    return float(np.mean(errores) * 100)


def calcular_metricas(reales, predicciones):
    """Devuelve las tres métricas de evaluación."""
    return {
        "MAE": calcular_mae(reales, predicciones),
        "RMSE": calcular_rmse(reales, predicciones),
        "MAPE": calcular_mape(reales, predicciones),
    }
