import tkinter as tk
from pathlib import Path
from tkinter import ttk, filedialog, messagebox
from typing import Sequence, Callable, Optional

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from src.selector_csv import leer_y_parsear_csv


class VisualizadorTab(ttk.Frame):
    """Pestaña principal para la carga y visualización de demanda eléctrica."""

    def __init__(self, parent: ttk.Notebook, on_entrenar: Optional[Callable] = None) -> None:
        super().__init__(parent, padding=12)
        self.canvas_grafica: FigureCanvasTkAgg | None = None

        self.df_actual = None
        self.on_entrenar = on_entrenar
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

        btn_cargar = ttk.Button(
            frame_controles,
            text="Cargar CSV y graficar",
            command=self._seleccionar_y_graficar,
        )
        btn_cargar.pack(side=tk.RIGHT)

        # Panel intermedio: resumen de registros cargados
        frame_resumen = ttk.LabelFrame(
            self, text="Resumen de la serie temporal y prediccion", padding=10
        )
        frame_resumen.pack(fill=tk.X, pady=(0, 10))

        self.lbl_resumen = ttk.Label(
            frame_resumen,
            text="Cargue un fichero CSV para ver el resumen de registros.",
        )
        self.lbl_resumen.pack(side=tk.LEFT, anchor=tk.W, padx=(0, 10))

        self.btn_entrenar = ttk.Button(
            frame_resumen,
            text="Entrenar y evaluar modelo",
            command=self._accion_entrenar_modelo,
        )
        self.btn_entrenar.pack(side=tk.RIGHT)

        # Panel inferior: área reservada para la gráfica 
        self.frame_grafica = ttk.LabelFrame(
            self, text="Gráfica de demanda histórica y prediccion", padding=10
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
            self.df_actual = df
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

    def _accion_entrenar_modelo(self) -> None:
        """Dispara el entrenamiento del modelo y muestra mensajes de resultado (HU #3)."""
        if self.df_actual is None:
            messagebox.showwarning(
                "Datos no cargados",
                "Primero debes cargar un archivo CSV antes de entrenar el modelo.",
            )
            return

        if self.on_entrenar is None:
            messagebox.showinfo(
                "Pendiente de integración",
                "Los datos están listos, pero la función de entrenamiento aún no está conectada.",
            )
            return

        try:
            resultado = self.on_entrenar(self.df_actual)

            # Si el entrenamiento devuelve los arrays para graficar, pintamos la comparación
            if isinstance(resultado, dict):
                pasos = resultado.get("pasos_test")
                reales = resultado.get("y_test")
                predichos = resultado.get("y_pred")
                metrica = resultado.get("metrica")

                if pasos is not None and reales is not None and predichos is not None:
                    self.dibujar_prediccion(pasos, reales, predichos)

                texto_metrica = (
                    f"\nMétrica en test: {metrica:.4f}" if metrica is not None else ""
                )
                messagebox.showinfo(
                    "Entrenamiento completado",
                    f"El modelo se ha entrenado y evaluado correctamente.{texto_metrica}",
                )
            else:
                messagebox.showinfo(
                    "Entrenamiento completado",
                    "El modelo se ha entrenado correctamente.",
                )
        except Exception as error:
            messagebox.showerror(
                "Error en el entrenamiento",
                f"No se pudo completar el entrenamiento del modelo:\n{error}",
            )

    def _preparar_canvas(self) -> tuple[Figure, any]:
        """Limpia el área gráfica y devuelve una figura y eje listos para dibujar."""
        if self.lbl_placeholder_grafica.winfo_exists():
            self.lbl_placeholder_grafica.destroy()

        if self.canvas_grafica is not None:
            self.canvas_grafica.get_tk_widget().destroy()

        figura = Figure(figsize=(8, 4), dpi=100)
        eje = figura.add_subplot(111)
        return figura, eje

    def _mostrar_figura(self, figura: Figure) -> None:
        """Renderiza la figura de Matplotlib dentro del frame de Tkinter."""
        figura.tight_layout()
        self.canvas_grafica = FigureCanvasTkAgg(
            figura,
            master=self.frame_grafica,
        )
        self.canvas_grafica.draw()
        self.canvas_grafica.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def dibujar_grafica(
        self,
        fechas: Sequence,
        valores_demanda: Sequence[float],
    ) -> None:
        """Dibuja la curva de serie temporal de demanda en la interfaz."""
        figura, eje = self._preparar_canvas()
        eje.plot(
            fechas,
            valores_demanda,
            linewidth=1.5,
            color="#1f77b4",
            label="Demanda histórica",
        )
        eje.set_title("Serie temporal de demanda eléctrica")
        eje.set_xlabel("Fecha / Hora")
        eje.set_ylabel("Demanda (MW)")
        eje.grid(True, linestyle="--", alpha=0.5)
        eje.legend()
        figura.autofmt_xdate(rotation=30)
        self._mostrar_figura(figura)

    def dibujar_prediccion(
        self,
        pasos_temporales: Sequence,
        valores_reales: Sequence[float],
        valores_predichos: Sequence[float],
    ) -> None:
        """Dibuja los puntos reales frente a la curva predicha por paso temporal (HU #3)."""
        figura, eje = self._preparar_canvas()
        eje.scatter(
            pasos_temporales,
            valores_reales,
            color="#1f77b4",
            label="Observaciones reales",
            alpha=0.75,
        )
        eje.plot(
            pasos_temporales,
            valores_predichos,
            color="#d62728",
            linewidth=2,
            label="Curva predicha",
        )
        eje.set_title("Predicción de demanda eléctrica vs. observaciones reales")
        eje.set_xlabel("Paso temporal")
        eje.set_ylabel("Demanda (MW)")
        eje.grid(True, linestyle="--", alpha=0.5)
        eje.legend()
        self._mostrar_figura(figura)
