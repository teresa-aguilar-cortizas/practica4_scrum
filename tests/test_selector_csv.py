from queue import Queue

import pandas as pd

from unittest.mock import MagicMock, Mock, patch
from src.selector_csv import SelectorCSV

import pytest
from src.selector_csv import leer_y_parsear_csv
from src.selector_csv import ordenar_y_limpiar_serie
from src.selector_csv import particionar_serie_temporal


def test_seleccionar_archivo():
    selector = Mock()

    with patch("src.selector_csv.filedialog.askopenfilename", return_value="datos.csv"):
        SelectorCSV.seleccionar_archivo(selector)

    selector.ruta_csv.set.assert_called_once_with("datos.csv")


def test_cancelar_seleccion():
    selector = Mock()

    with patch("src.selector_csv.filedialog.askopenfilename", return_value=""):
        SelectorCSV.seleccionar_archivo(selector)

    selector.ruta_csv.set.assert_not_called()


def test_mostrar_csv(tmp_path):
    archivo = tmp_path / "datos.csv"
    archivo.write_text(
        "fecha,demanda\n2026-12-01,25000\n2026-12-02,26000\n",
        encoding="utf-8",
    )

    selector = MagicMock()
    selector.tabla.get_children.return_value = []

    SelectorCSV.mostrar_csv(selector, archivo)

    selector.resumen.config.assert_called_once_with(text="Filas: 2 | Columnas: 2")

    assert selector.tabla.insert.call_count == 2
    assert selector.tabla.heading.call_count == 2


def test_error_carga_csv(tmp_path):
    selector = MagicMock()
    selector.tabla.get_children.return_value = []

    with patch("src.selector_csv.messagebox.showerror") as error:
        SelectorCSV.mostrar_csv(selector, tmp_path / "inexistente.csv")

    selector.resumen.config.assert_called_once_with(text="No se han podido cargar los datos")

    error.assert_called_once()


def test_error_csv_vacio(tmp_path):
    archivo = tmp_path / "vacio.csv"
    archivo.write_text("", encoding="utf-8")

    selector = MagicMock()
    selector.tabla.get_children.return_value = []

    with patch("src.selector_csv.messagebox.showerror") as error:
        SelectorCSV.mostrar_csv(selector, archivo)

    selector.resumen.config.assert_called_once_with(text="No se han podido cargar los datos")
    error.assert_called_once()


def test_error_csv_columnas_faltantes(tmp_path):
    archivo = tmp_path / "sin_demanda.csv"
    archivo.write_text("fecha\n2026-12-01\n", encoding="utf-8")

    selector = MagicMock()
    selector.tabla.get_children.return_value = []

    with patch("src.selector_csv.messagebox.showerror") as error:
        SelectorCSV.mostrar_csv(selector, archivo)

    selector.resumen.config.assert_called_once_with(text="No se han podido cargar los datos")
    error.assert_called_once()


def test_error_csv_fechas_invalidas(tmp_path):
    archivo = tmp_path / "fecha_mala.csv"
    archivo.write_text("fecha,demanda\nfecha_no_valida,25000\n", encoding="utf-8")

    selector = MagicMock()
    selector.tabla.get_children.return_value = []

    with patch("src.selector_csv.messagebox.showerror") as error:
        SelectorCSV.mostrar_csv(selector, archivo)

    selector.resumen.config.assert_called_once_with(text="No se han podido cargar los datos")
    error.assert_called_once()


def test_activar_estado_entrenamiento():
    selector = MagicMock()

    SelectorCSV.mostrar_estado_entrenamiento(selector, True)

    selector.estado_entrenamiento.config.assert_called_once_with(text="Entrenando modelo...")
    selector.barra_progreso.start.assert_called_once_with(15)


def test_desactivar_estado_entrenamiento():
    selector = MagicMock()

    SelectorCSV.mostrar_estado_entrenamiento(selector, False)

    selector.estado_entrenamiento.config.assert_called_once_with(text="Sin entrenamiento en curso")
    selector.barra_progreso.stop.assert_called_once()


def test_bloqueo_botones_entrenamiento():
    selector = MagicMock()

    for activo, estado in [(True, "disabled"), (False, "normal")]:
        SelectorCSV.mostrar_estado_entrenamiento(selector, activo)

        selector.boton_entrenar.config.assert_called_with(state=estado)
        selector.boton_predecir.config.assert_called_with(state=estado)
        selector.boton.config.assert_called_with(state=estado)


def test_leer_y_parsear_csv_valido(tmp_path):
    archivo = tmp_path / "demanda.csv"
    archivo.write_text(
        "fecha,demanda\n2026-12-02,26000\n2026-12-01,25000\n",
        encoding="utf-8",
    )

    df = leer_y_parsear_csv(archivo)

    assert list(df.columns) == ["fecha", "demanda"]
    assert len(df) == 2
    assert pd.api.types.is_datetime64_any_dtype(df["fecha"])
    assert pd.api.types.is_numeric_dtype(df["demanda"])
    assert df.loc[0, "demanda"] == 25000


def test_leer_y_parsear_csv_vacio_lanza_error(tmp_path):
    archivo = tmp_path / "vacio.csv"
    archivo.write_text("", encoding="utf-8")

    with pytest.raises(ValueError):
        leer_y_parsear_csv(archivo)


