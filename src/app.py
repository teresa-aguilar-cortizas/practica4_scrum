import tkinter as tk
from tkinter import ttk

from src.visualizador_tab import VisualizadorTab
from src.selector_csv import SelectorCSV


class AplicacionPrevision(tk.Tk):
    """Ventana principal del Sistema de Previsión de Demanda y Renovable."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Sistema de Previsión de Demanda y Generación Renovable")
        self.geometry("960x640")
        self.minsize(800, 520)

        self._crear_interfaz()

    def _crear_interfaz(self) -> None:
        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        tab_visualizador = VisualizadorTab(notebook)
        notebook.add(tab_visualizador, text="Visualizador de demanda")

        tab_modelo = SelectorCSV(notebook)
        notebook.add(tab_modelo, text="Entrenamiento y predicción")
