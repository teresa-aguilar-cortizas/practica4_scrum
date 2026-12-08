import tkinter as tk
from pathlib import Path
from tkinter import ttk, filedialog, messagebox
from typing import Sequence

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from src.selector_csv import leer_y_parsear_csv


class VisualizadorTab(ttk.Frame):
    """Pestaña principal para la carga y visualización de demanda eléctrica."""

    def __init__(self, parent: ttk.Notebook) -> None:
        super().__init__(parent, padding=12)
        self.canvas_grafica: FigureCanvasTkAgg | None = None
        self._crear_widgets()

    def _crear_widgets(self) -> None:
        # Panel superior: controles de carga de fichero CSV
        frame_controles = ttk.LabelFrame(
            self,
            text="Carga de datos (CSV)",
            padding=10,
        )
        frame_controles.pack(fill=tk.X, pady=(0, 10))
        self.lbl_archivo = ttk.Label(
            frame_controles, text="Ningún archivo seleccionado"
        )
        self.lbl_archivo.pack(side=tk.LEFT, padx=(0, 10))

        # Nuevo botón para cargar CSV real y dibujar la serie temporal
        btn_cargar = ttk.Button(
            frame_controles,
            text="Cargar CSV y graficar",
            command=self._seleccionar_y_graficar,
        )
        btn_cargar.pack(side=tk.RIGHT)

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

    def _seleccionar_y_graficar(self) -> None:
        ruta = filedialog.askopenfilename(
            parent=self,
            title="Seleccionar archivo CSV de demanda",
            filetypes=[("Archivos CSV", "*.csv")],
        )
        if not ruta:
            return

        try:
            df = leer_y_parsear_csv(ruta)
            nombre = Path(ruta).name
            fecha_ini = df["fecha"].min().strftime("%Y-%m-%d %H:%M")
            fecha_fin = df["fecha"].max().strftime("%Y-%m-%d %H:%M")

            self.lbl_archivo.config(text=f"Archivo: {nombre}")
            resumen_txt = (
                f"Registros: {len(df)} | "
                f"Desde {fecha_ini} hasta {fecha_fin}"
            )
            self.lbl_resumen.config(text=resumen_txt)
            self.dibujar_grafica(df["fecha"], df["demanda"])
        except Exception as error:
            messagebox.showerror("Error al graficar CSV", str(error))

    def dibujar_grafica(
        self,
        fechas: Sequence,
        valores_demanda: Sequence[float],
    ) -> None:
        """Dibuja la curva de serie temporal de demanda en la interfaz."""
        if self.lbl_placeholder_grafica.winfo_exists():
            self.lbl_placeholder_grafica.destroy()

        if self.canvas_grafica is not None:
            self.canvas_grafica.get_tk_widget().destroy()

        figura = Figure(figsize=(8, 4), dpi=100)
        eje = figura.add_subplot(111)
        eje.plot(
            fechas,
            valores_demanda,
            linewidth=1.5,
            color="#1f77b4",
        )
        eje.set_title("Serie temporal de demanda eléctrica")
        eje.set_xlabel("Fecha / Hora")
        eje.set_ylabel("Demanda (MW)")
        eje.grid(True, linestyle="--", alpha=0.5)
        figura.autofmt_xdate(rotation=30)
        figura.tight_layout()

        self.canvas_grafica = FigureCanvasTkAgg(
            figura,
            master=self.frame_grafica,
        )
        self.canvas_grafica.draw()
        self.canvas_grafica.get_tk_widget().pack(fill=tk.BOTH, expand=True)
