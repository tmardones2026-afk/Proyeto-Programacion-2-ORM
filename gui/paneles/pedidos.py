"""Panel de gestión de pedidos."""

from tkinter import messagebox

import customtkinter as ctk

from boleta import generar_boleta
from crud.cliente_crud import listar_clientes
from crud.estadistica_crud import (
    eliminar_pedido_completo,
    listar_pedidos_detallados
)
from crud.pedido_crud import buscar_pedido
from database import SessionLocal
from gui.tema import TEXTO_SUAVE, fuente
from gui.utilidades import formato_clp, formato_fecha
from gui.widgets.ventana_boleta import VentanaBoleta
from gui.widgets.ventana_pedido import VentanaEditarPedido
from gui.widgets.componentes import (
    boton_peligro,
    boton_primario,
    boton_secundario,
    combo,
    entrada
)
from gui.widgets.tabla import Tabla


class PanelPedidos(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.mapa_clientes = {"Todos los clientes": None}
        self._construir()

    def _construir(self):
        barra = ctk.CTkFrame(self, fg_color="transparent")
        barra.pack(fill="x", pady=(0, 12))

        self.combo_cliente = combo(
            barra,
            ["Todos los clientes"],
            width=260
        )
        self.combo_cliente.pack(side="left")
        self.combo_cliente.configure(
            command=lambda valor: self.refrescar()
        )

        self.entrada_busqueda = entrada(
            barra,
            "Buscar por cliente o descripción...",
            width=280
        )
        self.entrada_busqueda.pack(side="left", padx=10)
        self.entrada_busqueda.bind(
            "<KeyRelease>", lambda evento: self.refrescar()
        )

        boton_secundario(
            barra,
            "Actualizar",
            self.on_show,
            width=110
        ).pack(side="right")

        boton_peligro(
            barra,
            "Eliminar",
            self._eliminar,
            width=110
        ).pack(side="right", padx=8)

        boton_primario(
            barra,
            "Ver boleta",
            self._ver_detalle,
            width=120
        ).pack(side="right")

        boton_secundario(
            barra,
            "Editar",
            self._editar,
            width=100
        ).pack(side="right", padx=8)

        self.tabla = Tabla(
            self,
            columnas=[
                ("id", "N°", 60, "center"),
                ("cliente", "Cliente", 170),
                ("descripcion", "Descripción", 260),
                ("fecha", "Fecha", 140),
                ("menus", "Menús", 70, "center"),
                ("total", "Total", 110, "e")
            ],
            al_doble_clic=self._ver_detalle
        )
        self.tabla.pack(fill="both", expand=True)

        self.lbl_resumen = ctk.CTkLabel(
            self,
            text="",
            font=fuente(11),
            text_color=TEXTO_SUAVE
        )
        self.lbl_resumen.pack(anchor="w", pady=(8, 0))

    def on_show(self):
        self._cargar_filtro()
        self.refrescar()

    def _cargar_filtro(self):
        seleccion_actual = self.combo_cliente.get()

        with SessionLocal() as db:
            clientes = listar_clientes(db)
            datos = [
                (cliente.id, cliente.nombre) for cliente in clientes
            ]

        self.mapa_clientes = {"Todos los clientes": None}
        valores = ["Todos los clientes"]

        for cliente_id, nombre in datos:
            texto = f"{nombre} (#{cliente_id})"
            self.mapa_clientes[texto] = cliente_id
            valores.append(texto)

        self.combo_cliente.configure(values=valores)
        seleccion = (
            seleccion_actual
            if seleccion_actual in valores
            else "Todos los clientes"
        )
        self.combo_cliente.set(seleccion)

    def refrescar(self):
        texto = self.entrada_busqueda.get().strip().lower()
        cliente_id = self.mapa_clientes.get(self.combo_cliente.get())

        with SessionLocal() as db:
            pedidos = listar_pedidos_detallados(db, cliente_id)

        filtrados = []

        for pedido in pedidos:
            descripcion = pedido["descripcion"] or ""

            if texto and (
                texto not in pedido["cliente"].lower()
                and texto not in descripcion.lower()
                and texto not in str(pedido["id"])
            ):
                continue

            filtrados.append(pedido)

        filas = [
            (
                pedido["id"],
                pedido["cliente"],
                pedido["descripcion"] or "",
                formato_fecha(pedido["fecha"]),
                pedido["cantidad_menus"],
                formato_clp(pedido["total"])
            )
            for pedido in filtrados
        ]
        ids = [pedido["id"] for pedido in filtrados]

        self.tabla.cargar(filas, ids=ids)

        total = sum(pedido["total"] for pedido in filtrados)
        self.lbl_resumen.configure(
            text=(
                f"{len(filtrados)} pedido(s) — "
                f"Total {formato_clp(total)}"
            )
        )

    def _editar(self):
        id_pedido = self.tabla.seleccion_id()

        if id_pedido is None:
            messagebox.showinfo(
                "Selecciona un pedido",
                "Elige un pedido de la tabla para editarlo.",
                parent=self.winfo_toplevel()
            )
            return

        try:
            with SessionLocal() as db:
                pedido = buscar_pedido(db, id_pedido)
                datos = {
                    "id": pedido.id,
                    "cliente_id": pedido.cliente_id,
                    "descripcion": pedido.descripcion,
                    "total": pedido.total,
                    "cantidad_menus": pedido.cantidad_menus,
                    "fecha": pedido.fecha_creacion
                }
                clientes = [
                    (cliente.id, cliente.nombre, cliente.correo)
                    for cliente in listar_clientes(db)
                ]
        except ValueError as error:
            messagebox.showerror(
                "Pedido no encontrado",
                str(error),
                parent=self.winfo_toplevel()
            )
            self.refrescar()
            return
        except Exception as error:
            messagebox.showerror(
                "Error inesperado",
                f"No se pudo cargar el pedido: {error}",
                parent=self.winfo_toplevel()
            )
            return

        VentanaEditarPedido(
            self.winfo_toplevel(),
            datos,
            clientes,
            lambda: self._pedido_actualizado(id_pedido)
        )

    def _pedido_actualizado(self, id_pedido):
        self.app.notificar(f"Pedido #{id_pedido} actualizado.")
        self.refrescar()

    def _ver_detalle(self):
        id_pedido = self.tabla.seleccion_id()

        if id_pedido is None:
            messagebox.showinfo(
                "Selecciona un pedido",
                "Elige un pedido de la tabla para ver su boleta.",
                parent=self.winfo_toplevel()
            )
            return

        try:
            with SessionLocal() as db:
                texto = generar_boleta(db, id_pedido)
        except ValueError as error:
            messagebox.showerror(
                "Pedido no encontrado",
                str(error),
                parent=self.winfo_toplevel()
            )
            self.refrescar()
            return
        except Exception as error:
            messagebox.showerror(
                "Error inesperado",
                f"No se pudo generar la boleta: {error}",
                parent=self.winfo_toplevel()
            )
            self.refrescar()
            return

        VentanaBoleta(self.winfo_toplevel(), texto, copia=True)

    def _eliminar(self):
        id_pedido = self.tabla.seleccion_id()

        if id_pedido is None:
            messagebox.showinfo(
                "Selecciona un pedido",
                "Elige un pedido de la tabla para eliminarlo.",
                parent=self.winfo_toplevel()
            )
            return

        confirmar = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Eliminar el pedido #{id_pedido}? Esta acción no se "
            "puede deshacer.",
            parent=self.winfo_toplevel()
        )

        if not confirmar:
            return

        try:
            with SessionLocal() as db:
                eliminar_pedido_completo(db, id_pedido)
        except ValueError as error:
            messagebox.showerror(
                "No se pudo eliminar",
                str(error),
                parent=self.winfo_toplevel()
            )
            return
        except Exception as error:
            messagebox.showerror(
                "Error inesperado",
                f"No se pudo eliminar el pedido: {error}",
                parent=self.winfo_toplevel()
            )
            return

        self.app.notificar(f"Pedido #{id_pedido} eliminado.")
        self.refrescar()
