# Guía de estilo PEP 8 del equipo

Este documento recoge las convenciones de estilo en Python seguidas por el equipo en el proyecto, alineadas con **PEP 8**.
## 1. Formato e indentación
- Usar **4 espacios** por nivel de indentación (nunca mezclar espacios y tabuladores).
- Mantener una longitud máxima de línea de **79–88 caracteres**, dividiendo llamadas a funciones, widgets o textos largos en varias líneas con sangría colgante (como en las definiciones de `ttk.LabelFrame` y `ttk.Button`).
- Dejar **dos líneas en blanco** antes de la definición de clases y funciones de nivel superior, y **una línea en blanco** entre métodos dentro de una clase o bloques lógicos dentro de un método.
- Usar **comillas dobles (`"..."`)** de forma consistente para cadenas de texto y *docstrings*.

## 2. Convenciones de nombres
- **Clases:** `PascalCase` / `CapWords` (ej. `VisualizadorTab`).
- **Funciones, métodos, variables y módulos:** `snake_case` en minúsculas (ej. `leer_y_parsear_csv`, `dibujar_grafica`, `fecha_ini`).
- **Métodos y atributos internos de clase:** prefijo con un guion bajo `_` cuando sean de uso interno (ej. `_crear_widgets`, `_seleccionar_y_graficar`).
- **Widgets de interfaz (`tkinter` / `ttk`):** usar prefijos descriptivos en `snake_case` según el componente (`frame_...`, `lbl_...`, `btn_...`, `canvas_...`).
- **Constantes:** `UPPER_CASE_WITH_UNDERSCORES` (ej. `COLUMNAS_OBLIGATORIAS`).

## 3. Tipado estático (*Type Hints*)
- Incluir anotaciones de tipo en las firmas de funciones y métodos públicos e internos, indicando también el tipo de retorno (`-> None`, `-> pd.DataFrame`, etc.).
- Utilizar la sintaxis moderna de unión de tipos de Python 3.10+ (`Tipo | None`) en lugar de `Optional[Tipo]`.

## 4. Orden de importaciones
- Colocar todas las importaciones al inicio del archivo agrupadas en tres bloques separados por una línea en blanco:
  1. Librería estándar de Python (ej. `tkinter`, `pathlib`, `typing`).
  2. Librerías de terceros (ej. `matplotlib`, `pandas`).
  3. Módulos propios del proyecto (ej. `from src.selector_csv import leer_y_parsear_csv`).
- Evitar importaciones sin usar y no utilizar `from modulo import *`.

## 5. Docstrings y comentarios
- Incluir un *docstring* breve entre triple comilla doble (`"""..."""`) en todas las clases y funciones públicas describiendo su propósito.
- Escribir comentarios en español (`# ...`) para delimitar secciones lógicas de la interfaz o decisiones técnicas concretas (por ejemplo, paneles de controles, resumen y gráfica), manteniendo el código limpio de comentarios redundantes.

## 6. Revisión antes de abrir o aprobar una Pull Request
- Verificar que no quedan importaciones sin utilizar ni código de depuración temporal.
- Comprobar que los nombres de variables, el tipado y el formato cumplen esta guía antes de solicitar revisión e integrar en `develop`.
