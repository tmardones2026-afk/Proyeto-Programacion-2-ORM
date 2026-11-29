"""Panel de compra: carrito, boleta y registro del pedido."""

from tkinter import messagebox

import customtkinter as ctk

from boleta import generar_boleta
from compra import confirmar_compra
from crud.cliente_crud import listar_clientes
from crud.menu_crud import listar_menus
from database import SessionLocal
from gui.tema import ACENTO, TEXTO, TEXTO_SUAVE, fuente
from gui.utilidades import formato_clp, parse_numero
from gui.widgets.ventana_boleta import VentanaBoleta
from gui.widgets.componentes import (
    Tarjeta,
    boton_peligro,
    boton_primario,
    boton_secundario,
    combo,
    entrada,
    etiqueta_campo
)
from gui.widgets.tabla import Tabla


class PanelCompra(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.carrito = []
        self.mapa_clientes = {}
        self.mapa_menus = {}
        self._construir()

    def _construir(self):
        superior = Tarjeta(self)
        superior.pack(fill="x", pady=(0, 14))

        fila = ctk.CTkFrame(superior, fg_color="transparent")
        fila.pack(fill="x", padx=18, pady=14)

        etiqueta_campo(
            fila, "Cliente que realiza el pedido"
        ).pack(anchor="w")

        subfila = ctk.CTkFrame(fila, fg_color="transparent")
        subfila.pack(fill="x", pady=(6, 0))

        self.combo_cliente = combo(
            subfila,
            ["Sin clientes registrados"],
            width=380
        )
        self.combo_cliente.pack(side="left")

        boton_secundario(
            subfila,
            "Actualizar listas",
            self.on_show,
            width=150
        ).pack(side="left", padx=10)

        self.lbl_cliente_info = ctk.CTkLabel(
            subfila,
            text="",
            font=fuente(11),
            text_color=TEXTO_SUAVE
        )
        self.lbl_cliente_info.pack(side="left", padx=8)

        cuerpo = ctk.CTkFrame(self, fg_color="transparent")
        cuerpo.pack(fill="both", expand=True, pady=(0, 14))
        cuerpo.grid_columnconfigure(1, weight=1)
        cuerpo.grid_rowconfigure(0, weight=1)

        izquierda = Tarjeta(cuerpo, width=340)
        izquierda.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        izquierda.grid_propagate(False)
        self._construir_selector(izquierda)

        derecha = Tarjeta(cuerpo)
        derecha.grid(row=0, column=1, sticky="nsew")
        self._construir_carrito(derecha)

        resumen = Tarjeta(self)
        resumen.pack(fill="x")

        fila_total = ctk.CTkFrame(resumen, fg_color="transparent")
        fila_total.pack(fill="x", padx=20, pady=14)

        bloque = ctk.CTkFrame(fila_total, fg_color="transparent")
        bloque.pack(side="left")

        ctk.CTkLabel(
            bloque,
            text="TOTAL DEL PEDIDO",
            font=fuente(10, True),
            text_color=TEXTO_SUAVE
        ).pack(anchor="w")

        self.lbl_total = ctk.CTkLabel(
            bloque,
            text="$0",
            font=fuente(26, True),
            text_color=ACENTO
        )
        self.lbl_total.pack(anchor="w")

        self.lbl_resumen = ctk.CTkLabel(
            bloque,
            text="Sin productos en el carrito",
            font=fuente(11),
            text_color=TEXTO_SUAVE
        )
        self.lbl_resumen.pack(anchor="w")

        self.btn_boleta = boton_primario(
            fila_total,
            "Generar boleta y guardar pedido",
            self._generar_boleta,
            width=280,
            height=44
        )
        self.btn_boleta.pack(side="right")

    def _construir_selector(self, tarjeta):
        ctk.CTkLabel(
            tarjeta,
            text="Agregar menú",
            font=fuente(15, True),
            text_color=TEXTO
        ).pack(anchor="w", padx=18, pady=(16, 10))

        etiqueta_campo(tarjeta, "Menú disponible").pack(
            anchor="w", padx=18
        )

        self.combo_menu = combo(
            tarjeta,
            ["Sin menús registrados"]
        )
        self.combo_menu.pack(fill="x", padx=18, pady=(4, 10))
        self.combo_menu.configure(command=self._cambiar_menu)

        self.lbl_precio = ctk.CTkLabel(
            tarjeta,
            text="Precio: —",
            font=fuente(13, True),
            text_color=ACENTO
        )
        self.lbl_precio.pack(anchor="w", padx=18, pady=(0, 10))

        etiqueta_campo(tarjeta, "Cantidad").pack(anchor="w", padx=18)

        self.entrada_cantidad = entrada(tarjeta, "1")
        self.entrada_cantidad.insert(0, "1")
        self.entrada_cantidad.pack(
            fill="x", padx=18, pady=(4, 14)
        )

        self.btn_agregar = boton_primario(
            tarjeta,
            "Agregar al carrito",
            self._agregar_al_carrito
        )
        self.btn_agregar.pack(fill="x", padx=18, pady=(0, 10))

        ctk.CTkLabel(
            tarjeta,
            text=(
                "Selecciona un menú y la cantidad. Puedes agregar "
                "varios menús antes de generar la boleta."
            ),
            font=fuente(10),
            text_color=TEXTO_SUAVE,
            wraplength=290,
            justify="left"
        ).pack(anchor="w", padx=18)

    def _construir_carrito(self, tarjeta):
        encabezado = ctk.CTkFrame(tarjeta, fg_color="transparent")
        encabezado.pack(fill="x", padx=18, pady=(16, 10))

        ctk.CTkLabel(
            encabezado,
            text="Carrito de compra",
            font=fuente(15, True),
            text_color=TEXTO
        ).pack(side="left")

        self.lbl_items = ctk.CTkLabel(
            encabezado,
            text="0 productos",
            font=fuente(11),
            text_color=TEXTO_SUAVE
        )
        self.lbl_items.pack(side="right")

        self.tabla_carrito = Tabla(
            tarjeta,
            columnas=[
                ("menu", "Menú", 220),
                ("precio", "P. unitario", 110, "e"),
                ("cantidad", "Cant.", 70, "center"),
                ("subtotal", "Subtotal", 110, "e")
            ],
            altura=8
        )
        self.tabla_carrito.pack(
            fill="both", expand=True, padx=14, pady=(0, 10)
        )

        acciones = ctk.CTkFrame(tarjeta, fg_color="transparent")
        acciones.pack(fill="x", padx=18, pady=(0, 14))

        boton_secundario(
            acciones,
            "Quitar seleccionado",
            self._quitar,
            width=170
        ).pack(side="left")

        boton_peligro(
            acciones,
            "Vaciar carrito",
            self._vaciar,
            width=130
        ).pack(side="left", padx=10)

    def on_show(self):
        cliente_actual = self.combo_cliente.get()
        menu_actual = self.combo_menu.get()

        with SessionLocal() as db:
            clientes = listar_clientes(db)
            menus = listar_menus(db)
            datos_clientes = [
                (cliente.id, cliente.nombre, cliente.correo)
                for cliente in clientes
            ]
            datos_menus = [
                (menu.id, menu.nombre, menu.precio)
                for menu in menus
            ]

        self.mapa_clientes = {}
        valores_clientes = []

        for cliente_id, nombre, correo in datos_clientes:
            texto = f"{nombre} — {correo}"
            self.mapa_clientes[texto] = cliente_id
            valores_clientes.append(texto)

        if valores_clientes:
            self.combo_cliente.configure(values=valores_clientes)
            seleccion = (
                cliente_actual
                if cliente_actual in valores_clientes
                else valores_clientes[0]
            )
            self.combo_cliente.set(seleccion)
            self.lbl_cliente_info.configure(
                text=f"{len(valores_clientes)} cliente(s) disponible(s)"
            )
        else:
            self.combo_cliente.configure(
                values=["Sin clientes registrados"]
            )
            self.combo_cliente.set("Sin clientes registrados")
            self.lbl_cliente_info.configure(
                text="Registra clientes en el panel de Clientes"
            )

        self.mapa_menus = {}
        valores_menus = []

        for menu_id, nombre, precio in datos_menus:
            texto = f"{nombre} — {formato_clp(precio)}"
            self.mapa_menus[texto] = {
                "id": menu_id,
                "nombre": nombre,
                "precio": precio
            }
            valores_menus.append(texto)

        if valores_menus:
            self.combo_menu.configure(values=valores_menus)
            seleccion = (
                menu_actual
                if menu_actual in valores_menus
                else valores_menus[0]
            )
            self.combo_menu.set(seleccion)
            self.btn_agregar.configure(state="normal")
            self._cambiar_menu(seleccion)
        else:
            self.combo_menu.configure(values=["Sin menús registrados"])
            self.combo_menu.set("Sin menús registrados")
            self.lbl_precio.configure(text="Precio: —")
            self.btn_agregar.configure(state="disabled")

        menus_vigentes = {
            menu_id: (nombre, precio)
            for menu_id, nombre, precio in datos_menus
        }
        self.carrito = [
            {
                "id": item["id"],
                "nombre": menus_vigentes[item["id"]][0],
                "precio": menus_vigentes[item["id"]][1],
                "cantidad": item["cantidad"]
            }
            for item in self.carrito
            if item["id"] in menus_vigentes
        ]

        self._refrescar_carrito()

    def _cambiar_menu(self, texto=None):
        texto = texto or self.combo_menu.get()
        datos = self.mapa_menus.get(texto)

        if datos is None:
            self.lbl_precio.configure(text="Precio: —")
            return

        self.lbl_precio.configure(
            text=f"Precio unitario: {formato_clp(datos['precio'])}"
        )

    def _agregar_al_carrito(self):
        datos = self.mapa_menus.get(self.combo_menu.get())

        if datos is None:
            messagebox.showwarning(
                "Sin menús",
                "Primero registra menús en el panel de Menús.",
                parent=self.winfo_toplevel()
            )
            return

        try:
            cantidad_num = parse_numero(self.entrada_cantidad.get())
        except ValueError as error:
            messagebox.showerror(
                "Cantidad inválida",
                str(error),
                parent=self.winfo_toplevel()
            )
            return

        if cantidad_num != int(cantidad_num) or cantidad_num <= 0:
            messagebox.showerror(
                "Cantidad inválida",
                "La cantidad debe ser un número entero mayor que cero.",
                parent=self.winfo_toplevel()
            )
            return

        cantidad = int(cantidad_num)

        for item in self.carrito:
            if item["id"] == datos["id"]:
                item["cantidad"] += cantidad
                break
        else:
            self.carrito.append({
                "id": datos["id"],
                "nombre": datos["nombre"],
                "precio": datos["precio"],
                "cantidad": cantidad
            })

        self.entrada_cantidad.delete(0, "end")
        self.entrada_cantidad.insert(0, "1")
        self._refrescar_carrito()

    def _quitar(self):
        id_menu = self.tabla_carrito.seleccion_id()

        if id_menu is None:
            return

        self.carrito = [
            item for item in self.carrito if item["id"] != id_menu
        ]
        self._refrescar_carrito()

    def _vaciar(self):
        if not self.carrito:
            return

        confirmar = messagebox.askyesno(
            "Vaciar carrito",
            "¿Quitar todos los menús del carrito?",
            parent=self.winfo_toplevel()
        )

        if not confirmar:
            return

        self.carrito = []
        self._refrescar_carrito()

    def _refrescar_carrito(self):
        filas = [
            (
                item["nombre"],
                formato_clp(item["precio"]),
                item["cantidad"],
                formato_clp(item["precio"] * item["cantidad"])
            )
            for item in self.carrito
        ]
        ids = [item["id"] for item in self.carrito]
        self.tabla_carrito.cargar(filas, ids=ids)

        total = sum(
            item["precio"] * item["cantidad"] for item in self.carrito
        )
        unidades = sum(item["cantidad"] for item in self.carrito)

        self.lbl_total.configure(text=formato_clp(total))
        self.lbl_items.configure(text=f"{unidades} producto(s)")

        if self.carrito:
            self.lbl_resumen.configure(
                text=(
                    f"{len(self.carrito)} menú(s) distinto(s) "
                    "en el carrito"
                )
            )
            self.btn_boleta.configure(state="normal")
        else:
            self.lbl_resumen.configure(
                text="Sin productos en el carrito"
            )
            self.btn_boleta.configure(state="disabled")

    def _generar_boleta(self):
        if not self.carrito:
            messagebox.showwarning(
                "Carrito vacío",
                "Agrega al menos un menú antes de generar la boleta.",
                parent=self.winfo_toplevel()
            )
            return

        cliente_id = self.mapa_clientes.get(self.combo_cliente.get())

        if cliente_id is None:
            messagebox.showerror(
                "Cliente requerido",
                "Selecciona un cliente registrado para el pedido.",
                parent=self.winfo_toplevel()
            )
            return

        total = sum(
            item["precio"] * item["cantidad"] for item in self.carrito
        )

        confirmar = messagebox.askyesno(
            "Confirmar pedido",
            f"¿Registrar el pedido por {formato_clp(total)}?",
            parent=self.winfo_toplevel()
        )

        if not confirmar:
            return

        carrito = {
            item["id"]: item["cantidad"] for item in self.carrito
        }

        try:
            with SessionLocal() as db:
                pedido = confirmar_compra(db, cliente_id, carrito)
                pedido_id = pedido.id
                texto = generar_boleta(db, pedido_id)
        except ValueError as error:
            messagebox.showerror(
                "No se pudo registrar el pedido",
                str(error),
                parent=self.winfo_toplevel()
            )
            return
        except Exception as error:
            messagebox.showerror(
                "Error inesperado",
                f"No se pudo registrar el pedido: {error}",
                parent=self.winfo_toplevel()
            )
            return

        VentanaBoleta(self.winfo_toplevel(), texto)

        self.carrito = []
        self._refrescar_carrito()
        self.app.notificar(
            f"Pedido #{pedido_id} registrado correctamente."
        )
