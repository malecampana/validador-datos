import csv
import re
from datetime import datetime

ESTADOS_VALIDOS = {"activo", "pendiente", "cancelado"}
CARACTERES_PELIGROSOS = ("=", "+", "-", "@")


def limpiar_texto(valor: str) -> str:
    return (valor or "").strip()


def sanitizar_observacion(texto: str) -> str:
    limpio = limpiar_texto(texto)
    if limpio.startswith(CARACTERES_PELIGROSOS):
        return "'" + limpio
    return limpio


def email_valido(email: str) -> bool:
    patron = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    return bool(re.match(patron, email))


def fecha_valida(fecha_str: str) -> bool:
    try:
        datetime.strptime(fecha_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def monto_valido(monto_str: str) -> tuple[bool, float | None]:
    try:
        valor = float(monto_str)
        if valor > 0:
            return True, valor
        return False, None
    except ValueError:
        return False, None


def procesar_archivo(ruta_entrada: str, ruta_limpios: str, ruta_errores: str) -> None:
    ids_vistos = set()
    filas_validas = []
    filas_error = []

    with open(ruta_entrada, mode="r", encoding="utf-8", newline="") as archivo:
        lector = csv.DictReader(archivo)
        campos = lector.fieldnames or []

        for numero_fila, fila in enumerate(lector, start=2):
            motivos = []

            id_reg = limpiar_texto(fila.get("id_registro", ""))
            nombre = limpiar_texto(fila.get("nombre_completo", ""))
            email = limpiar_texto(fila.get("email", "")).lower()
            fecha = limpiar_texto(fila.get("fecha_alta", ""))
            monto_raw = limpiar_texto(fila.get("monto", ""))
            estado = limpiar_texto(fila.get("estado", "")).lower()
            obs = sanitizar_observacion(fila.get("observaciones", ""))

            if not id_reg:
                motivos.append("id_registro vacío")
            elif id_reg in ids_vistos:
                motivos.append(f"id_registro duplicado ({id_reg})")

            if not nombre:
                motivos.append("nombre_completo vacío")

            if not email or not email_valido(email):
                motivos.append("email inválido")

            if not fecha or not fecha_valida(fecha):
                motivos.append("fecha_alta inválida (usar YYYY-MM-DD)")

            es_monto_ok, monto_num = monto_valido(monto_raw)
            if not es_monto_ok:
                motivos.append("monto inválido o menor/igual a 0")

            if estado not in ESTADOS_VALIDOS:
                motivos.append(f"estado no permitido ({estado or 'vacío'})")

            if motivos:
                fila_error = dict(fila)
                fila_error["fila_origen"] = numero_fila
                fila_error["motivos_error"] = " | ".join(motivos)
                filas_error.append(fila_error)
            else:
                ids_vistos.add(id_reg)
                filas_validas.append({
                    "id_registro": id_reg,
                    "nombre_completo": nombre,
                    "email": email,
                    "fecha_alta": fecha,
                    "monto": f"{monto_num:.2f}",
                    "estado": estado,
                    "observaciones": obs,
                })

    with open(ruta_limpios, mode="w", encoding="utf-8", newline="") as f_ok:
        escritor_ok = csv.DictWriter(f_ok, fieldnames=campos)
        escritor_ok.writeheader()
        escritor_ok.writerows(filas_validas)

    campos_error = campos + ["fila_origen", "motivos_error"]
    with open(ruta_errores, mode="w", encoding="utf-8", newline="") as f_err:
        escritor_err = csv.DictWriter(f_err, fieldnames=campos_error)
        escritor_err.writeheader()
        escritor_err.writerows(filas_error)

    print("Proceso finalizado.")
    print(f"- Registros válidos: {len(filas_validas)}")
    print(f"- Registros con error o duplicados: {len(filas_error)}")


if __name__ == "__main__":
    procesar_archivo("datos_entrada.csv", "datos_limpios.csv", "errores.csv")