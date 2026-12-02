from unittest.mock import Mock, patch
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
