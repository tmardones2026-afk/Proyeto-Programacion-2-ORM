"""Panel de gestión de menús."""

from tkinter import messagebox

import customtkinter as ctk

from crud.ingrediente_crud import listar_ingredientes
from crud.menu_crud import (
    actualizar_menu,
    crear_menu,
    eliminar_menu,
    listar_menus,
    obtener_menu_por_id,
    reemplazar_ingredientes_menu
)
from database import SessionLocal
from gui.tema import (
    BORDE,
    SUPERFICIE_ALT,
    TEXTO,
    TEXTO_SUAVE,
    fuente
)
from gui.utilidades import (
    formato_clp,
    formato_numero,
    parse_numero,
    parse_precio
)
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


class PanelMenus(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.id_actual = None
        self.ingredientes_menu = []
        self.mapa_ingredientes = {}
        self._construir()

    def _construir(self):
        barra = ctk.CTkFrame(self, fg_color="transparent")
        barra.pack(fill="x", pady=(0, 12))

        self.entrada_busqueda = entrada(
            barra,
            "Buscar menú por nombre o descripción...",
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
            "+ Nuevo menú",
            self.nuevo,
            width=140
        ).pack(side="right")

        cuerpo = ctk.CTkFrame(self, fg_color="transparent")
        cuerpo.pack(fill="both", expand=True)
        cuerpo.grid_columnconfigure(0, weight=1)
        cuerpo.grid_rowconfigure(0, weight=1)

        self.tabla = Tabla(
            cuerpo,
            columnas=[
                ("id", "ID", 50, "center"),
                ("nombre", "Nombre", 170),
                ("descripcion", "Descripción", 240),
                ("precio", "Precio", 100, "e"),
                ("ingredientes", "Ingredientes", 90, "center")
            ],
            al_seleccionar=self._seleccionar
        )
        self.tabla.grid(row=0, column=0, sticky="nsew", padx=(0, 14))

        formulario = Tarjeta(cuerpo, width=440)
        formulario.grid(row=0, column=1, sticky="ns")
        formulario.grid_propagate(False)
        self._construir_formulario(formulario)

    def _construir_formulario(self, formulario):
        contenido = ctk.CTkScrollableFrame(
            formulario,
            fg_color="transparent"
        )
        contenido.pack(fill="both", expand=True, padx=10, pady=(10, 0))

        ctk.CTkLabel(
            contenido,
            text="Datos del menú",
            font=fuente(15, True),
            text_color=TEXTO
        ).pack(anchor="w", pady=(0, 10))

        etiqueta_campo(contenido, "Nombre").pack(anchor="w")
        self.entrada_nombre = entrada(contenido, "Ej: Completo Italiano")
        self.entrada_nombre.pack(fill="x", pady=(4, 8))

        etiqueta_campo(contenido, "Descripción").pack(anchor="w")
        self.entrada_descripcion = ctk.CTkTextbox(
            contenido,
            height=56,
            fg_color=SUPERFICIE_ALT,
            border_color=BORDE,
            border_width=1,
            corner_radius=9,
            text_color=TEXTO,
            font=fuente(12)
        )
        self.entrada_descripcion.pack(fill="x", pady=(4, 8))

        etiqueta_campo(contenido, "Precio (CLP)").pack(anchor="w")
        self.entrada_precio = entrada(contenido, "Ej: 3500")
        self.entrada_precio.pack(fill="x", pady=(4, 10))

        ctk.CTkLabel(
            contenido,
            text="Ingredientes del menú",
            font=fuente(11, True),
            text_color=TEXTO_SUAVE
        ).pack(anchor="w", pady=(0, 6))

        fila_ingrediente = ctk.CTkFrame(
            contenido,
            fg_color="transparent"
        )
        fila_ingrediente.pack(fill="x", pady=(0, 6))

        self.combo_ingrediente = combo(
            fila_ingrediente,
            ["Sin ingredientes"]
        )
        self.combo_ingrediente.pack(side="left", fill="x", expand=True)

        self.entrada_cantidad_ing = entrada(
            fila_ingrediente,
            "Cant.",
            width=64
        )
        self.entrada_cantidad_ing.pack(side="left", padx=6)

        self.btn_agregar_ing = boton_secundario(
            fila_ingrediente,
            "Agregar",
            self._agregar_ingrediente,
            width=78
        )
        self.btn_agregar_ing.pack(side="left")

        self.tabla_ingredientes = Tabla(
            contenido,
            columnas=[
                ("nombre", "Ingrediente", 150),
                ("unidad", "Unidad", 80),
                ("cantidad", "Cantidad", 70, "e")
            ],
            altura=3
        )
        self.tabla_ingredientes.pack(fill="x", pady=(0, 6))

        boton_peligro(
            contenido,
            "Quitar ingrediente seleccionado",
            self._quitar_ingrediente
        ).pack(fill="x")

        botones = ctk.CTkFrame(formulario, fg_color="transparent")
        botones.pack(fill="x", side="bottom", padx=18, pady=(8, 18))

        self.btn_guardar = boton_primario(
            botones,
            "Guardar menú",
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
        self._cargar_ingredientes_disponibles()
        self.refrescar()

    def refrescar(self):
        texto = self.entrada_busqueda.get().strip().lower()

        with SessionLocal() as db:
            menus = listar_menus(db)
            filas = []
            ids = []

            for menu in menus:
                if texto and (
                    texto not in menu.nombre.lower()
                    and texto not in menu.descripcion.lower()
                ):
                    continue

                filas.append((
                    menu.id,
                    menu.nombre,
                    menu.descripcion,
                    formato_clp(menu.precio),
                    len(menu.ingredientes)
                ))
                ids.append(menu.id)

        self.tabla.cargar(filas, ids=ids)
        self.lbl_conteo.configure(text=f"{len(filas)} menú(es)")

    def _cargar_ingredientes_disponibles(self):
        with SessionLocal() as db:
            ingredientes = listar_ingredientes(db)
            datos = [
                (
                    ingrediente.id,
                    ingrediente.nombre,
                    ingrediente.unidad_medida
                )
                for ingrediente in ingredientes
            ]

        self.mapa_ingredientes = {}
        valores = []

        for ingrediente_id, nombre, unidad in datos:
            texto = f"{nombre} ({unidad})"
            self.mapa_ingredientes[texto] = {
                "id": ingrediente_id,
                "nombre": nombre,
                "unidad": unidad
            }
            valores.append(texto)

        if valores:
            self.combo_ingrediente.configure(values=valores)
            self.combo_ingrediente.set(valores[0])
            self.btn_agregar_ing.configure(state="normal")
        else:
            self.combo_ingrediente.configure(values=["Sin ingredientes"])
            self.combo_ingrediente.set("Sin ingredientes")
            self.btn_agregar_ing.configure(state="disabled")

    def _seleccionar(self):
        id_menu = self.tabla.seleccion_id()

        if id_menu is None:
            return

        with SessionLocal() as db:
            try:
                menu = obtener_menu_por_id(db, id_menu)
            except ValueError:
                return

            datos = (menu.nombre, menu.descripcion, menu.precio)
            ingredientes = [
                {
                    "id": relacion.ingrediente_id,
                    "nombre": relacion.ingrediente.nombre,
                    "unidad": relacion.ingrediente.unidad_medida,
                    "cantidad": relacion.cantidad_requerida
                }
                for relacion in menu.ingredientes
            ]

        nombre, descripcion, precio = datos
        self.id_actual = id_menu
        self.ingredientes_menu = ingredientes

        self.entrada_nombre.delete(0, "end")
        self.entrada_nombre.insert(0, nombre)

        self.entrada_descripcion.delete("1.0", "end")
        self.entrada_descripcion.insert("1.0", descripcion)

        self.entrada_precio.delete(0, "end")
        self.entrada_precio.insert(0, formato_numero(precio))

        self._refrescar_tabla_ingredientes()
        self.btn_guardar.configure(text="Actualizar menú")
        self.btn_eliminar.configure(state="normal")

    def _agregar_ingrediente(self):
        datos = self.mapa_ingredientes.get(self.combo_ingrediente.get())

        if datos is None:
            messagebox.showwarning(
                "Sin ingredientes",
                "Primero registra ingredientes en el panel de Ingredientes.",
                parent=self.winfo_toplevel()
            )
            return

        try:
            cantidad = parse_numero(self.entrada_cantidad_ing.get())
        except ValueError as error:
            messagebox.showerror(
                "Cantidad inválida",
                str(error),
                parent=self.winfo_toplevel()
            )
            return

        if cantidad <= 0:
            messagebox.showerror(
                "Cantidad inválida",
                "La cantidad debe ser mayor que cero.",
                parent=self.winfo_toplevel()
            )
            return

        for item in self.ingredientes_menu:
            if item["id"] == datos["id"]:
                item["cantidad"] = cantidad
                break
        else:
            self.ingredientes_menu.append({
                "id": datos["id"],
                "nombre": datos["nombre"],
                "unidad": datos["unidad"],
                "cantidad": cantidad
            })

        self.entrada_cantidad_ing.delete(0, "end")
        self._refrescar_tabla_ingredientes()

    def _quitar_ingrediente(self):
        id_ingrediente = self.tabla_ingredientes.seleccion_id()

        if id_ingrediente is None:
            return

        self.ingredientes_menu = [
            item for item in self.ingredientes_menu
            if item["id"] != id_ingrediente
        ]
        self._refrescar_tabla_ingredientes()

    def _refrescar_tabla_ingredientes(self):
        filas = [
            (
                item["nombre"],
                item["unidad"],
                formato_numero(item["cantidad"])
            )
            for item in self.ingredientes_menu
        ]
        ids = [item["id"] for item in self.ingredientes_menu]
        self.tabla_ingredientes.cargar(filas, ids=ids)

    def guardar(self):
        nombre = self.entrada_nombre.get()
        descripcion = self.entrada_descripcion.get("1.0", "end").strip()

        if not nombre.strip() or not descripcion:
            messagebox.showerror(
                "Datos incompletos",
                "El nombre y la descripción del menú son obligatorios.",
                parent=self.winfo_toplevel()
            )
            return

        try:
            precio = parse_precio(self.entrada_precio.get())
        except ValueError as error:
            messagebox.showerror(
                "Precio inválido",
                str(error),
                parent=self.winfo_toplevel()
            )
            return

        if precio <= 0:
            messagebox.showerror(
                "Precio inválido",
                "El precio debe ser mayor que cero.",
                parent=self.winfo_toplevel()
            )
            return

        if not self.ingredientes_menu:
            messagebox.showerror(
                "Faltan ingredientes",
                "Agrega al menos un ingrediente al menú.",
                parent=self.winfo_toplevel()
            )
            return

        ingredientes = [
            {
                "ingrediente_id": item["id"],
                "cantidad_requerida": item["cantidad"]
            }
            for item in self.ingredientes_menu
        ]

        try:
            with SessionLocal() as db:
                if self.id_actual is None:
                    crear_menu(
                        db, nombre, descripcion, precio, ingredientes
                    )
                    mensaje = "Menú creado correctamente."
                else:
                    actualizar_menu(
                        db, self.id_actual, nombre, descripcion, precio
                    )
                    reemplazar_ingredientes_menu(
                        db, self.id_actual, ingredientes
                    )
                    mensaje = "Menú actualizado correctamente."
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
                f"No se pudo guardar el menú: {error}",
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
            "¿Eliminar este menú del catálogo?",
            parent=self.winfo_toplevel()
        )

        if not confirmar:
            return

        try:
            with SessionLocal() as db:
                eliminar_menu(db, self.id_actual)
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
                f"No se pudo eliminar el menú: {error}",
                parent=self.winfo_toplevel()
            )
            return

        self.app.notificar("Menú eliminado correctamente.")
        self.nuevo()
        self.refrescar()

    def nuevo(self):
        self.id_actual = None
        self.ingredientes_menu = []

        self.entrada_nombre.delete(0, "end")
        self.entrada_descripcion.delete("1.0", "end")
        self.entrada_precio.delete(0, "end")
        self.entrada_cantidad_ing.delete(0, "end")

        self._refrescar_tabla_ingredientes()

        self.btn_guardar.configure(text="Guardar menú")
        self.btn_eliminar.configure(state="disabled")
        self.tabla.quitar_seleccion()
