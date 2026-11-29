"""Ventana de ayuda rápida para el usuario."""

import customtkinter as ctk

from gui.tema import (
    BORDE,
    FONDO,
    SUPERFICIE,
    SUPERFICIE_ALT,
    TEXTO,
    TEXTO_SUAVE,
    fuente
)
from gui.widgets.componentes import boton_primario


SECCIONES = [
    (
        "1. Ingredientes",
        "Registra primero el inventario: nombre, tipo, cantidad y unidad.\n"
        "Cada ingrediente debe tener un nombre único (evita duplicados)."
    ),
    (
        "2. Menús",
        "Crea un menú con nombre, descripción y precio.\n"
        "Agrega al menos un ingrediente y su cantidad requerida.\n"
        "Haz clic en el encabezado de una columna para ordenar la tabla."
    ),
    (
        "3. Clientes",
        "Ingresa nombre y correo. El correo debe ser único para cada cliente.\n"
        "Si el correo es inválido o está repetido, verás un mensaje."
    ),
    (
        "4. Compra",
        "Selecciona un cliente, elige menús, indica cantidades y agrega al carrito.\n"
        "Luego presiona 'Generar boleta y guardar pedido'."
    ),
    (
        "5. Pedidos",
        "Filtra por cliente o escribe en el buscador.\n"
        "Doble clic en un pedido para ver su boleta.\n"
        "Usa 'Eliminar' con cuidado: Borra el pedido y sus detalles."
    ),
    (
        "6. Gráficos",
        "Elige el tipo de gráfico en el desplegable.\n"
        "Puedes ver ventas por periodo, menús más comprados (barras o pastel)\n"
        "e ingredientes más usados."
    ),
    (
        "Consejos",
        "Todos los guardados muestran un mensaje abajo a la izquierda.\n"
        "Si un campo queda vacío o un número es negativo, la aplicación lo rechaza.\n"
        "Ejecuta 'python seed.py' si quieres datos de ejemplo."
    )
]


class VentanaAyuda(ctk.CTkToplevel):
    def __init__(self, master):
        super().__init__(master)

        self.title("Ayuda rápida")
        self.geometry("600x620")
        self.configure(fg_color=FONDO)
        self.resizable(False, True)
        self.transient(master)

        self._construir()
        self.after(150, self.focus_force)

    def _construir(self):
        cabecera = ctk.CTkFrame(self, fg_color="transparent")
        cabecera.pack(fill="x", padx=22, pady=(20, 12))

        ctk.CTkLabel(
            cabecera,
            text="¿Cómo usar el sistema?",
            font=fuente(20, True),
            text_color=TEXTO
        ).pack(anchor="w")

        ctk.CTkLabel(
            cabecera,
            text="Sigue los pasos en orden para obtener mejores resultados.",
            font=fuente(11),
            text_color=TEXTO_SUAVE
        ).pack(anchor="w", pady=(2, 0))

        area = ctk.CTkScrollableFrame(
            self,
            fg_color=SUPERFICIE,
            border_width=1,
            border_color=BORDE,
            corner_radius=12
        )
        area.pack(fill="both", expand=True, padx=22)

        for titulo, texto in SECCIONES:
            tarjeta = ctk.CTkFrame(area, fg_color=SUPERFICIE_ALT)
            tarjeta.pack(fill="x", pady=6, padx=4)

            ctk.CTkLabel(
                tarjeta,
                text=titulo,
                font=fuente(13, True),
                text_color=TEXTO
            ).pack(anchor="w", padx=14, pady=(10, 4))

            ctk.CTkLabel(
                tarjeta,
                text=texto,
                font=fuente(11),
                text_color=TEXTO_SUAVE,
                justify="left",
                anchor="w"
            ).pack(anchor="w", padx=14, pady=(0, 12))

        boton_primario(
            self,
            "Entendido",
            self.destroy,
            width=140
        ).pack(pady=16)
