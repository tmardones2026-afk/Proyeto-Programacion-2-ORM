"""Genera el diagrama UML de clases del proyecto en formato PDF.

Uso:
    python docs/generar_uml.py

Salida:
    UML.pdf en la raíz del proyecto.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

from matplotlib.figure import Figure
from matplotlib.patches import FancyArrowPatch, Rectangle
from matplotlib.backends.backend_pdf import PdfPages


CLASES = [
    {
        "nombre": "Cliente",
        "x": 0.04, "y": 0.62, "w": 0.26, "h": 0.30,
        "atributos": [
            "+ id: int",
            "+ nombre: str",
            "+ correo: str {unique}"
        ],
        "metodos": [
            "+ crear_cliente()",
            "+ actualizar_cliente()",
            "+ eliminar_cliente()"
        ]
    },
    {
        "nombre": "Pedido",
        "x": 0.38, "y": 0.62, "w": 0.26, "h": 0.30,
        "atributos": [
            "+ id: int",
            "+ cliente_id: int {FK}",
            "+ descripcion: str",
            "+ total: float",
            "+ fecha_creacion: datetime",
            "+ cantidad_menus: int"
        ],
        "metodos": [
            "+ crear_pedido()",
            "+ listar_pedidos()",
            "+ eliminar_pedido()"
        ]
    },
    {
        "nombre": "DetallePedido",
        "x": 0.72, "y": 0.62, "w": 0.26, "h": 0.30,
        "atributos": [
            "+ id: int",
            "+ pedido_id: int {FK}",
            "+ menu_id: int {FK}",
            "+ cantidad: int",
            "+ precio_unitario: float"
        ],
        "metodos": []
    },
    {
        "nombre": "Menu",
        "x": 0.38, "y": 0.10, "w": 0.26, "h": 0.30,
        "atributos": [
            "+ id: int",
            "+ nombre: str",
            "+ descripcion: str",
            "+ precio: float"
        ],
        "metodos": [
            "+ crear_menu()",
            "+ actualizar_menu()",
            "+ reemplazar_ingredientes_menu()"
        ]
    },
    {
        "nombre": "MenuIngrediente",
        "x": 0.72, "y": 0.10, "w": 0.26, "h": 0.30,
        "atributos": [
            "+ id: int",
            "+ menu_id: int {FK}",
            "+ ingrediente_id: int {FK}",
            "+ cantidad_requerida: float"
        ],
        "metodos": []
    },
    {
        "nombre": "Ingrediente",
        "x": 0.04, "y": 0.10, "w": 0.26, "h": 0.30,
        "atributos": [
            "+ id: int",
            "+ nombre: str {unique}",
            "+ tipo: str",
            "+ cantidad: float",
            "+ unidad_medida: str"
        ],
        "metodos": [
            "+ crear_ingrediente()",
            "+ actualizar_ingrediente()"
        ]
    }
]

RELACIONES = [
    ("Cliente", "Pedido", "1", "*"),
    ("Pedido", "DetallePedido", "1", "*"),
    ("Menu", "DetallePedido", "1", "*"),
    ("Menu", "MenuIngrediente", "1", "*"),
    ("Ingrediente", "MenuIngrediente", "1", "*")
]


def _centro(clase):
    return (
        clase["x"] + clase["w"] / 2,
        clase["y"] + clase["h"] / 2
    )


def _punto_borde(clase, destino):
    cx, cy = _centro(clase)
    dx, dy = destino[0] - cx, destino[1] - cy
    half_w, half_h = clase["w"] / 2, clase["h"] / 2

    if abs(dx) * half_h > abs(dy) * half_w:
        x = cx + (half_w if dx > 0 else -half_w)
        y = cy + dy * (half_w / abs(dx)) if dx else cy
    else:
        x = cx + dx * (half_h / abs(dy)) if dy else cx
        y = cy + (half_h if dy > 0 else -half_h)

    return x, y


def generar(ruta_salida="UML.pdf"):
    fig = Figure(figsize=(12, 8), dpi=150)
    fig.patch.set_facecolor("white")
    axes = fig.add_axes([0, 0, 1, 1])
    axes.set_xlim(0, 1)
    axes.set_ylim(0, 1)
    axes.axis("off")

    axes.text(
        0.5, 0.965, "Diagrama de clases - Sistema de Gestión de Restaurante",
        ha="center", va="center", fontsize=16, fontweight="bold"
    )
    axes.text(
        0.5, 0.935,
        "Modelos ORM (SQLAlchemy) + funciones CRUD",
        ha="center", va="center", fontsize=10, color="#555555"
    )

    por_nombre = {clase["nombre"]: clase for clase in CLASES}

    for clase in CLASES:
        x, y, w, h = clase["x"], clase["y"], clase["w"], clase["h"]

        axes.add_patch(Rectangle(
            (x, y), w, h,
            facecolor="#f8f9fa", edgecolor="#264653", linewidth=1.6
        ))

        alto_titulo = 0.055
        axes.add_patch(Rectangle(
            (x, y + h - alto_titulo), w, alto_titulo,
            facecolor="#264653", edgecolor="#264653"
        ))
        axes.text(
            x + w / 2, y + h - alto_titulo / 2, clase["nombre"],
            ha="center", va="center", fontsize=11,
            fontweight="bold", color="white"
        )

        lineas = clase["atributos"]
        y_texto = y + h - alto_titulo - 0.032

        for linea in lineas:
            axes.text(
                x + 0.012, y_texto, linea,
                ha="left", va="center", fontsize=8.3, family="DejaVu Sans"
            )
            y_texto -= 0.031

        if clase["metodos"]:
            y_texto -= 0.005
            axes.plot(
                [x + 0.01, x + w - 0.01],
                [y_texto + 0.012, y_texto + 0.012],
                color="#264653", linewidth=0.8
            )
            y_texto -= 0.022

            for linea in clase["metodos"]:
                axes.text(
                    x + 0.012, y_texto, linea,
                    ha="left", va="center", fontsize=8.3,
                    family="DejaVu Sans", color="#1d3557"
                )
                y_texto -= 0.031

    for origen, destino, mult_origen, mult_destino in RELACIONES:
        clase_a = por_nombre[origen]
        clase_b = por_nombre[destino]
        centro_a = _centro(clase_a)
        centro_b = _centro(clase_b)
        punto_a = _punto_borde(clase_a, centro_b)
        punto_b = _punto_borde(clase_b, centro_a)

        flecha = FancyArrowPatch(
            punto_a, punto_b,
            arrowstyle="-",
            connectionstyle="arc3,rad=0",
            linewidth=1.3,
            color="#457b9d"
        )
        axes.add_patch(flecha)

        axes.text(
            punto_a[0] + (0.018 if punto_a[0] < punto_b[0] else -0.018),
            punto_a[1] + 0.016,
            mult_origen,
            ha="center", va="center", fontsize=9,
            fontweight="bold", color="#457b9d"
        )
        axes.text(
            punto_b[0] + (0.018 if punto_a[0] < punto_b[0] else -0.018),
            punto_b[1] + 0.016,
            mult_destino,
            ha="center", va="center", fontsize=9,
            fontweight="bold", color="#457b9d"
        )

    axes.text(
        0.5, 0.045,
        "Relaciones: Cliente-Pedido (1:N) | Pedido-DetallePedido (1:N) | "
        "Menu-DetallePedido (1:N) | Menu-MenuIngrediente (1:N) | "
        "Ingrediente-MenuIngrediente (1:N)",
        ha="center", va="center", fontsize=8.5, color="#555555"
    )

    ruta = Path(ruta_salida)
    with PdfPages(ruta) as pdf:
        pdf.savefig(fig, bbox_inches="tight", facecolor="white")

    print(f"Diagrama generado: {ruta.resolve()}")


if __name__ == "__main__":
    generar()
