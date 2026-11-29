"""Ventana para editar los datos editables de un pedido."""

from tkinter import messagebox

import customtkinter as ctk

from crud.pedido_crud import actualizar_pedido
from database import SessionLocal
from gui.tema import (
    BORDE,
    FONDO,
    SUPERFICIE_ALT,
    TEXTO,
    TEXTO_SUAVE,
    fuente
)
from gui.utilidades import formato_clp, formato_fecha
from gui.widgets.componentes import (
    Tarjeta,
    boton_primario,
    boton_secundario,
    combo,
    etiqueta_campo
)


class VentanaEditarPedido(ctk.CTkToplevel):
    """Permite cambiar el cliente y la descripción de un pedido.

    El total y la cantidad de menús no se editan aquí: se calculan a
    partir de los detalles de compra para que la boleta siga siendo
    consistente.
    """

    def __init__(self, master, datos, clientes, al_guardar=None):
        super().__init__(master)

        self.pedido_id = datos["id"]
        self.al_guardar = al_guardar
        self.mapa_clientes = {}

        self.title(f"Editar pedido #{self.pedido_id}")
        self.geometry("540x500")
        self.minsize(480, 460)
        self.configure(fg_color=FONDO)
        self.transient(master)
        self.resizable(False, True)

        self._construir(datos, clientes)

        self.after(150, self._enfocar)
        self.after(200, self._activar_modal)

    def _enfocar(self):
        if self.winfo_exists():
            self.focus_force()

    def _activar_modal(self):
        if self.winfo_exists():
            self.grab_set()

    def _construir(self, datos, clientes):
        contenido = ctk.CTkFrame(self, fg_color="transparent")
        contenido.pack(fill="both", expand=True, padx=22, pady=20)

        ctk.CTkLabel(
            contenido,
            text=f"Pedido #{self.pedido_id}",
            font=fuente(19, True),
            text_color=TEXTO
        ).pack(anchor="w")

        ctk.CTkLabel(
            contenido,
            text="Puedes cambiar el cliente y la descripción del pedido.",
            font=fuente(11),
            text_color=TEXTO_SUAVE
        ).pack(anchor="w", pady=(2, 14))

        resumen = Tarjeta(contenido)
        resumen.pack(fill="x", pady=(0, 14))

        fila = ctk.CTkFrame(resumen, fg_color="transparent")
        fila.pack(fill="x", padx=16, pady=12)

        for indice, (titulo, valor) in enumerate((
            ("Fecha", formato_fecha(datos["fecha"])),
            ("Total", formato_clp(datos["total"])),
            ("Menús", str(datos["cantidad_menus"]))
        )):
            bloque = ctk.CTkFrame(fila, fg_color="transparent")
            bloque.grid(row=0, column=indice, sticky="w", padx=(0, 26))

            ctk.CTkLabel(
                bloque,
                text=titulo.upper(),
                font=fuente(9, True),
                text_color=TEXTO_SUAVE
            ).pack(anchor="w")

            ctk.CTkLabel(
                bloque,
                text=valor,
                font=fuente(12, True),
                text_color=TEXTO
            ).pack(anchor="w")

        etiqueta_campo(contenido, "Cliente").pack(anchor="w")

        valores = []
        seleccion = None

        for cliente_id, nombre, correo in clientes:
            texto = f"{nombre} — {correo}"
            self.mapa_clientes[texto] = cliente_id
            valores.append(texto)

            if cliente_id == datos["cliente_id"]:
                seleccion = texto

        self.combo_cliente = combo(
            contenido,
            valores or ["Sin clientes registrados"]
        )
        self.combo_cliente.pack(fill="x", pady=(4, 12))

        if seleccion is not None:
            self.combo_cliente.set(seleccion)
        elif valores:
            self.combo_cliente.set(valores[0])
        else:
            self.combo_cliente.set("Sin clientes registrados")

        etiqueta_campo(contenido, "Descripción").pack(anchor="w")

        self.texto_descripcion = ctk.CTkTextbox(
            contenido,
            height=110,
            fg_color=SUPERFICIE_ALT,
            border_color=BORDE,
            border_width=1,
            corner_radius=9,
            text_color=TEXTO,
            font=fuente(12)
        )
        self.texto_descripcion.pack(fill="both", expand=True, pady=(4, 8))
        self.texto_descripcion.insert("1.0", datos["descripcion"] or "")

        ctk.CTkLabel(
            contenido,
            text=(
                "El total y la cantidad de menús se calculan desde los "
                "detalles de la compra y no se modifican aquí."
            ),
            font=fuente(10),
            text_color=TEXTO_SUAVE,
            wraplength=470,
            justify="left"
        ).pack(anchor="w", pady=(0, 12))

        botones = ctk.CTkFrame(contenido, fg_color="transparent")
        botones.pack(fill="x", side="bottom")

        boton_secundario(
            botones,
            "Cancelar",
            self.destroy,
            width=120
        ).pack(side="left")

        boton_primario(
            botones,
            "Guardar cambios",
            self._guardar,
            width=170
        ).pack(side="right")

    def _guardar(self):
        cliente_id = self.mapa_clientes.get(self.combo_cliente.get())
        descripcion = self.texto_descripcion.get("1.0", "end").strip()

        if cliente_id is None:
            messagebox.showerror(
                "Cliente requerido",
                "Selecciona un cliente registrado.",
                parent=self
            )
            return

        if not descripcion:
            messagebox.showerror(
                "Descripción requerida",
                "La descripción del pedido no puede quedar vacía.",
                parent=self
            )
            return

        try:
            with SessionLocal() as db:
                actualizar_pedido(
                    db,
                    self.pedido_id,
                    cliente_id,
                    descripcion
                )
        except ValueError as error:
            messagebox.showerror(
                "No se pudo actualizar",
                str(error),
                parent=self
            )
            return
        except Exception as error:
            messagebox.showerror(
                "Error inesperado",
                f"No se pudo actualizar el pedido: {error}",
                parent=self
            )
            return

        self.destroy()

        if self.al_guardar is not None:
            self.al_guardar()
