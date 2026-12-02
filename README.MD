# Sistema de Previsión de Demanda y Generación Renovable

Aplicación de escritorio desarrollada en Python para la carga, visualización, entrenamiento, validación y reentrenamiento de modelos de predicción de series temporales a partir de ficheros CSV.

## Requisitos previos

- **Python 3.10** o superior
- **Git**

## Instalación y despliegue

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/teresa-aguilar-cortizas/practica4_scrum.git
   cd practica4_scrum
    ```
2. **Crear y activar el entorno virtual:**
   - **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .venv\Scripts\Activate.ps1
    ```
3. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```
   
## Ejecución de la aplicación

Con el entorno virtual activado, ejecutar desde la raíz del proyecto:

```bash
python src/main.py
```

## Estructura del proyecto

```text
├── src/
│   ├── gui/        # Interfaz gráfica de usuario
│   ├── data/       # Carga, validación y limpieza de ficheros CSV
│   ├── modelo/     # Entrenamiento y predicción de series temporales
│   ├── metricas/   # Cálculo de métricas de error (MAE, RMSE, MAPE)
│   └── storage/    # Guardado, carga y reentrenamiento de modelos (joblib)
├── tests/          # Pruebas unitarias y de integración (pytest)
├── requirements.txt
└── README.md
```

## Manual de usuario

Esta sección recoge la guía paso a paso para operar con la aplicación desde su interfaz gráfica una vez iniciada.

### 1. Carga y visualización de datos (CSV)
1. Abrir la pestaña **Visualizador de demanda** en la ventana principal.
2. Pulsar el botón **Cargar CSV** y seleccionar el fichero de series temporales con las columnas requeridas.
3. Revisar el resumen de registros cargados y la gráfica de la serie temporal histórica.

> *[Espacio reservado para captura de pantalla: pantalla principal con serie temporal cargada]*

### 2. Entrenamiento, validación y métricas
1. Configurar los parámetros del modelo predictivo (tramo de entrenamiento/validación y horizonte de previsión).
2. Pulsar **Entrenar y validar** para ajustar los modelos y calcular las métricas de error (**MAE**, **RMSE** y **MAPE**).
3. Consultar los resultados numéricos y la comparativa visual entre valores reales y predichos.

> *[Espacio reservado para captura de pantalla: resultados de métricas y gráfica de predicción]*

### 3. Guardado, carga y reentrenamiento de modelos
1. **Guardar modelo:** pulsar **Guardar modelo** para exportar el modelo optimizado a disco (`.joblib`).
2. **Cargar y reentrenar:** seleccionar un modelo guardado previamente mediante **Cargar modelo**, aportar un nuevo fichero CSV con datos actualizados y pulsar **Reentrenar** para obtener un nuevo modelo optimizado.

> *[Espacio reservado para captura de pantalla: gestión y reentrenamiento de modelos]*