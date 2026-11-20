"""Ventana principal y navegación de la aplicación."""

import customtkinter as ctk

from gui.paneles.clientes import PanelClientes
from gui.paneles.compra import PanelCompra
from gui.paneles.graficos import PanelGraficos
from gui.paneles.ingredientes import PanelIngredientes
from gui.paneles.inicio import PanelInicio
from gui.paneles.menus import PanelMenus
from gui.paneles.pedidos import PanelPedidos
from gui.tema import (
    ACENTO,
    ACENTO_HOVER,
    ACENTO_TEXTO,
    EXITO,
    FONDO,
    INFO,
    PELIGRO,
    SUPERFICIE,
    SUPERFICIE_ALT,
    TEXTO,
    TEXTO_SUAVE,
    fuente
)
from gui.utilidades import fecha_larga

PANELES = [
    ("inicio", "Inicio", "Resumen general del restaurante"),
    ("ingredientes", "Ingredientes", "Inventario y stock disponible"),
    ("menus", "Menús", "Catálogo y recetas del restaurante"),
    ("clientes", "Clientes", "Registro de clientes del restaurante"),
    ("compra", "Compra", "Carrito, boleta y registro de pedidos"),
    ("pedidos", "Pedidos", "Historial de pedidos realizados"),
    ("graficos", "Gráficos", "Estadísticas y ventas del restaurante")
]


