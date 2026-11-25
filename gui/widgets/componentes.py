"""Componentes visuales reutilizables."""

import customtkinter as ctk

from gui.tema import (
    ACENTO,
    ACENTO_HOVER,
    ACENTO_TEXTO,
    BORDE,
    FAMILIA,
    PELIGRO,
    SUPERFICIE,
    SUPERFICIE_ALT,
    SUPERFICIE_HOVER,
    TEXTO,
    TEXTO_SUAVE,
    fuente
)


class Tarjeta(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        kwargs.setdefault("fg_color", SUPERFICIE)
        kwargs.setdefault("corner_radius", 14)
        kwargs.setdefault("border_width", 1)
        kwargs.setdefault("border_color", BORDE)
        super().__init__(master, **kwargs)


class TarjetaEstadistica(Tarjeta):
    def __init__(
        self,
        master,
        titulo,
        valor="0",
        detalle="",
        color=ACENTO,
        **kwargs
    ):
        super().__init__(master, **kwargs)

        barra = ctk.CTkFrame(
            self,
            width=5,
            fg_color=color,
            corner_radius=3
        )
        barra.pack(side="left", fill="y", padx=(10, 0), pady=12)

        contenido = ctk.CTkFrame(self, fg_color="transparent")
        contenido.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(12, 14),
            pady=12
        )

        self.lbl_titulo = ctk.CTkLabel(
            contenido,
            text=titulo.upper(),
            font=fuente(10, True),
            text_color=TEXTO_SUAVE,
            anchor="w"
        )
        self.lbl_titulo.pack(anchor="w")

        self.lbl_valor = ctk.CTkLabel(
            contenido,
            text=valor,
            font=fuente(23, True),
            text_color=TEXTO,
            anchor="w"
        )
        self.lbl_valor.pack(anchor="w", pady=(2, 0))

        self.lbl_detalle = ctk.CTkLabel(
            contenido,
            text=detalle,
            font=fuente(10),
            text_color=TEXTO_SUAVE,
            anchor="w"
        )
        self.lbl_detalle.pack(anchor="w")

    def actualizar(self, valor, detalle=None):
        self.lbl_valor.configure(text=str(valor))

        if detalle is not None:
            self.lbl_detalle.configure(text=detalle)


def boton_primario(master, texto, command, **kwargs):
    opciones = dict(
        text=texto,
        command=command,
        height=38,
        corner_radius=9,
        fg_color=ACENTO,
        hover_color=ACENTO_HOVER,
        text_color=ACENTO_TEXTO,
        font=fuente(13, True)
    )
    opciones.update(kwargs)
    return ctk.CTkButton(master, **opciones)


def boton_secundario(master, texto, command, **kwargs):
    opciones = dict(
        text=texto,
        command=command,
        height=38,
        corner_radius=9,
        fg_color=SUPERFICIE_ALT,
        hover_color=SUPERFICIE_HOVER,
        text_color=TEXTO,
        border_width=1,
        border_color=BORDE,
        font=fuente(12, True)
    )
    opciones.update(kwargs)
    return ctk.CTkButton(master, **opciones)


def boton_peligro(master, texto, command, **kwargs):
    opciones = dict(
        text=texto,
        command=command,
        height=38,
        corner_radius=9,
        fg_color="transparent",
        hover_color="#3A1A1A",
        text_color=PELIGRO,
        border_width=1,
        border_color="#5A2A2A",
        font=fuente(12, True)
    )
    opciones.update(kwargs)
    return ctk.CTkButton(master, **opciones)


def entrada(master, placeholder="", **kwargs):
    opciones = dict(
        height=38,
        corner_radius=9,
        fg_color=SUPERFICIE_ALT,
        border_color=BORDE,
        border_width=1,
        text_color=TEXTO,
        placeholder_text=placeholder,
        placeholder_text_color=TEXTO_SUAVE,
        font=fuente(12)
    )
    opciones.update(kwargs)
    return ctk.CTkEntry(master, **opciones)


def combo(master, valores, **kwargs):
    opciones = dict(
        values=valores,
        height=38,
        corner_radius=9,
        fg_color=SUPERFICIE_ALT,
        border_color=BORDE,
        border_width=1,
        text_color=TEXTO,
        button_color=SUPERFICIE_ALT,
        button_hover_color=SUPERFICIE_HOVER,
        dropdown_fg_color=SUPERFICIE_ALT,
        dropdown_hover_color=SUPERFICIE_HOVER,
        dropdown_text_color=TEXTO,
        font=fuente(12)
    )
    opciones.update(kwargs)
    return ctk.CTkComboBox(master, **opciones)


def etiqueta_campo(master, texto):
    return ctk.CTkLabel(
        master,
        text=texto,
        font=ctk.CTkFont(family=FAMILIA, size=11, weight="bold"),
        text_color=TEXTO_SUAVE,
        anchor="w"
    )
