import joblib
import pytest

from src.modelos_io import cargar_modelo, guardar_modelo


def test_guardar_y_cargar_modelo_con_metadatos(tmp_path):
    modelo = {"tipo": "dummy_estimator", "coef": [1, 2, 3]}
    metadatos = {"version": "1.0", "metrica": 0.95}
    ruta = tmp_path / "subcarpeta" / "modelo.joblib"

    ruta_guardada = guardar_modelo(modelo, str(ruta), metadatos=metadatos)

    assert ruta_guardada == str(ruta)
    assert ruta.exists()

    modelo_cargado, metadatos_cargados = cargar_modelo(ruta_guardada)
    assert modelo_cargado == modelo
    assert metadatos_cargados == metadatos


def test_guardar_modelo_anade_extension_por_defecto(tmp_path):
    modelo = {"pesos": [0.5, -0.2]}
    ruta_sin_ext = tmp_path / "modelo_sin_ext"

    ruta_guardada = guardar_modelo(modelo, str(ruta_sin_ext))

    assert ruta_guardada == f"{ruta_sin_ext}.joblib"
    assert (tmp_path / "modelo_sin_ext.joblib").exists()

    modelo_cargado, metadatos_cargados = cargar_modelo(ruta_guardada)
    assert modelo_cargado == modelo
    assert metadatos_cargados == {}


def test_guardar_modelo_respeta_extension_pkl(tmp_path):
    modelo = {"ok": True}
    ruta = tmp_path / "modelo.pkl"

    ruta_guardada = guardar_modelo(modelo, str(ruta))

    assert ruta_guardada == str(ruta)
    assert ruta.exists()


def test_guardar_modelo_none_lanza_value_error(tmp_path):
    ruta = tmp_path / "modelo.joblib"

    with pytest.raises(ValueError, match="No hay ningún modelo"):
        guardar_modelo(None, str(ruta))


def test_cargar_modelo_inexistente_lanza_file_not_found(tmp_path):
    ruta_inexistente = tmp_path / "no_existe.joblib"

    with pytest.raises(FileNotFoundError, match="El archivo no existe"):
        cargar_modelo(str(ruta_inexistente))


def test_cargar_modelo_legacy_sin_paquete(tmp_path):
    modelo_plano = {"modelo_simple": 42}
    ruta = tmp_path / "legacy.joblib"
    joblib.dump(modelo_plano, ruta)

    modelo_cargado, metadatos_cargados = cargar_modelo(str(ruta))
    assert modelo_cargado == modelo_plano
    assert metadatos_cargados == {}


def test_cargar_modelo_corrupto_lanza_error(tmp_path):
    ruta_corrupta = tmp_path / "corrupto.joblib"
    ruta_corrupta.write_bytes(b"esto no es un archivo joblib valido")

    with pytest.raises(Exception):
        cargar_modelo(str(ruta_corrupta))