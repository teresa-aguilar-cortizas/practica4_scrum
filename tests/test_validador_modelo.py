from pathlib import Path

import joblib
import pytest

from src.validador_modelo import validar_archivo_modelo


def test_validar_archivo_modelo_pkl_ok(tmp_path: Path):
    archivo = tmp_path / "modelo.pkl"
    joblib.dump({"modelo": {"tipo": "dummy_model"}, "metadatos": {}}, archivo)

    assert validar_archivo_modelo(archivo) is True


def test_validar_archivo_modelo_joblib_ok(tmp_path: Path):
    archivo = tmp_path / "modelo.joblib"
    joblib.dump({"modelo": {"tipo": "dummy_model"}, "metadatos": {}}, archivo)

    assert validar_archivo_modelo(archivo) is True


def test_validar_archivo_modelo_no_existe(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        validar_archivo_modelo(tmp_path / "inexistente.pkl")


def test_validar_archivo_modelo_extension_invalida(tmp_path: Path):
    archivo = tmp_path / "modelo.txt"
    archivo.write_text("no es un modelo", encoding="utf-8")

    with pytest.raises(ValueError):
        validar_archivo_modelo(archivo)


def test_validar_archivo_modelo_vacio(tmp_path: Path):
    archivo = tmp_path / "vacio.pkl"
    archivo.write_bytes(b"")

    with pytest.raises(ValueError):
        validar_archivo_modelo(archivo)


def test_validar_archivo_modelo_corrupto(tmp_path: Path):
    archivo = tmp_path / "corrupto.pkl"
    archivo.write_bytes(b"datos-corruptos")

    with pytest.raises(ValueError):
        validar_archivo_modelo(archivo)