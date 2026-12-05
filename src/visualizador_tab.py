import tkinter as tk
from tkinter import ttk


class VisualizadorTab(ttk.Frame):
    """Pestaña principal para la carga y visualización de demanda eléctrica."""

    def __init__(self, parent: ttk.Notebook) -> None:
        super().__init__(parent, padding=12)
        self._crear_widgets()

    def _crear_widgets(self) -> None:
        # Panel superior: controles de carga de fichero CSV
        frame_controles = ttk.LabelFrame(
            self,
            text="Carga de datos (CSV)",
            padding=10,
        )
        self.lbl_archivo = ttk.Label(
            frame_controles, text="Ningún archivo seleccionado"
        )
        self.lbl_archivo.pack(side=tk.LEFT, padx=(0, 10))

        # Panel intermedio: resumen de registros cargados
        frame_resumen = ttk.LabelFrame(
            self, text="Resumen de la serie temporal", padding=10
        )
        frame_resumen.pack(fill=tk.X, pady=(0, 10))

        self.lbl_resumen = ttk.Label(
            frame_resumen,
            text="Cargue un fichero CSV para ver el resumen de registros.",
        )
        self.lbl_resumen.pack(anchor=tk.W)

        # Panel inferior: área reservada para la gráfica (TG-36)
        self.frame_grafica = ttk.LabelFrame(
            self, text="Gráfica de demanda histórica", padding=10
        )
        self.frame_grafica.pack(fill=tk.BOTH, expand=True)

        self.lbl_placeholder_grafica = ttk.Label(
            self.frame_grafica,
            text="Área de visualización de la serie temporal",
        )
        self.lbl_placeholder_grafica.pack(expand=True)
