"""Ventana que muestra el texto de una boleta."""

import customtkinter as ctk

from gui.tema import (
    BORDE,
    FONDO,
    SUPERFICIE,
    TEXTO,
    TEXTO_SUAVE,
    fuente,
    fuente_mono
)
from gui.widgets.componentes import boton_primario, boton_secundario


class VentanaBoleta(ctk.CTkToplevel):
    def __init__(self, master, texto, copia=False):
        super().__init__(master)

        self._texto = texto

        if copia:
            self._texto += "\n\n" + "*** COPIA ***".center(32)

        self.title(
            "Boleta de venta" + (" (copia)" if copia else "")
        )
        self.geometry("480x640")
        self.configure(fg_color=FONDO)
        self.resizable(False, True)
        self.transient(master)

        self._construir(copia)

        self.after(150, self.focus_force)

    def _construir(self, copia):
        encabezado = ctk.CTkFrame(self, fg_color="transparent")
        encabezado.pack(fill="x", padx=22, pady=(20, 10))

        ctk.CTkLabel(
            encabezado,
            text="Copia de boleta" if copia else "Boleta generada",
            font=fuente(18, True),
            text_color=TEXTO
        ).pack(anchor="w")

        ctk.CTkLabel(
            encabezado,
            text="Pedido registrado en la base de datos.",
            font=fuente(11),
            text_color=TEXTO_SUAVE
        ).pack(anchor="w", pady=(2, 0))

        caja = ctk.CTkTextbox(
            self,
            font=fuente_mono(12),
            fg_color=SUPERFICIE,
            text_color=TEXTO,
            corner_radius=12,
            border_width=1,
            border_color=BORDE,
            wrap="none"
        )
        caja.pack(fill="both", expand=True, padx=22, pady=(0, 14))
        caja.insert("1.0", self._texto)
        caja.configure(state="disabled")

        botones = ctk.CTkFrame(self, fg_color="transparent")
        botones.pack(fill="x", padx=22, pady=(0, 20))

        boton_secundario(
            botones,
            "Copiar texto",
            self._copiar,
            width=140
        ).pack(side="left")

        boton_primario(
            botones,
            "Cerrar",
            self.destroy,
            width=120
        ).pack(side="right")

    def _copiar(self):
        self.clipboard_clear()
        self.clipboard_append(self._texto)
        self.update_idletasks()