class Aplicacion(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Sabor Express · Gestión de restaurante")
        self.geometry("1280x720")
        self.minsize(1100, 660)
        self.configure(fg_color=FONDO)

        self.botones = {}
        self.paneles = {}
        self._despues_notificacion = None

        self._construir()
        self.mostrar_panel("inicio")

    def _construir(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._construir_barra_lateral()

        principal = ctk.CTkFrame(self, fg_color="transparent")
        principal.grid(row=0, column=1, sticky="nsew")
        principal.grid_columnconfigure(0, weight=1)
        principal.grid_rowconfigure(1, weight=1)

        cabecera = ctk.CTkFrame(principal, fg_color="transparent")
        cabecera.grid(
            row=0, column=0, sticky="ew", padx=26, pady=(20, 12)
        )
        cabecera.grid_columnconfigure(0, weight=1)

        self.lbl_titulo = ctk.CTkLabel(
            cabecera,
            text="",
            font=fuente(24, True),
            text_color=TEXTO,
            anchor="w"
        )
        self.lbl_titulo.grid(row=0, column=0, sticky="w")

        self.lbl_subtitulo = ctk.CTkLabel(
            cabecera,
            text="",
            font=fuente(11),
            text_color=TEXTO_SUAVE,
            anchor="w"
        )
        self.lbl_subtitulo.grid(
            row=1, column=0, sticky="w", pady=(2, 0)
        )

        ctk.CTkLabel(
            cabecera,
            text=fecha_larga(),
            font=fuente(11),
            text_color=TEXTO_SUAVE
        ).grid(row=0, column=1, rowspan=2, sticky="e")

        self.contenido = ctk.CTkFrame(
            principal,
            fg_color="transparent"
        )
        self.contenido.grid(
            row=1, column=0, sticky="nsew", padx=26, pady=(0, 10)
        )
        self.contenido.grid_columnconfigure(0, weight=1)
        self.contenido.grid_rowconfigure(0, weight=1)

        barra_estado = ctk.CTkFrame(
            principal,
            fg_color=SUPERFICIE,
            corner_radius=0,
            height=34
        )
        barra_estado.grid(row=2, column=0, sticky="ew")
        barra_estado.grid_propagate(False)

        self.lbl_estado = ctk.CTkLabel(
            barra_estado,
            text="●  Listo.",
            font=fuente(10),
            text_color=EXITO
        )
        self.lbl_estado.pack(side="left", padx=26)

        ctk.CTkLabel(
            barra_estado,
            text="SQLite · restaurante.db",
            font=fuente(10),
            text_color=TEXTO_SUAVE
        ).pack(side="right", padx=26)

        self._crear_paneles()

    def _construir_barra_lateral(self):
        lateral = ctk.CTkFrame(
            self,
            width=230,
            corner_radius=0,
            fg_color=SUPERFICIE
        )
        lateral.grid(row=0, column=0, sticky="nsw")
        lateral.grid_propagate(False)

        marca = ctk.CTkFrame(lateral, fg_color="transparent")
        marca.pack(fill="x", padx=18, pady=(24, 22))

        logo = ctk.CTkFrame(
            marca,
            width=46,
            height=46,
            fg_color=ACENTO,
            corner_radius=13
        )
        logo.pack(anchor="w", pady=(0, 10))
        logo.pack_propagate(False)

        ctk.CTkLabel(
            logo,
            text="SE",
            font=fuente(17, True),
            text_color=ACENTO_TEXTO
        ).pack(expand=True)

        ctk.CTkLabel(
            marca,
            text="SABOR EXPRESS",
            font=fuente(16, True),
            text_color=TEXTO
        ).pack(anchor="w")

        ctk.CTkLabel(
            marca,
            text="Gestión de restaurante",
            font=fuente(10),
            text_color=TEXTO_SUAVE
        ).pack(anchor="w")

        ctk.CTkLabel(
            lateral,
            text="MENÚ PRINCIPAL",
            font=fuente(9, True),
            text_color=TEXTO_SUAVE
        ).pack(anchor="w", padx=22, pady=(0, 6))

        for clave, titulo, _ in PANELES:
            boton = ctk.CTkButton(
                lateral,
                text=titulo,
                anchor="w",
                height=42,
                corner_radius=10,
                fg_color="transparent",
                hover_color=SUPERFICIE_ALT,
                text_color=TEXTO_SUAVE,
                font=fuente(13),
                command=lambda c=clave: self.mostrar_panel(c)
            )
            boton.pack(fill="x", padx=14, pady=3)
            self.botones[clave] = boton

        pie = ctk.CTkFrame(lateral, fg_color="transparent")
        pie.pack(side="bottom", fill="x", padx=18, pady=16)

        ctk.CTkLabel(
            pie,
            text="Proyecto Programación II",
            font=fuente(9),
            text_color=TEXTO_SUAVE
        ).pack(anchor="w")

        ctk.CTkLabel(
            pie,
            text="SQLAlchemy · CustomTkinter",
            font=fuente(9),
            text_color=TEXTO_SUAVE
        ).pack(anchor="w")

    def _crear_paneles(self):
        self.paneles = {
            "inicio": PanelInicio(self.contenido, self),
            "ingredientes": PanelIngredientes(self.contenido, self),
            "menus": PanelMenus(self.contenido, self),
            "clientes": PanelClientes(self.contenido, self),
            "compra": PanelCompra(self.contenido, self),
            "pedidos": PanelPedidos(self.contenido, self),
            "graficos": PanelGraficos(self.contenido, self)
        }

        for panel in self.paneles.values():
            panel.grid(row=0, column=0, sticky="nsew")
            panel.grid_remove()

    def mostrar_panel(self, clave):
        panel = self.paneles.get(clave)

        if panel is None:
            return

        for otro in self.paneles.values():
            otro.grid_remove()

        panel.grid(row=0, column=0, sticky="nsew")

        if hasattr(panel, "on_show"):
            panel.on_show()

        self._marcar_boton(clave)

        for codigo, titulo, subtitulo in PANELES:
            if codigo == clave:
                self.lbl_titulo.configure(text=titulo)
                self.lbl_subtitulo.configure(text=subtitulo)
                break

    def _marcar_boton(self, activo):
        for clave, boton in self.botones.items():
            if clave == activo:
                boton.configure(
                    fg_color=ACENTO,
                    hover_color=ACENTO_HOVER,
                    text_color=ACENTO_TEXTO,
                    font=fuente(13, True)
                )
            else:
                boton.configure(
                    fg_color="transparent",
                    hover_color=SUPERFICIE_ALT,
                    text_color=TEXTO_SUAVE,
                    font=fuente(13)
                )

    def notificar(self, mensaje, tipo="ok"):
        colores = {
            "ok": EXITO,
            "error": PELIGRO,
            "info": INFO
        }

        self.lbl_estado.configure(
            text=f"●  {mensaje}",
            text_color=colores.get(tipo, EXITO)
        )

        if self._despues_notificacion is not None:
            self.after_cancel(self._despues_notificacion)

        self._despues_notificacion = self.after(
            5000, self._limpiar_notificacion
        )

    def _limpiar_notificacion(self):
        self.lbl_estado.configure(
            text="●  Listo.",
            text_color=EXITO
        )
        self._despues_notificacion = None


def ejecutar():
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("dark-blue")
    aplicacion = Aplicacion()
    aplicacion.mainloop()
