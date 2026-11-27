"""Panel de gestión de ingredientes."""

from tkinter import messagebox

import customtkinter as ctk

from crud.ingrediente_crud import (
    actualizar_ingrediente,
    crear_ingrediente,
    eliminar_ingrediente,
    listar_ingredientes,
    obtener_ingrediente
)
from database import SessionLocal
from gui.tema import TEXTO, TEXTO_SUAVE, fuente
from gui.utilidades import formato_numero, parse_numero
from gui.widgets.componentes import (
    Tarjeta,
    boton_peligro,
    boton_primario,
    combo,
    entrada,
    etiqueta_campo
)
from gui.widgets.tabla import Tabla


class PanelIngredientes(ctk.CTkFrame):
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
            "Buscar ingrediente por nombre o tipo...",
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
            "+ Nuevo ingrediente",
            self.nuevo,
            width=170
        ).pack(side="right")

        cuerpo = ctk.CTkFrame(self, fg_color="transparent")
        cuerpo.pack(fill="both", expand=True)
        cuerpo.grid_columnconfigure(0, weight=1)
        cuerpo.grid_rowconfigure(0, weight=1)

        self.tabla = Tabla(
            cuerpo,
            columnas=[
                ("id", "ID", 55, "center"),
                ("nombre", "Nombre", 200),
                ("tipo", "Tipo", 130),
                ("cantidad", "Cantidad", 100, "e"),
                ("unidad", "Unidad", 120)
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
            text="Datos del ingrediente",
            font=fuente(15, True),
            text_color=TEXTO
        ).pack(anchor="w", pady=(0, 14))

        etiqueta_campo(contenido, "Nombre").pack(anchor="w")
        self.entrada_nombre = entrada(contenido, "Ej: Tomate")
        self.entrada_nombre.pack(fill="x", pady=(4, 12))

        etiqueta_campo(contenido, "Tipo").pack(anchor="w")
        self.combo_tipo = combo(
            contenido,
            [
                "Vegetal", "Fruta", "Carbohidrato", "Proteína",
                "Lácteo", "Condimento", "Bebida", "Otro"
            ]
        )
        self.combo_tipo.set("Vegetal")
        self.combo_tipo.pack(fill="x", pady=(4, 12))

        etiqueta_campo(contenido, "Cantidad").pack(anchor="w")
        self.entrada_cantidad = entrada(contenido, "Ej: 10")
        self.entrada_cantidad.pack(fill="x", pady=(4, 12))

        etiqueta_campo(contenido, "Unidad de medida").pack(anchor="w")
        self.combo_unidad = combo(
            contenido,
            [
                "Unidades", "Gramos", "Kilogramos", "Mililitros",
                "Litros", "Cucharadas", "Tazas"
            ]
        )
        self.combo_unidad.set("Unidades")
        self.combo_unidad.pack(fill="x", pady=(4, 12))

        botones = ctk.CTkFrame(formulario, fg_color="transparent")
        botones.pack(fill="x", side="bottom", padx=18, pady=(0, 18))

        self.btn_guardar = boton_primario(
            botones,
            "Guardar ingrediente",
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
            ingredientes = listar_ingredientes(db)
            filas = []
            ids = []

            for ingrediente in ingredientes:
                if texto and (
                    texto not in ingrediente.nombre.lower()
                    and texto not in ingrediente.tipo.lower()
                ):
                    continue

                filas.append((
                    ingrediente.id,
                    ingrediente.nombre,
                    ingrediente.tipo,
                    formato_numero(ingrediente.cantidad),
                    ingrediente.unidad_medida
                ))
                ids.append(ingrediente.id)

        self.tabla.cargar(filas, ids=ids)
        self.lbl_conteo.configure(text=f"{len(filas)} ingrediente(s)")

    def _seleccionar(self):
        id_ingrediente = self.tabla.seleccion_id()

        if id_ingrediente is None:
            return

        with SessionLocal() as db:
            ingrediente = obtener_ingrediente(db, id_ingrediente)

            if ingrediente is None:
                return

            datos = (
                ingrediente.nombre,
                ingrediente.tipo,
                ingrediente.cantidad,
                ingrediente.unidad_medida
            )

        nombre, tipo, cantidad, unidad = datos

        self.id_actual = id_ingrediente

        self.entrada_nombre.delete(0, "end")
        self.entrada_nombre.insert(0, nombre)
        self.combo_tipo.set(tipo)

        self.entrada_cantidad.delete(0, "end")
        self.entrada_cantidad.insert(0, formato_numero(cantidad))
        self.combo_unidad.set(unidad)

        self.btn_guardar.configure(text="Actualizar ingrediente")
        self.btn_eliminar.configure(state="normal")

    def guardar(self):
        nombre = self.entrada_nombre.get()
        tipo = self.combo_tipo.get()
        unidad = self.combo_unidad.get()

        if not nombre.strip():
            messagebox.showerror(
                "Datos incompletos",
                "El nombre del ingrediente es obligatorio.",
                parent=self.winfo_toplevel()
            )
            return

        try:
            cantidad = parse_numero(self.entrada_cantidad.get())
        except ValueError as error:
            messagebox.showerror(
                "Dato inválido",
                str(error),
                parent=self.winfo_toplevel()
            )
            return

        if cantidad < 0:
            messagebox.showerror(
                "Cantidad inválida",
                "La cantidad no puede ser negativa.",
                parent=self.winfo_toplevel()
            )
            return

        try:
            with SessionLocal() as db:
                if self.id_actual is None:
                    crear_ingrediente(db, nombre, tipo, cantidad, unidad)
                    mensaje = "Ingrediente creado correctamente."
                else:
                    actualizar_ingrediente(
                        db, self.id_actual, nombre, tipo, cantidad, unidad
                    )
                    mensaje = "Ingrediente actualizado correctamente."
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
                f"No se pudo guardar el ingrediente: {error}",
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
            "¿Eliminar este ingrediente del inventario?",
            parent=self.winfo_toplevel()
        )

        if not confirmar:
            return

        try:
            with SessionLocal() as db:
                eliminar_ingrediente(db, self.id_actual)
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
                f"No se pudo eliminar el ingrediente: {error}",
                parent=self.winfo_toplevel()
            )
            return

        self.app.notificar("Ingrediente eliminado correctamente.")
        self.nuevo()
        self.refrescar()

    def nuevo(self):
        self.id_actual = None

        self.entrada_nombre.delete(0, "end")
        self.combo_tipo.set("Vegetal")
        self.entrada_cantidad.delete(0, "end")
        self.combo_unidad.set("Unidades")

        self.btn_guardar.configure(text="Guardar ingrediente")
        self.btn_eliminar.configure(state="disabled")
        self.tabla.quitar_seleccion()
