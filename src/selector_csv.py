import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import pandas as pd

from pathlib import Path

COLUMNAS_OBLIGATORIAS = ("fecha", "demanda")


def validar_csv(ruta, datos=None, columnas_obligatorias=COLUMNAS_OBLIGATORIAS):
    ruta_path = Path(ruta)

    if not ruta_path.exists():
        raise ValueError("El archivo CSV no existe.")

    if ruta_path.stat().st_size == 0:
        raise ValueError("El archivo CSV está vacío.")

    if datos is None:
        try:
            datos = pd.read_csv(ruta_path)
        except pd.errors.EmptyDataError as exc:
            raise ValueError("El archivo CSV está vacío o no tiene columnas.") from exc

    if datos.empty:
        raise ValueError("El archivo CSV no contiene filas de datos.")

    columnas_faltantes = [
        col for col in columnas_obligatorias if col not in datos.columns
    ]
    if columnas_faltantes:
        raise ValueError(
            f"Faltan columnas obligatorias: {', '.join(columnas_faltantes)}."
        )

    fechas_validas = pd.to_datetime(datos["fecha"], errors="coerce")
    if fechas_validas.isna().any():
        raise ValueError("La columna 'fecha' contiene fechas inválidas o vacías.")

    return datos


class SelectorCSV(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)

        self.ruta_csv = tk.StringVar(value="Ningún archivo seleccionado")

        self.etiqueta = ttk.Label(self, textvariable=self.ruta_csv)
        self.etiqueta.pack(pady=10)

        self.boton = ttk.Button(
            self,
            text="Seleccionar archivo CSV",
            command=self.seleccionar_archivo,
        )
        self.boton.pack(pady=10)

        # Resumen de los datos cargados
        self.resumen = ttk.Label(self, text="No hay datos cargados")
        self.resumen.pack(pady=10)

        # Tabla de visualización
        self.tabla = ttk.Treeview(self, show="headings")
        self.tabla.pack(fill="both", expand=True, padx=10)

        # Barra de desplazamiento horizontal
        barra = ttk.Scrollbar(
            self,
            orient="horizontal",
            command=self.tabla.xview,
        )
        barra.pack(fill="x", padx=10)

        self.tabla.configure(xscrollcommand=barra.set)

    def seleccionar_archivo(self):
        ruta = filedialog.askopenfilename(
            parent=self,
            title="Seleccionar archivo CSV",
            filetypes=[("Archivos CSV", "*.csv")],
        )

        if ruta:
            self.ruta_csv.set(ruta)
            self.mostrar_csv(ruta)

    def mostrar_csv(self, ruta):
        # Eliminar los datos anteriores
        self.tabla.delete(*self.tabla.get_children())
        self.tabla["columns"] = ()

        try:
            datos = pd.read_csv(ruta)
            validar_csv(ruta, datos)

            # Mostrar el número de filas y columnas
            filas, columnas = datos.shape

            self.resumen.config(text=f"Filas: {filas} | Columnas: {columnas}")

            # Crear las columnas de la tabla
            identificadores = [str(i) for i in range(columnas)]
            self.tabla["columns"] = identificadores

            for identificador, nombre in zip(identificadores, datos.columns):
                self.tabla.heading(identificador, text=str(nombre))
                self.tabla.column(identificador, width=120)

            # Mostrar las primeras 20 filas
            for fila in datos.head(20).itertuples(index=False, name=None):
                self.tabla.insert("", "end", values=fila)

        except Exception as error:
            self.resumen.config(text="No se han podido cargar los datos")
            messagebox.showerror("Error al cargar CSV", str(error))


if __name__ == "__main__":
    ventana = tk.Tk()
    ventana.title("Sistema de Previsión de Demanda")
    ventana.geometry("850x600")

    selector = SelectorCSV(ventana)
    selector.pack(fill="both", expand=True, pady=20)

    ventana.mainloop()
