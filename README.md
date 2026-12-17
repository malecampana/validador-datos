# Validador y Limpiador de Datos (Python)

Script en Python que procesa archivos CSV de registros/operaciones, valida formatos, detecta duplicados, aplica controles básicos de sanitización (como neutralizar fórmulas al inicio de campos de texto) y separa los datos válidos de los registros con error.

## Funcionalidades
- Limpieza de espacios en blanco y normalización básica.
- Validación de campos obligatorios, correo electrónico, fecha (`YYYY-MM-DD`), monto positivo y estados permitidos.
- Detección de `id_registro` duplicados.
- Prevención básica de *CSV injection* ante caracteres iniciales como `=`, `+`, `-` y `@`.
- Generación de `datos_limpios.csv` y `errores.csv`.

## Cómo ejecutarlo
```bash
python validador.py