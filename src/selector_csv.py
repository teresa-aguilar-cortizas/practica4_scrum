from queue import Queue, Empty
from threading import Thread
from tkinter import simpledialog
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import pandas as pd

from pathlib import Path

COLUMNAS_OBLIGATORIAS = ("fecha", "demanda")


def leer_y_parsear_csv(ruta_csv: str | Path) -> pd.DataFrame:
    """Lee un CSV de demanda, parsea la columna de fecha y devuelve un DataFrame limpio."""
    ruta = Path(ruta_csv)
    if not ruta.exists():
        raise FileNotFoundError(f"No existe el fichero CSV: {ruta}")

    df = pd.read_csv(ruta, sep=",", encoding="utf-8")
    if df.empty:
        raise ValueError("El fichero CSV está vacío.")

    columnas_faltantes = [col for col in COLUMNAS_OBLIGATORIAS if col not in df.columns]
    if columnas_faltantes:
        raise ValueError(f"Faltan columnas obligatorias: {', '.join(columnas_faltantes)}")

    df = df.copy()
    df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
    df["demanda"] = pd.to_numeric(df["demanda"], errors="coerce")

    df = df.dropna(subset=["fecha", "demanda"])
    if df.empty:
        raise ValueError("No hay filas válidas tras parsear fechas y demanda.")

    df = df.sort_values("fecha").reset_index(drop=True)
    return df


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

    columnas_faltantes = [col for col in columnas_obligatorias if col not in datos.columns]
    if columnas_faltantes:
        raise ValueError(f"Faltan columnas obligatorias: {', '.join(columnas_faltantes)}.")

    fechas_validas = pd.to_datetime(datos["fecha"], errors="coerce")
    if fechas_validas.isna().any():
        raise ValueError("La columna 'fecha' contiene fechas inválidas o vacías.")

    return datos


def ordenar_y_limpiar_serie(
    datos: pd.DataFrame,
    columna_fecha: str = "fecha",
    columna_valor: str = "demanda",
) -> pd.DataFrame:
    """Ordena una serie por timestamp y elimina o limpia valores nulos/inválidos."""
    if datos.empty:
        raise ValueError("El DataFrame está vacío.")

    faltantes = [col for col in (columna_fecha, columna_valor) if col not in datos.columns]
    if faltantes:
        raise ValueError(f"Faltan columnas requeridas: {', '.join(faltantes)}.")

    df = datos.copy()
    df[columna_fecha] = pd.to_datetime(df[columna_fecha], errors="coerce")
    df[columna_valor] = pd.to_numeric(df[columna_valor], errors="coerce")

    df = df.dropna(subset=[columna_fecha, columna_valor])
    if df.empty:
        raise ValueError("No quedan filas válidas tras limpiar nulos o fechas inválidas.")

    df = df.sort_values(columna_fecha).reset_index(drop=True)
    return df

