from __future__ import annotations

from pathlib import Path

import joblib


def validar_archivo_modelo(ruta: str | Path) -> bool:
    """Valida existencia, extensión (.pkl/.joblib) e integridad de un modelo guardado con joblib."""
    if not isinstance(ruta, (str, Path)):
        raise ValueError("La ruta del modelo debe ser un texto (str) o Path.")

    ruta_path = Path(ruta)

    if not ruta_path.exists() or not ruta_path.is_file():
        raise FileNotFoundError(f"No se encontró el archivo de modelo: {ruta_path}")

    if ruta_path.suffix.lower() not in {".pkl", ".joblib"}:
        raise ValueError(
            f"Formato no válido para el modelo '{ruta_path.name}'. Se esperaba '.pkl' o '.joblib'."
        )

    if ruta_path.stat().st_size == 0:
        raise ValueError(f"El archivo de modelo '{ruta_path.name}' está vacío.")

    try:
        contenido = joblib.load(ruta_path)
    except Exception as exc:
        raise ValueError(
            f"El archivo de modelo '{ruta_path.name}' está corrupto o no se puede cargar."
        ) from exc

    if contenido is None:
        raise ValueError(f"El archivo de modelo '{ruta_path.name}' contiene None.")

    if isinstance(contenido, dict) and "modelo" in contenido and contenido["modelo"] is None:
        raise ValueError(f"El paquete en '{ruta_path.name}' no tiene un modelo válido.")

    return True