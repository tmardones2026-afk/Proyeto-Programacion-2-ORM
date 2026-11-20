"""Panel de resumen general."""

import customtkinter as ctk

from crud.estadistica_crud import (
    listar_pedidos_detallados,
    resumen_general
)
from database import SessionLocal
from gui.tema import (
    ACENTO,
    ADVERTENCIA,
    BORDE,
    EXITO,
    INFO,
    PELIGRO,
    SUPERFICIE_ALT,
    TEXTO,
    TEXTO_SUAVE,
    fuente
)
from gui.utilidades import (
    fecha_larga,
    formato_clp,
    formato_fecha,
    formato_numero
)
from gui.widgets.componentes import (
    Tarjeta,
    TarjetaEstadistica,
    boton_primario,
    boton_secundario
)
from gui.widgets.tabla import Tabla
from models import Ingrediente


class PanelInicio(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.tarjetas = {}
        self._construir()

    def _construir(self):
        banner = Tarjeta(self)
        banner.pack(fill="x", pady=(0, 14))

        izquierda = ctk.CTkFrame(banner, fg_color="transparent")
        izquierda.pack(
            side="left",
            fill="both",
            expand=True,
            padx=22,
            pady=20
        )

        ctk.CTkLabel(
            izquierda,
            text="¡Hola de nuevo!",
            font=fuente(20, True),
            text_color=TEXTO
        ).pack(anchor="w")

        ctk.CTkLabel(
            izquierda,
            text=fecha_larga(),
            font=fuente(11),
            text_color=ACENTO
        ).pack(anchor="w", pady=(2, 8))

        ctk.CTkLabel(
            izquierda,
            text=(
                "Administra ingredientes, menús, clientes y pedidos "
                "desde un solo lugar."
            ),
            font=fuente(12),
            text_color=TEXTO_SUAVE
        ).pack(anchor="w")

        derecha = ctk.CTkFrame(banner, fg_color="transparent")
        derecha.pack(side="right", padx=22, pady=20)

        boton_primario(
            derecha,
            "Nueva compra",
            lambda: self.app.mostrar_panel("compra"),
            width=150
        ).pack(pady=(0, 8))

        boton_secundario(
            derecha,
            "Ver estadísticas",
            lambda: self.app.mostrar_panel("graficos"),
            width=150
        ).pack()

        fila = ctk.CTkFrame(self, fg_color="transparent")
        fila.pack(fill="x", pady=(0, 14))

        definicion = [
            ("clientes", "Clientes", ACENTO),
            ("menus", "Menús", INFO),
            ("ingredientes", "Ingredientes", EXITO),
            ("pedidos", "Pedidos", ADVERTENCIA),
            ("ventas", "Ventas totales", PELIGRO)
        ]

        for indice, (clave, titulo, color) in enumerate(definicion):
            fila.grid_columnconfigure(
                indice, weight=1, uniform="tarjetas"
            )
            tarjeta = TarjetaEstadistica(fila, titulo, "0", "", color)
            tarjeta.grid(
                row=0,
                column=indice,
                sticky="nsew",
                padx=(0 if indice == 0 else 10, 0)
            )
            self.tarjetas[clave] = tarjeta

        inferior = ctk.CTkFrame(self, fg_color="transparent")
        inferior.pack(fill="both", expand=True)
        inferior.grid_columnconfigure(0, weight=1)
        inferior.grid_rowconfigure(0, weight=1)

        recientes = Tarjeta(inferior)
        recientes.grid(row=0, column=0, sticky="nsew", padx=(0, 14))

        ctk.CTkLabel(
            recientes,
            text="Pedidos recientes",
            font=fuente(14, True),
            text_color=TEXTO
        ).pack(anchor="w", padx=18, pady=(14, 8))

        self.tabla = Tabla(
            recientes,
            columnas=[
                ("id", "N°", 60, "center"),
                ("cliente", "Cliente", 170),
                ("fecha", "Fecha", 140),
                ("menus", "Menús", 70, "center"),
                ("total", "Total", 110, "e")
            ],
            altura=6
        )
        self.tabla.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        stock = Tarjeta(inferior, width=320)
        stock.grid(row=0, column=1, sticky="ns")
        stock.grid_propagate(False)

        ctk.CTkLabel(
            stock,
            text="Stock bajo",
            font=fuente(14, True),
            text_color=TEXTO
        ).pack(anchor="w", padx=18, pady=(14, 2))

        ctk.CTkLabel(
            stock,
            text="Ingredientes con 5 unidades o menos",
            font=fuente(10),
            text_color=TEXTO_SUAVE
        ).pack(anchor="w", padx=18, pady=(0, 8))

        self.lista_stock = ctk.CTkScrollableFrame(
            stock,
            fg_color="transparent"
        )
        self.lista_stock.pack(fill="both", expand=True, padx=8, pady=(0, 8))

    def on_show(self):
        with SessionLocal() as db:
            resumen = resumen_general(db)
            pedidos = listar_pedidos_detallados(db)[:6]
            ingredientes = (
                db.query(Ingrediente)
                .order_by(Ingrediente.cantidad)
                .all()
            )
            bajo = [
                (item.nombre, item.cantidad, item.unidad_medida)
                for item in ingredientes
                if item.cantidad <= 5
            ][:8]

        self.tarjetas["clientes"].actualizar(
            resumen["clientes"], "registrados"
        )
        self.tarjetas["menus"].actualizar(
            resumen["menus"], "disponibles"
        )
        self.tarjetas["ingredientes"].actualizar(
            resumen["ingredientes"], "en inventario"
        )
        self.tarjetas["pedidos"].actualizar(
            resumen["pedidos"], f"{resumen['pedidos_hoy']} registrados hoy"
        )
        self.tarjetas["ventas"].actualizar(
            formato_clp(resumen["ventas"]),
            f"Ticket promedio {formato_clp(resumen['ticket_promedio'])}"
        )

        filas = [
            (
                pedido["id"],
                pedido["cliente"],
                formato_fecha(pedido["fecha"]),
                pedido["cantidad_menus"],
                formato_clp(pedido["total"])
            )
            for pedido in pedidos
        ]
        self.tabla.cargar(filas, ids=[p["id"] for p in pedidos])

        for widget in self.lista_stock.winfo_children():
            widget.destroy()

        if not bajo:
            ctk.CTkLabel(
                self.lista_stock,
                text="Todo el inventario está sobre el mínimo.",
                font=fuente(11),
                text_color=TEXTO_SUAVE,
                wraplength=260,
                justify="left"
            ).pack(anchor="w", padx=8, pady=8)
            return

        for nombre, cantidad, unidad in bajo:
            fila_stock = ctk.CTkFrame(
                self.lista_stock,
                fg_color=SUPERFICIE_ALT,
                corner_radius=8,
                border_width=1,
                border_color=BORDE
            )
            fila_stock.pack(fill="x", padx=4, pady=3)

            ctk.CTkLabel(
                fila_stock,
                text=nombre,
                font=fuente(11, True),
                text_color=TEXTO
            ).pack(side="left", padx=10, pady=6)

            ctk.CTkLabel(
                fila_stock,
                text=f"{formato_numero(cantidad)} {unidad}",
                font=fuente(10),
                text_color=ADVERTENCIA
            ).pack(side="right", padx=10, pady=6)
