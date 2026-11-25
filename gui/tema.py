"""Paleta de colores y tipografías de la aplicación."""

import customtkinter as ctk

FONDO = "#0B1220"
SUPERFICIE = "#141F33"
SUPERFICIE_ALT = "#1B2A44"
SUPERFICIE_HOVER = "#233554"
BORDE = "#2B3E5C"

ACENTO = "#F97316"
ACENTO_HOVER = "#EA580C"
ACENTO_TEXTO = "#0B1220"

TEXTO = "#F1F5F9"
TEXTO_SUAVE = "#93A4BC"

EXITO = "#22C55E"
PELIGRO = "#EF4444"
PELIGRO_HOVER = "#DC2626"
ADVERTENCIA = "#FACC15"
INFO = "#38BDF8"

FAMILIA = "Segoe UI"
FAMILIA_MONO = "Consolas"


def fuente(tamano=14, negrita=False):
    return ctk.CTkFont(
        family=FAMILIA,
        size=tamano,
        weight="bold" if negrita else "normal"
    )


def fuente_mono(tamano=12, negrita=False):
    return ctk.CTkFont(
        family=FAMILIA_MONO,
        size=tamano,
        weight="bold" if negrita else "normal"
    )
