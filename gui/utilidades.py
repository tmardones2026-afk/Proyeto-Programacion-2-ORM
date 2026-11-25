"""Funciones auxiliares de formato y conversión."""

from datetime import datetime

MESES = [
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre",
    "diciembre"
]

DIAS = [
    "lunes", "martes", "miércoles", "jueves",
    "viernes", "sábado", "domingo"
]


def formato_clp(valor):
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        numero = 0

    return "$" + f"{numero:,.0f}".replace(",", ".")


def formato_numero(valor):
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        return "0"

    if numero == int(numero):
        return str(int(numero))

    return f"{numero:.2f}".rstrip("0").rstrip(".")


def formato_fecha(fecha, con_hora=True):
    if fecha is None:
        return "—"

    if isinstance(fecha, str):
        try:
            fecha = datetime.fromisoformat(fecha)
        except ValueError:
            return fecha

    if con_hora:
        return fecha.strftime("%d/%m/%Y %H:%M")

    return fecha.strftime("%d/%m/%Y")


def fecha_larga(fecha=None):
    fecha = fecha or datetime.now()
    dia = DIAS[fecha.weekday()].capitalize()
    mes = MESES[fecha.month - 1]
    return f"{dia}, {fecha.day} de {mes} de {fecha.year}"


def parse_numero(texto):
    texto = str(texto or "").strip().replace("$", "").replace(" ", "")

    if not texto:
        raise ValueError("Debes ingresar un número.")

    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")

    try:
        return float(texto)
    except ValueError:
        raise ValueError("El valor ingresado no es un número válido.")