def particionar_serie_temporal(
    datos: pd.DataFrame,
    proporcion_validacion: float = 0.2,
    columna_fecha: str | None = "fecha",
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Divide la serie en entrenamiento y test respetando el orden temporal."""
    if datos.empty:
        raise ValueError("El DataFrame está vacío.")

    if len(datos) < 2:
        raise ValueError(
            "Se necesitan al menos dos registros para train y test."
        )

    # Comprobar las columnas necesarias para el modelo
    columnas_requeridas = ["demanda"]

    if columna_fecha is not None:
        columnas_requeridas.append(columna_fecha)

    for columna in columnas_requeridas:
        if list(datos.columns).count(columna) != 1:
            raise ValueError(
                f"Debe existir exactamente una columna '{columna}'."
            )

    # Validar la proporción de la partición
    if not (0 < proporcion_validacion < 1):
        raise ValueError(
            "La proporción de validación debe estar entre 0 y 1 (exclusivos)."
        )

    # Garantizar el orden cronológico
    df = datos.copy()

    if columna_fecha is not None:
        df[columna_fecha] = pd.to_datetime(
            df[columna_fecha], errors="raise"
        )

        if df[columna_fecha].isna().any():
            raise ValueError("La columna temporal contiene fechas vacías.")

        df = df.sort_values(columna_fecha).reset_index(drop=True)

    # Dividir los datos garantizando que ambos conjuntos tengan registros
    n_filas = len(df)
    indice_corte = int(n_filas * (1 - proporcion_validacion))
    indice_corte = max(1, min(indice_corte, n_filas - 1))

    train = df.iloc[:indice_corte].reset_index(drop=True)
    val = df.iloc[indice_corte:].reset_index(drop=True)

    # Evitar el solapamiento temporal entre entrenamiento y test
    if columna_fecha is not None:
        if train[columna_fecha].max() >= val[columna_fecha].min():
            raise ValueError(
                "Train y test no pueden compartir el mismo instante temporal."
            )

    return train, val

class SelectorCSV(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.datos = None
        self.modelo = None
        self.datos_validacion = None
        self.metadatos_modelo = {}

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
        self.boton_cargar_modelo = ttk.Button(
            controles,
            text="Cargar modelo",
            command=self.seleccionar_modelo,
        )
        self.boton_cargar_modelo.pack(
            side="left", expand=True, padx=10, pady=10
        )
        self.boton_informacion = ttk.Button(
            controles,
            text="Información del modelo",
            command=self.mostrar_informacion_modelo,
        )
        self.boton_informacion.pack(
            side="left", expand=True, padx=10, pady=10
        )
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
        self.boton_cargar_modelo.config(state=estado)

    def entrenar_modelo(self):
        if self.datos is None:
            messagebox.showwarning(
                "Entrenamiento",
                "Primero debes cargar un archivo CSV.",
            )
            return

        self.modelo = None
        self.datos_validacion = None
        self.mostrar_estado_entrenamiento(True)
        self.metadatos_modelo = {}

        resultados = Queue()

        hilo = Thread(
            target=self.ejecutar_entrenamiento,
            args=(self.datos.copy(), resultados),
            daemon=True,
        )
        hilo.start()

        self.after(50, self.comprobar_entrenamiento, resultados)

    def ejecutar_entrenamiento(self, datos, resultados):
        try:
            from src.modelo_base import ModeloBaseSerie

            datos = ordenar_y_limpiar_serie(datos)

            if len(datos) < 2:
                raise ValueError("Se necesitan al menos dos registros válidos.")

            train, val = particionar_serie_temporal(datos)

            modelo = ModeloBaseSerie()
            modelo.entrenar(train["demanda"])

            resultados.put((modelo, val, None))

        except Exception as error:
            resultados.put((None, None, error))

    def comprobar_entrenamiento(self, resultados):
        try:
            modelo, val, error = resultados.get_nowait()
        except Empty:
            self.after(50, self.comprobar_entrenamiento, resultados)
            return

        self.mostrar_estado_entrenamiento(False)

        if error is not None:
            messagebox.showerror("Error de entrenamiento", str(error))
            return

        self.modelo = modelo
        self.datos_validacion = val

        messagebox.showinfo(
            "Entrenamiento",
            "Modelo entrenado correctamente.",
        )

    def mostrar_informacion_modelo(self):
        """Muestra la descripción, hiperparámetros y evaluación del modelo."""
        if self.modelo is None:
            messagebox.showwarning(
                "Información del modelo",
                "Primero debes entrenar o cargar un modelo.",
                parent=self,
            )
            return

        metodo = getattr(self.modelo, "metodo", "No disponible")
        ventana = getattr(self.modelo, "ventana", "No disponible")

        descripciones = {
            "ultimo": "Predice utilizando el último valor observado.",
            "media_movil": "Predice mediante la media de los últimos valores.",
        }

        descripcion = self.metadatos_modelo.get(
            "descripcion",
            descripciones.get(metodo, type(self.modelo).__name__),
        )

        mae = "No disponible"

        if self.datos_validacion is not None:
            try:
                from src.metricas import calcular_mae

                reales = self.datos_validacion["demanda"]
                predicciones = self.modelo.predecir(len(reales))
                mae = f"{calcular_mae(reales, predicciones):.4f}"
            except Exception:
                mae = "No se ha podido calcular"

        else:
            metricas = self.metadatos_modelo.get("metricas", {})
            if isinstance(metricas, dict):
                mae = metricas.get("MAE", "No disponible")

        texto = (
            f"Modelo: {type(self.modelo).__name__}\n\n"
            f"Descripción: {descripcion}\n\n"
            f"Hiperparámetros:\n"
            f"  Método: {metodo}\n"
            f"  Ventana: {ventana}\n\n"
            f"Métrica de evaluación:\n"
            f"  MAE: {mae}"
        )

        messagebox.showinfo(
            "Información del modelo",
            texto,
            parent=self,
        )

    def predecir_modelo(self):
        if self.modelo is None:
            messagebox.showwarning(
                "Predicción",
                "Primero debes entrenar el modelo.",
            )
            return

        horizonte = simpledialog.askinteger(
            "Predicción",
            "Número de pasos futuros:",
            parent=self,
            minvalue=1,
            maxvalue=100,
            initialvalue=5,
        )

        if horizonte is None:
            return

        try:
            from src.modelo_base import (
                generar_predicciones_validacion_y_horizonte,
            )

            resultados = generar_predicciones_validacion_y_horizonte(
                self.modelo,
                self.datos_validacion,
                horizonte,
            )

            predicciones = resultados["horizonte"]

            texto = "\n".join(f"Paso {i + 1}: {valor:.2f}" for i, valor in enumerate(predicciones))

            messagebox.showinfo("Predicciones", texto)

        except Exception as error:
            messagebox.showerror("Error de predicción", str(error))

    def seleccionar_modelo(self):
        """Permite seleccionar y cargar un modelo guardado en disco."""
        ruta = filedialog.askopenfilename(
            parent=self,
            title="Seleccionar archivo de modelo",
            filetypes=[
                ("Modelos predictivos", "*.joblib *.pkl"),
            ],
        )

        # Si el usuario cancela, no se modifica el modelo actual
        if not ruta:
            return

        try:
            from src.modelos_io import cargar_modelo

            modelo, metadatos = cargar_modelo(ruta)

            if not callable(getattr(modelo, "predecir", None)):
                raise ValueError("El archivo no contiene un modelo compatible.")

            if not isinstance(metadatos, dict):
                raise ValueError("Los metadatos del modelo no son válidos.")

            self.modelo = modelo
            self.metadatos_modelo = metadatos
            self.datos_validacion = None

            messagebox.showinfo(
                "Carga de modelo",
                f"Modelo cargado correctamente:\n{Path(ruta).name}",
                parent=self,
            )

        except Exception as error:
            messagebox.showerror(
                "Error al cargar modelo",
                f"No se ha podido cargar el modelo.\n"
                f"Comprueba que el archivo sea válido.\n\n"
                f"Detalle del error: {error}",
                parent=self,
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
        self.datos = None
        self.modelo = None
        self.datos_validacion = None
        self.metadatos_modelo = {}

        self.tabla.delete(*self.tabla.get_children())
        self.tabla["columns"] = ()

        try:
            datos = pd.read_csv(ruta)
            validar_csv(ruta, datos)
            self.datos = datos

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