def test_leer_y_parsear_csv_sin_columnas_lanza_error(tmp_path):
    archivo = tmp_path / "sin_demanda.csv"
    archivo.write_text("fecha\n2026-12-01\n", encoding="utf-8")

    with pytest.raises(ValueError):
        leer_y_parsear_csv(archivo)


def test_ordenar_y_limpiar_serie_ordena_y_elimina_nulos():
    df_sucio = pd.DataFrame(
        {
            "fecha": ["2026-12-03", "2026-12-01", "fecha_mala", "2026-12-02"],
            "demanda": [300.0, 100.0, 150.0, None],
        }
    )

    limpio = ordenar_y_limpiar_serie(df_sucio)

    assert list(limpio["demanda"]) == [100.0, 300.0]
    assert list(limpio["fecha"]) == [
        pd.Timestamp("2026-12-01"),
        pd.Timestamp("2026-12-03"),
    ]
    assert list(limpio.index) == [0, 1]


def test_ordenar_y_limpiar_serie_sin_filas_validas():
    df_invalido = pd.DataFrame(
        {
            "fecha": ["mala_1", "mala_2"],
            "demanda": [None, None],
        }
    )

    with pytest.raises(ValueError):
        ordenar_y_limpiar_serie(df_invalido)


def test_particionar_serie_temporal_respeta_orden_y_sin_fuga():
    df_desordenado = pd.DataFrame(
        {
            "fecha": [
                "2026-12-05",
                "2026-12-01",
                "2026-12-04",
                "2026-12-02",
                "2026-12-03",
            ],
            "demanda": [500.0, 100.0, 400.0, 200.0, 300.0],
        }
    )

    train, val = particionar_serie_temporal(df_desordenado, proporcion_validacion=0.4)

    assert len(train) == 3
    assert len(val) == 2
    assert list(train["demanda"]) == [100.0, 200.0, 300.0]
    assert list(val["demanda"]) == [400.0, 500.0]
    assert train["fecha"].max() <= val["fecha"].min()
    assert list(train.index) == [0, 1, 2]
    assert list(val.index) == [0, 1]


@pytest.mark.parametrize("proporcion_invalida", [0.0, 1.0, -0.2, 1.5])
def test_particionar_serie_temporal_proporcion_invalida(proporcion_invalida):
    df = pd.DataFrame(
        {
            "fecha": ["2026-12-01", "2026-12-02", "2026-12-03"],
            "demanda": [100.0, 200.0, 300.0],
        }
    )

    with pytest.raises(ValueError):
        particionar_serie_temporal(df, proporcion_validacion=proporcion_invalida)


def test_particionar_serie_temporal_dataframe_vacio():
    df_vacio = pd.DataFrame(columns=["fecha", "demanda"])

    with pytest.raises(ValueError):
        particionar_serie_temporal(df_vacio)


def test_entrenar_sin_csv():
    selector = MagicMock()
    selector.datos = None

    with patch("src.selector_csv.messagebox.showwarning") as aviso:
        SelectorCSV.entrenar_modelo(selector)

    aviso.assert_called_once()
    selector.mostrar_estado_entrenamiento.assert_not_called()


def test_ejecutar_entrenamiento():
    selector = MagicMock()
    resultados = Queue()

    datos = pd.DataFrame(
        {
            "fecha": pd.date_range("2026-12-01", periods=5),
            "demanda": [10, 20, 30, 40, 50],
        }
    )

    SelectorCSV.ejecutar_entrenamiento(selector, datos, resultados)

    modelo, val, error = resultados.get_nowait()

    assert error is None
    assert modelo is not None
    assert len(val) == 1
    assert modelo.predecir(1)[0] == 40


def test_error_entrenamiento():
    selector = MagicMock()
    resultados = Queue()

    datos = pd.DataFrame(
        {
            "fecha": ["2026-12-01"],
            "demanda": [10],
        }
    )

    SelectorCSV.ejecutar_entrenamiento(selector, datos, resultados)

    modelo, val, error = resultados.get_nowait()

    assert modelo is None
    assert val is None
    assert isinstance(error, ValueError)


def test_comprobar_entrenamiento():
    selector = MagicMock()
    resultados = Queue()

    modelo = MagicMock()
    val = pd.DataFrame({"demanda": [50]})

    resultados.put((modelo, val, None))

    with patch("src.selector_csv.messagebox.showinfo") as aviso:
        SelectorCSV.comprobar_entrenamiento(selector, resultados)

    assert selector.modelo is modelo
    assert selector.datos_validacion is val
    selector.mostrar_estado_entrenamiento.assert_called_once_with(False)
    aviso.assert_called_once()


def test_predecir_sin_modelo():
    selector = MagicMock()
    selector.modelo = None

    with patch("src.selector_csv.messagebox.showwarning") as aviso:
        SelectorCSV.predecir_modelo(selector)

    aviso.assert_called_once()


def test_predecir_modelo():
    from src.modelo_base import ModeloBaseSerie

    selector = MagicMock()
    selector.modelo = ModeloBaseSerie()
    selector.modelo.entrenar([10, 20, 30])
    selector.datos_validacion = pd.DataFrame({"demanda": [40, 50]})

    with patch(
        "src.selector_csv.simpledialog.askinteger",
        return_value=2,
    ):
        with patch("src.selector_csv.messagebox.showinfo") as aviso:
            SelectorCSV.predecir_modelo(selector)

    aviso.assert_called_once_with(
        "Predicciones",
        "Paso 1: 30.00\nPaso 2: 30.00",
    )
