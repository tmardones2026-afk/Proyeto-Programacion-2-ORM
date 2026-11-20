"""Tabla basada en ttk.Treeview con el estilo oscuro del sistema."""

import tkinter as tk
from tkinter import ttk

import customtkinter as ctk

from gui.tema import (
    ACENTO,
    ACENTO_TEXTO,
    BORDE,
    FAMILIA,
    SUPERFICIE,
    SUPERFICIE_ALT,
    SUPERFICIE_HOVER,
    TEXTO,
    TEXTO_SUAVE
)

_ESTILO_LISTO = False


def _configurar_estilo():
    global _ESTILO_LISTO

    if _ESTILO_LISTO:
        return

    estilo = ttk.Style()
    estilo.theme_use("clam")

    estilo.configure(
        "Restaurante.Treeview",
        background=SUPERFICIE,
        fieldbackground=SUPERFICIE,
        foreground=TEXTO,
        borderwidth=0,
        rowheight=32,
        font=(FAMILIA, 10)
    )
    estilo.configure(
        "Restaurante.Treeview.Heading",
        background=SUPERFICIE_ALT,
        foreground=TEXTO_SUAVE,
        relief="flat",
        borderwidth=0,
        font=(FAMILIA, 10, "bold"),
        padding=(8, 8)
    )
    estilo.map(
        "Restaurante.Treeview",
        background=[("selected", ACENTO)],
        foreground=[("selected", ACENTO_TEXTO)]
    )
    estilo.map(
        "Restaurante.Treeview.Heading",
        background=[("active", SUPERFICIE_HOVER)]
    )
    estilo.configure(
        "Restaurante.Vertical.TScrollbar",
        background=SUPERFICIE_ALT,
        troughcolor=SUPERFICIE,
        bordercolor=SUPERFICIE,
        arrowcolor=TEXTO_SUAVE,
        darkcolor=SUPERFICIE_ALT,
        lightcolor=SUPERFICIE_ALT,
        relief="flat"
    )

    _ESTILO_LISTO = True


class Tabla(ctk.CTkFrame):
    def __init__(
        self,
        master,
        columnas,
        altura=10,
        al_seleccionar=None,
        al_doble_clic=None
    ):
        super().__init__(
            master,
            fg_color=SUPERFICIE,
            corner_radius=12,
            border_width=1,
            border_color=BORDE
        )

        _configurar_estilo()

        self.columnas = columnas
        self.al_seleccionar = al_seleccionar
        self.al_doble_clic = al_doble_clic

        contenedor = tk.Frame(self, bg=SUPERFICIE)
        contenedor.pack(fill="both", expand=True, padx=6, pady=6)
        contenedor.grid_rowconfigure(0, weight=1)
        contenedor.grid_columnconfigure(0, weight=1)

        claves = [columna[0] for columna in columnas]

        self.tree = ttk.Treeview(
            contenedor,
            columns=claves,
            show="headings",
            style="Restaurante.Treeview",
            height=altura,
            selectmode="browse"
        )

        for columna in columnas:
            clave, titulo, ancho = columna[0], columna[1], columna[2]
            ancla = columna[3] if len(columna) > 3 else "w"

            self.tree.heading(clave, text=titulo, anchor=ancla)
            self.tree.column(
                clave,
                width=ancho,
                minwidth=50,
                anchor=ancla,
                stretch=True
            )

        self.tree.grid(row=0, column=0, sticky="nsew")

        scroll = ttk.Scrollbar(
            contenedor,
            orient="vertical",
            command=self.tree.yview,
            style="Restaurante.Vertical.TScrollbar"
        )
        scroll.grid(row=0, column=1, sticky="ns", padx=(4, 0))
        self.tree.configure(yscrollcommand=scroll.set)

        self.tree.tag_configure("par", background=SUPERFICIE)
        self.tree.tag_configure("impar", background=SUPERFICIE_ALT)

        self.tree.bind("<<TreeviewSelect>>", self._al_seleccionar)
        self.tree.bind("<Double-1>", self._al_doble_clic)

    def _al_seleccionar(self, evento=None):
        if self.al_seleccionar:
            self.al_seleccionar()

    def _al_doble_clic(self, evento=None):
        if self.al_doble_clic:
            self.al_doble_clic()

    def cargar(self, filas, ids=None):
        self.limpiar()

        for indice, fila in enumerate(filas):
            if ids is not None:
                iid = str(ids[indice])
            else:
                iid = str(indice)

            etiqueta = "par" if indice % 2 == 0 else "impar"
            self.tree.insert(
                "",
                "end",
                iid=iid,
                values=fila,
                tags=(etiqueta,)
            )

    def limpiar(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def seleccion_id(self):
        seleccion = self.tree.selection()

        if not seleccion:
            return None

        try:
            return int(seleccion[0])
        except ValueError:
            return None

    def seleccionar_id(self, id_registro):
        iid = str(id_registro)

        if self.tree.exists(iid):
            self.tree.selection_set(iid)
            self.tree.focus(iid)
            self.tree.see(iid)

    def quitar_seleccion(self):
        seleccion = self.tree.selection()

        if seleccion:
            self.tree.selection_remove(*seleccion)
