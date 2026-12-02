import tkinter as tk
from tkinter import ttk, filedialog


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

    def seleccionar_archivo(self):
        ruta = filedialog.askopenfilename(
            parent=self,
            title="Seleccionar archivo CSV",
            filetypes=[("Archivos CSV", "*.csv")],
        )

        if ruta:
            self.ruta_csv.set(ruta)


if __name__ == "__main__":
    ventana = tk.Tk()
    ventana.title("Sistema de Previsión de Demanda")
    ventana.geometry("650x200")

    selector = SelectorCSV(ventana)
    selector.pack(pady=30)

    ventana.mainloop()
