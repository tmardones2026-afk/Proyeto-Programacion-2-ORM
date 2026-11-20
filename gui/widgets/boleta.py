"""Ventana con el detalle de una boleta."""

import customtkinter as ctk

from gui.tema import (
    BORDE,
    FONDO,
    SUPERFICIE,
    TEXTO,
    TEXTO_SUAVE,
    fuente,
    fuente_mono
)
from gui.utilidades import formato_clp, formato_fecha
from gui.widgets.componentes import boton_primario, boton_secundario


class VentanaBoleta(ctk.CTkToplevel):
    def __init__(self, master, pedido, copia=False):
        super().__init__(master)

        self.pedido = pedido
        self._texto = self._construir_texto(copia)

        self.title("Boleta de venta" + (" (copia)" if copia else ""))
        self.geometry("480x640")
        self.configure(fg_color=FONDO)
        self.resizable(False, True)
        self.transient(master)

        self._construir()

        self.after(150, self.focus_force)

    def _construir_texto(self, copia):
        pedido = self.pedido
        ancho = 44

        lineas = [
            "SABOR EXPRESS".center(ancho),
            "Sistema de gestión de restaurante".center(ancho),
            "Av. Siempre Viva 123 - Santiago".center(ancho),
            "=" * ancho,
            f"BOLETA N° {pedido['id']:06d}",
            f"Fecha:   {formato_fecha(pedido['fecha'])}",
            f"Cliente: {pedido['cliente']}",
            f"Correo:  {pedido['correo']}",
            "-" * ancho,
            f"{'Cant':<5}{'Descripción':<24}{'Subtotal':>15}",
            "-" * ancho
        ]

        for item in pedido["items"]:
            nombre = item["menu"]

            if len(nombre) > 23:
                nombre = nombre[:22] + "…"

            lineas.append(
                f"{item['cantidad']:<5}{nombre:<24}"
                f"{formato_clp(item['subtotal']):>15}"
            )
            lineas.append(
                f"{'':5}{'  ' + formato_clp(item['precio_unitario']) + ' c/u'}"
            )

        lineas.extend([
            "-" * ancho,
            f"{'TOTAL':<29}{formato_clp(pedido['total']):>15}",
            f"{'Menús comprados':<29}{pedido['cantidad_menus']:>15}",
            "=" * ancho,
            "¡Gracias por su compra!".center(ancho)
        ])

        if copia:
            lineas.append("*** COPIA ***".center(ancho))

        return "\n".join(lineas)

    def _construir(self):
        encabezado = ctk.CTkFrame(self, fg_color="transparent")
        encabezado.pack(fill="x", padx=22, pady=(20, 10))

        ctk.CTkLabel(
            encabezado,
            text="Boleta generada",
            font=fuente(18, True),
            text_color=TEXTO
        ).pack(anchor="w")

        ctk.CTkLabel(
            encabezado,
            text="El pedido quedó guardado en la base de datos.",
            font=fuente(11),
            text_color=TEXTO_SUAVE
        ).pack(anchor="w", pady=(2, 0))

        caja = ctk.CTkTextbox(
            self,
            font=fuente_mono(12),
            fg_color=SUPERFICIE,
            text_color=TEXTO,
            corner_radius=12,
            border_width=1,
            border_color=BORDE,
            wrap="none"
        )
        caja.pack(fill="both", expand=True, padx=22, pady=(0, 14))
        caja.insert("1.0", self._texto)
        caja.configure(state="disabled")

        botones = ctk.CTkFrame(self, fg_color="transparent")
        botones.pack(fill="x", padx=22, pady=(0, 20))

        boton_secundario(
            botones,
            "Copiar texto",
            self._copiar,
            width=140
        ).pack(side="left")

        boton_primario(
            botones,
            "Cerrar",
            self.destroy,
            width=120
        ).pack(side="right")

    def _copiar(self):
        self.clipboard_clear()
        self.clipboard_append(self._texto)
        self.update_idletasks()
