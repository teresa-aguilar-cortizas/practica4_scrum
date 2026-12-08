# Columnas obligatorias del CSV de demanda

Especificación para la historia **#4 Visualizador de demanda** (tarea **#25**).

## Formato general del fichero
- **Codificación:** UTF-8.
- **Separador:** coma (`,`).
- **Cabecera:** obligatoria en la primera fila, con nombres en minúsculas y sin espacios extra.

## Columnas obligatorias
- **`fecha`**: marca temporal de cada registro. Se admiten fechas o fecha-hora en formato ISO (`YYYY-MM-DD` o `YYYY-MM-DD HH:MM:SS`) compatibles con `pandas.to_datetime`. No puede estar vacía ni contener valores no válidos.
- **`demanda`**: valor numérico (`int` o `float`) de la demanda correspondiente a esa fecha u hora. No puede estar vacía ni contener valores no numéricos.