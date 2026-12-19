import os
import joblib


def guardar_modelo(modelo, ruta_archivo: str, metadatos: dict = None) -> str:
    """Guarda en disco el modelo entrenado junto con sus metadatos (HU #2)."""
    if modelo is None:
        raise ValueError("No hay ningún modelo entrenado para guardar.")

    if not ruta_archivo.endswith((".joblib", ".pkl")):
        ruta_archivo += ".joblib"

    directorio = os.path.dirname(ruta_archivo)
    if directorio and not os.path.exists(directorio):
        os.makedirs(directorio)

    paquete = {
        "modelo": modelo,
        "metadatos": metadatos or {},
    }
    joblib.dump(paquete, ruta_archivo)
    return ruta_archivo


def cargar_modelo(ruta_archivo: str) -> tuple:
    """Carga un modelo desde disco y devuelve (modelo, metadatos) (HU #2)."""
    if not ruta_archivo or not os.path.exists(ruta_archivo):
        raise FileNotFoundError(f"El archivo no existe: {ruta_archivo}")

    contenido = joblib.load(ruta_archivo)

    if isinstance(contenido, dict) and "modelo" in contenido:
        return contenido["modelo"], contenido.get("metadatos", {})
    return contenido, {}