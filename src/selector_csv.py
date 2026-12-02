import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import pandas as pd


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
        self.crear_controles_modelo()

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

    def crear_controles_modelo(self):
        controles = ttk.LabelFrame(self, text="Entrenamiento y predicción")
        controles.pack(fill="x", padx=10, pady=10)

        self.boton_entrenar = ttk.Button(
            controles,
            text="Entrenar modelo",
            command=self.entrenar_modelo,
        )
        self.boton_entrenar.pack(side="left", expand=True, padx=10, pady=10)

        self.boton_predecir = ttk.Button(
            controles,
            text="Realizar predicción",
            command=self.predecir_modelo,
        )
        self.boton_predecir.pack(side="left", expand=True, padx=10, pady=10)
        self.estado_entrenamiento = ttk.Label(
            self,
            text="Sin entrenamiento en curso",
        )
        self.estado_entrenamiento.pack(pady=5)

        self.barra_progreso = ttk.Progressbar(
            self,
            mode="indeterminate",
        )
        self.barra_progreso.pack(fill="x", padx=20, pady=5)

    def mostrar_estado_entrenamiento(self, activo):
        if activo:
            self.estado_entrenamiento.config(text="Entrenando modelo...")
            self.barra_progreso.start(15)
            estado = "disabled"
        else:
            self.estado_entrenamiento.config(text="Sin entrenamiento en curso")
            self.barra_progreso.stop()
            estado = "normal"

        self.boton_entrenar.config(state=estado)
        self.boton_predecir.config(state=estado)
        self.boton.config(state=estado)

    def entrenar_modelo(self):
        self.mostrar_estado_entrenamiento(True)
        self.after(2000, self.finalizar_demo_entrenamiento)

    def finalizar_demo_entrenamiento(self):
        self.mostrar_estado_entrenamiento(False)

        messagebox.showinfo(
            "Demostración",
            "Simulación finalizada. No se ha entrenado un modelo.",
        )

    def predecir_modelo(self):
        messagebox.showinfo(
            "Predicción",
            "Pendiente de conectar con el módulo de modelos.",
        )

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
