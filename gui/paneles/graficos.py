"""Panel de gráficos estadísticos con Matplotlib."""

import customtkinter as ctk

from crud.estadistica_crud import (
    ingredientes_mas_usados,
    menus_mas_comprados,
    resumen_general,
    ventas_por_periodo
)
from database import SessionLocal
from gui.tema import (
    ACENTO,
    ADVERTENCIA,
    BORDE,
    EXITO,
    INFO,
    PELIGRO,
    SUPERFICIE,
    TEXTO,
    TEXTO_SUAVE,
    fuente
)
from gui.utilidades import formato_clp, formato_numero
from gui.widgets.componentes import (
    Tarjeta,
    TarjetaEstadistica,
    boton_secundario,
    combo
)

try:
    import matplotlib

    matplotlib.use("TkAgg")

    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure
    from matplotlib.ticker import FuncFormatter

    MATPLOTLIB_DISPONIBLE = True
except Exception:
    MATPLOTLIB_DISPONIBLE = False


class PanelGraficos(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.figura = None
        self.canvas = None
        self._construir()

    def _construir(self):
        barra = ctk.CTkFrame(self, fg_color="transparent")
        barra.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(
            barra,
            text="Tipo de gráfico",
            font=fuente(11, True),
            text_color=TEXTO_SUAVE
        ).pack(side="left", padx=(0, 10))

        self.combo_tipo = combo(
            barra,
            [
                "Ventas diarias",
                "Ventas semanales",
                "Ventas mensuales",
                "Ventas anuales",
                "Menús más comprados",
                "Menús más comprados (pastel)",
                "Ingredientes más usados"
            ],
            width=240
        )
        self.combo_tipo.set("Ventas diarias")
        self.combo_tipo.pack(side="left")
        self.combo_tipo.configure(
            command=lambda valor: self._dibujar()
        )

        boton_secundario(
            barra,
            "Actualizar",
            self._dibujar,
            width=110
        ).pack(side="left", padx=10)

        self.lbl_info = ctk.CTkLabel(
            barra,
            text="",
            font=fuente(11),
            text_color=TEXTO_SUAVE
        )
        self.lbl_info.pack(side="right")

        fila_tarjetas = ctk.CTkFrame(self, fg_color="transparent")
        fila_tarjetas.pack(fill="x", pady=(0, 12))

        for indice in range(3):
            fila_tarjetas.grid_columnconfigure(
                indice, weight=1, uniform="graficos"
            )

        self.card_ventas = TarjetaEstadistica(
            fila_tarjetas, "Ventas totales", "$0", "", ACENTO
        )
        self.card_ventas.grid(
            row=0, column=0, sticky="nsew", padx=(0, 10)
        )

        self.card_pedidos = TarjetaEstadistica(
            fila_tarjetas, "Pedidos registrados", "0", "", INFO
        )
        self.card_pedidos.grid(
            row=0, column=1, sticky="nsew", padx=(0, 10)
        )

        self.card_ticket = TarjetaEstadistica(
            fila_tarjetas, "Ticket promedio", "$0", "", EXITO
        )
        self.card_ticket.grid(row=0, column=2, sticky="nsew")

        self.marco = Tarjeta(self)
        self.marco.pack(fill="both", expand=True)

        if not MATPLOTLIB_DISPONIBLE:
            ctk.CTkLabel(
                self.marco,
                text=(
                    "Matplotlib no está instalado.\n"
                    "Ejecuta: pip install -r requirements.txt"
                ),
                font=fuente(13),
                text_color=PELIGRO,
                justify="center"
            ).pack(expand=True)
            return

        self.figura = Figure(
            figsize=(7, 4),
            dpi=100,
            facecolor=SUPERFICIE
        )
        self.canvas = FigureCanvasTkAgg(self.figura, master=self.marco)

        widget = self.canvas.get_tk_widget()
        widget.configure(bg=SUPERFICIE, highlightthickness=0)
        widget.pack(fill="both", expand=True, padx=10, pady=10)

    def on_show(self):
        self._actualizar_tarjetas()
        self._dibujar()

    def _actualizar_tarjetas(self):
        with SessionLocal() as db:
            resumen = resumen_general(db)

        self.card_ventas.actualizar(
            formato_clp(resumen["ventas"]),
            f"{resumen['pedidos']} pedido(s) registrados"
        )
        self.card_pedidos.actualizar(
            resumen["pedidos"],
            f"{resumen['pedidos_hoy']} registrados hoy"
        )
        self.card_ticket.actualizar(
            formato_clp(resumen["ticket_promedio"]),
            "Promedio por pedido"
        )

    def _dibujar(self):
        if not MATPLOTLIB_DISPONIBLE or self.canvas is None:
            return

        tipo = self.combo_tipo.get()

        with SessionLocal() as db:
            es_pastel = False
            etiqueta_x = "Cantidad"
            titulo = tipo

            if tipo == "Ventas diarias":
                etiquetas, valores = ventas_por_periodo(db, "diario")
                horizontal = False
                color = ACENTO
                titulo = "Ventas diarias (últimos 14 días)"
                etiqueta_x = "Día"
            elif tipo == "Ventas semanales":
                etiquetas, valores = ventas_por_periodo(db, "semanal")
                horizontal = False
                color = ACENTO
                titulo = "Ventas semanales (últimas 8 semanas)"
                etiqueta_x = "Semana"
            elif tipo == "Ventas mensuales":
                etiquetas, valores = ventas_por_periodo(db, "mensual")
                horizontal = False
                color = ACENTO
                titulo = "Ventas mensuales (últimos 12 meses)"
                etiqueta_x = "Mes"
            elif tipo == "Ventas anuales":
                etiquetas, valores = ventas_por_periodo(db, "anual")
                horizontal = False
                color = ACENTO
                titulo = "Ventas anuales"
                etiqueta_x = "Año"
            elif tipo == "Menús más comprados":
                etiquetas, valores = menus_mas_comprados(db)
                horizontal = True
                color = INFO
                titulo = "Menús más comprados"
                etiqueta_x = "Unidades vendidas"
            elif tipo == "Menús más comprados (pastel)":
                etiquetas, valores = menus_mas_comprados(db)
                horizontal = False
                color = INFO
                es_pastel = True
                titulo = "Distribución de menús más comprados"
                etiqueta_x = "Unidades vendidas"
            else:
                etiquetas, valores = ingredientes_mas_usados(db)
                horizontal = True
                color = EXITO
                titulo = "Uso de ingredientes según pedidos"
                etiqueta_x = "Cantidad utilizada (según unidad)"

        self.figura.clear()
        self.figura.patch.set_facecolor(SUPERFICIE)
        ejes = self.figura.add_subplot(111)
        ejes.set_facecolor(SUPERFICIE)

        if not etiquetas or not valores or sum(valores) == 0:
            ejes.text(
                0.5,
                0.5,
                "No hay datos suficientes para este gráfico.\n"
                "Registra pedidos para ver estadísticas.",
                ha="center",
                va="center",
                color=TEXTO_SUAVE,
                fontsize=12,
                transform=ejes.transAxes
            )
            ejes.set_xticks([])
            ejes.set_yticks([])

            for borde in ejes.spines.values():
                borde.set_visible(False)

            self.canvas.draw_idle()
            self.lbl_info.configure(text="Sin datos")
            return

        if es_pastel:
            colores = [
                ACENTO, INFO, EXITO, ADVERTENCIA, PELIGRO,
                "#9b59b6", "#1abc9c", "#e67e22"
            ]
            colores = colores[:len(etiquetas)] or ["#888888"]
            cuñas, textos, porcentajes = ejes.pie(
                valores,
                labels=etiquetas,
                autopct=lambda porcentaje: (
                    f"{porcentaje:.1f}%"
                    if porcentaje >= 4 else ""
                ),
                startangle=90,
                colors=colores,
                wedgeprops={"edgecolor": SUPERFICIE, "linewidth": 1}
            )

            for texto in textos:
                texto.set_color(TEXTO)
                texto.set_fontsize(9)

            for porcentaje in porcentajes:
                porcentaje.set_color(TEXTO)
                porcentaje.set_fontsize(8)

            ejes.set_ylabel("")
            ejes.set_title(
                titulo,
                color=TEXTO,
                fontsize=12,
                pad=10
            )
        elif horizontal:
            barras = ejes.barh(
                etiquetas, valores, color=color, height=0.6
            )
            ejes.set_title(
                titulo, color=TEXTO, fontsize=12, pad=10
            )
            ejes.set_xlabel(
                etiqueta_x, color=TEXTO_SUAVE, fontsize=10
            )
            ejes.set_xlim(0, max(valores) * 1.18)
            ejes.xaxis.set_major_formatter(
                FuncFormatter(
                    lambda valor, posicion: (
                        f"{valor:,.0f}".replace(",", ".")
                    )
                )
            )

            for barra, valor in zip(barras, valores):
                ejes.text(
                    barra.get_width(),
                    barra.get_y() + barra.get_height() / 2,
                    " " + formato_numero(valor),
                    va="center",
                    ha="left",
                    color=TEXTO,
                    fontsize=9
                )

            ejes.grid(
                axis="x",
                color=BORDE,
                linestyle="--",
                linewidth=0.6,
                alpha=0.5
            )
        else:
            barras = ejes.bar(
                etiquetas, valores, color=color, width=0.6
            )
            ejes.set_title(
                titulo, color=TEXTO, fontsize=12, pad=10
            )
            ejes.set_xlabel(
                etiqueta_x, color=TEXTO_SUAVE, fontsize=10
            )
            ejes.set_ylabel(
                "Ventas (CLP)", color=TEXTO_SUAVE, fontsize=10
            )
            ejes.set_ylim(0, max(valores) * 1.18)
            ejes.yaxis.set_major_formatter(
                FuncFormatter(
                    lambda valor, posicion: (
                        f"${valor:,.0f}".replace(",", ".")
                    )
                )
            )

            if len(etiquetas) <= 8:
                for barra, valor in zip(barras, valores):
                    ejes.text(
                        barra.get_x() + barra.get_width() / 2,
                        barra.get_height(),
                        formato_clp(valor),
                        ha="center",
                        va="bottom",
                        color=TEXTO_SUAVE,
                        fontsize=8
                    )

            ejes.grid(
                axis="y",
                color=BORDE,
                linestyle="--",
                linewidth=0.6,
                alpha=0.5
            )

        ejes.set_axisbelow(True)
        ejes.tick_params(colors=TEXTO_SUAVE, labelsize=9)

        if not horizontal and len(etiquetas) > 8:
            for etiqueta in ejes.get_xticklabels():
                etiqueta.set_rotation(45)
                etiqueta.set_ha("right")

        ejes.spines["top"].set_visible(False)
        ejes.spines["right"].set_visible(False)
        ejes.spines["left"].set_color(BORDE)
        ejes.spines["bottom"].set_color(BORDE)

        self.figura.tight_layout(pad=1.5)
        self.canvas.draw_idle()
        self.lbl_info.configure(
            text=f"{len(etiquetas)} categoría(s)"
        )
