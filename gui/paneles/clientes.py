"""Panel de gestión de clientes."""

from tkinter import messagebox

import customtkinter as ctk

from crud.cliente_crud import (
    actualizar_cliente,
    buscar_cliente,
    crear_cliente,
    eliminar_cliente,
    listar_clientes
)
from crud.estadistica_crud import contar_pedidos_por_cliente
from database import SessionLocal
from gui.tema import TEXTO, TEXTO_SUAVE, fuente
from gui.widgets.componentes import (
    Tarjeta,
    boton_peligro,
    boton_primario,
    entrada,
    etiqueta_campo
)
from gui.widgets.tabla import Tabla


class PanelClientes(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.id_actual = None
        self._construir()

    def _construir(self):
        barra = ctk.CTkFrame(self, fg_color="transparent")
        barra.pack(fill="x", pady=(0, 12))

        self.entrada_busqueda = entrada(
            barra,
            "Buscar cliente por nombre o correo...",
            width=340
        )
        self.entrada_busqueda.pack(side="left")
        self.entrada_busqueda.bind(
            "<KeyRelease>", lambda evento: self.refrescar()
        )

        self.lbl_conteo = ctk.CTkLabel(
            barra,
            text="",
            font=fuente(11),
            text_color=TEXTO_SUAVE
        )
        self.lbl_conteo.pack(side="left", padx=12)

        boton_primario(
            barra,
            "+ Nuevo cliente",
            self.nuevo,
            width=150
        ).pack(side="right")

        cuerpo = ctk.CTkFrame(self, fg_color="transparent")
        cuerpo.pack(fill="both", expand=True)
        cuerpo.grid_columnconfigure(0, weight=1)
        cuerpo.grid_rowconfigure(0, weight=1)

        self.tabla = Tabla(
            cuerpo,
            columnas=[
                ("id", "ID", 55, "center"),
                ("nombre", "Nombre", 220),
                ("correo", "Correo electrónico", 280),
                ("pedidos", "Pedidos", 90, "center")
            ],
            al_seleccionar=self._seleccionar
        )
        self.tabla.grid(row=0, column=0, sticky="nsew", padx=(0, 14))

        formulario = Tarjeta(cuerpo, width=340)
        formulario.grid(row=0, column=1, sticky="ns")
        formulario.grid_propagate(False)
        self._construir_formulario(formulario)

    def _construir_formulario(self, formulario):
        contenido = ctk.CTkFrame(formulario, fg_color="transparent")
        contenido.pack(fill="both", expand=True, padx=18, pady=18)

        ctk.CTkLabel(
            contenido,
            text="Datos del cliente",
            font=fuente(15, True),
            text_color=TEXTO
        ).pack(anchor="w", pady=(0, 14))

        etiqueta_campo(contenido, "Nombre completo").pack(anchor="w")
        self.entrada_nombre = entrada(contenido, "Ej: Diego Vásquez")
        self.entrada_nombre.pack(fill="x", pady=(4, 12))

        etiqueta_campo(contenido, "Correo electrónico").pack(anchor="w")
        self.entrada_correo = entrada(contenido, "Ej: diego@correo.cl")
        self.entrada_correo.pack(fill="x", pady=(4, 12))

        ctk.CTkLabel(
            contenido,
            text="El correo debe ser único para cada cliente.",
            font=fuente(10),
            text_color=TEXTO_SUAVE,
            wraplength=290,
            justify="left"
        ).pack(anchor="w")

        botones = ctk.CTkFrame(formulario, fg_color="transparent")
        botones.pack(fill="x", side="bottom", padx=18, pady=(0, 18))

        self.btn_guardar = boton_primario(
            botones,
            "Guardar cliente",
            self.guardar
        )
        self.btn_guardar.pack(fill="x", pady=(0, 8))

        self.btn_eliminar = boton_peligro(
            botones,
            "Eliminar",
            self.eliminar
        )
        self.btn_eliminar.pack(fill="x")
        self.btn_eliminar.configure(state="disabled")

    def on_show(self):
        self.refrescar()

    def refrescar(self):
        texto = self.entrada_busqueda.get().strip().lower()

        with SessionLocal() as db:
            clientes = listar_clientes(db)
            conteo = contar_pedidos_por_cliente(db)
            filas = []
            ids = []

            for cliente in clientes:
                if texto and (
                    texto not in cliente.nombre.lower()
                    and texto not in cliente.correo.lower()
                ):
                    continue

                filas.append((
                    cliente.id,
                    cliente.nombre,
                    cliente.correo,
                    conteo.get(cliente.id, 0)
                ))
                ids.append(cliente.id)

        self.tabla.cargar(filas, ids=ids)
        self.lbl_conteo.configure(text=f"{len(filas)} cliente(s)")

    def _seleccionar(self):
        id_cliente = self.tabla.seleccion_id()

        if id_cliente is None:
            return

        with SessionLocal() as db:
            try:
                cliente = buscar_cliente(db, id_cliente)
            except ValueError:
                return

            datos = (cliente.nombre, cliente.correo)

        nombre, correo = datos
        self.id_actual = id_cliente

        self.entrada_nombre.delete(0, "end")
        self.entrada_nombre.insert(0, nombre)
        self.entrada_correo.delete(0, "end")
        self.entrada_correo.insert(0, correo)

        self.btn_guardar.configure(text="Actualizar cliente")
        self.btn_eliminar.configure(state="normal")

    def guardar(self):
        nombre = self.entrada_nombre.get()
        correo = self.entrada_correo.get()

        if not nombre.strip() or not correo.strip():
            messagebox.showerror(
                "Datos incompletos",
                "El nombre y el correo son obligatorios.",
                parent=self.winfo_toplevel()
            )
            return

        try:
            with SessionLocal() as db:
                nombre_normalizado = nombre.strip().lower()
                duplicado = next(
                    (
                        item for item in listar_clientes(db)
                        if item.nombre.strip().lower() == nombre_normalizado
                        and item.id != self.id_actual
                    ),
                    None
                )

                if duplicado is not None:
                    raise ValueError(
                        "Ya existe un cliente con ese nombre."
                    )

                if self.id_actual is None:
                    crear_cliente(db, nombre, correo)
                    mensaje = "Cliente creado correctamente."
                else:
                    actualizar_cliente(
                        db, self.id_actual, nombre, correo
                    )
                    mensaje = "Cliente actualizado correctamente."
        except ValueError as error:
            messagebox.showerror(
                "No se pudo guardar",
                str(error),
                parent=self.winfo_toplevel()
            )
            return
        except Exception as error:
            messagebox.showerror(
                "Error inesperado",
                f"No se pudo guardar el cliente: {error}",
                parent=self.winfo_toplevel()
            )
            return

        self.app.notificar(mensaje)
        self.nuevo()
        self.refrescar()

    def eliminar(self):
        if self.id_actual is None:
            return

        confirmar = messagebox.askyesno(
            "Confirmar eliminación",
            "¿Eliminar este cliente?",
            parent=self.winfo_toplevel()
        )

        if not confirmar:
            return

        try:
            with SessionLocal() as db:
                eliminar_cliente(db, self.id_actual)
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
                f"No se pudo eliminar el cliente: {error}",
                parent=self.winfo_toplevel()
            )
            return

        self.app.notificar("Cliente eliminado correctamente.")
        self.nuevo()
        self.refrescar()

    def nuevo(self):
        self.id_actual = None

        self.entrada_nombre.delete(0, "end")
        self.entrada_correo.delete(0, "end")

        self.btn_guardar.configure(text="Guardar cliente")
        self.btn_eliminar.configure(state="disabled")
        self.tabla.quitar_seleccion()
