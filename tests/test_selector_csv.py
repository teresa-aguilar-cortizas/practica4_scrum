from unittest.mock import MagicMock, Mock, patch
from src.selector_csv import SelectorCSV


def test_seleccionar_archivo():
    selector = Mock()

    with patch(
        "src.selector_csv.filedialog.askopenfilename", return_value="datos.csv"
    ):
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

    selector.resumen.config.assert_called_once_with(
        text="Filas: 2 | Columnas: 2"
    )

    assert selector.tabla.insert.call_count == 2
    assert selector.tabla.heading.call_count == 2


def test_error_carga_csv(tmp_path):
    selector = MagicMock()
    selector.tabla.get_children.return_value = []

    with patch("src.selector_csv.messagebox.showerror") as error:
        SelectorCSV.mostrar_csv(selector, tmp_path / "inexistente.csv")

    selector.resumen.config.assert_called_once_with(
        text="No se han podido cargar los datos"
    )

    error.assert_called_once()


def test_entrenar_modelo():
    selector = MagicMock()

    with patch("src.selector_csv.messagebox.showinfo") as aviso:
        SelectorCSV.entrenar_modelo(selector)

    aviso.assert_called_once_with(
        "Entrenamiento",
        "Pendiente de conectar con el módulo de modelos.",
    )


def test_predecir_modelo():
    selector = MagicMock()

    with patch("src.selector_csv.messagebox.showinfo") as aviso:
        SelectorCSV.predecir_modelo(selector)

    aviso.assert_called_once_with(
        "Predicción",
        "Pendiente de conectar con el módulo de modelos.",
    )
