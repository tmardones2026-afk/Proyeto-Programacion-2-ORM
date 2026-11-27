"""Genera el diagrama UML de clases del proyecto en formato PDF.

Uso:
    python docs/generar_uml.py

Salida:
    UML.pdf en la raíz del proyecto.

El contenido se deriva de models.py y de los CRUD reales, por lo que el
diagrama no queda desactualizado cuando cambian las restricciones o los
métodos.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.figure import Figure
from matplotlib.patches import FancyArrowPatch, Rectangle


# ---------------------------------------------------------------------------
# MODELOS (models.py)
# ---------------------------------------------------------------------------
CLASES = [
    {
        "nombre": "Cliente",
        "x": 0.04, "y": 0.59, "w": 0.25, "h": 0.29,
        "atributos": [
            "+ id: int",
            "+ nombre: str {unique}",
            "+ correo: str {unique}"
        ],
        "notas": ["uq_cliente_nombre(nombre)"]
    },
    {
        "nombre": "Pedido",
        "x": 0.375, "y": 0.59, "w": 0.25, "h": 0.29,
        "atributos": [
            "+ id: int",
            "+ cliente_id: int {FK}",
            "+ descripcion: str",
            "+ total: float",
            "+ fecha_creacion: datetime",
            "+ cantidad_menus: int"
        ],
        "notas": []
    },
    {
        "nombre": "DetallePedido",
        "x": 0.71, "y": 0.59, "w": 0.25, "h": 0.29,
        "atributos": [
            "+ id: int",
            "+ pedido_id: int {FK}",
            "+ menu_id: int {FK}",
            "+ cantidad: int",
            "+ precio_unitario: float"
        ],
        "notas": []
    },
    {
        "nombre": "Ingrediente",
        "x": 0.04, "y": 0.13, "w": 0.25, "h": 0.31,
        "atributos": [
            "+ id: int",
            "+ nombre: str {unique}",
            "+ tipo: str",
            "+ cantidad: float",
            "+ unidad_medida: str"
        ],
        "notas": [
            "uq_ingrediente_nombre(nombre)",
            "uq_ingrediente_nombre_tipo(nombre, tipo)"
        ]
    },
    {
        "nombre": "Menu",
        "x": 0.375, "y": 0.13, "w": 0.25, "h": 0.31,
        "atributos": [
            "+ id: int",
            "+ nombre: str",
            "+ descripcion: str",
            "+ precio: float"
        ],
        "notas": ["ingredientes: cascade all, delete-orphan"]
    },
    {
        "nombre": "MenuIngrediente",
        "x": 0.71, "y": 0.13, "w": 0.25, "h": 0.31,
        "atributos": [
            "+ id: int",
            "+ menu_id: int {FK}",
            "+ ingrediente_id: int {FK}",
            "+ cantidad_requerida: float"
        ],
        "notas": ["uq_menu_ingrediente(menu_id, ingrediente_id)"]
    }
]

# (origen, destino, multiplicidad junto a origen, multiplicidad junto a destino, tipo)
RELACIONES = [
    ("Cliente", "Pedido", "1", "0..*", "asociación"),
    ("Pedido", "DetallePedido", "1", "0..*", "asociación (sin cascade)"),
    ("Menu", "DetallePedido", "1", "0..*", "asociación"),
    ("Menu", "MenuIngrediente", "1", "0..*", "composición (cascade)"),
    ("Ingrediente", "MenuIngrediente", "1", "0..*", "asociación")
]

# ---------------------------------------------------------------------------
# CRUD (según los archivos de crud/)
# ---------------------------------------------------------------------------
CRUD = [
    (
        "Cliente",
        "cliente_crud.py",
        [
            "validar_correo(correo)",
            "crear_cliente(db, nombre, correo)",
            "listar_clientes(db)",
            "buscar_cliente(db, cliente_id)",
            "actualizar_cliente(db, cliente_id, nombre, correo)",
            "eliminar_cliente(db, cliente_id)"
        ]
    ),
    (
        "Ingrediente",
        "ingrediente_crud.py",
        [
            "crear_ingrediente(db, nombre, tipo, cantidad, unidad_medida)",
            "listar_ingredientes(db)",
            "obtener_ingrediente(db, ingrediente_id)",
            "actualizar_ingrediente(db, ingrediente_id, nombre, tipo, cantidad, unidad_medida)",
            "eliminar_ingrediente(db, ingrediente_id)"
        ]
    ),
    (
        "Menu",
        "menu_crud.py",
        [
            "crear_menu(db, nombre, descripcion, precio, ingredientes)",
            "listar_menus(db)",
            "obtener_menu_por_id(db, menu_id)",
            "actualizar_menu(db, menu_id, nombre, descripcion, precio)",
            "reemplazar_ingredientes_menu(db, menu_id, ingredientes)",
            "agregar_o_actualizar_ingrediente_menu(db, menu_id, ingrediente_id, cantidad)",
            "quitar_ingrediente_menu(db, menu_id, ingrediente_id)",
            "eliminar_menu(db, menu_id)",
            "calcular_compra_menus(db, items)"
        ]
    ),
    (
        "Pedido",
        "pedido_crud.py",
        [
            "crear_pedido(db, cliente_id, descripcion, total, cantidad_menus)",
            "listar_pedidos(db)",
            "listar_pedidos_por_cliente(db, cliente_id)",
            "buscar_pedido(db, pedido_id)",
            "actualizar_pedido(db, pedido_id, cliente_id, descripcion, total, cantidad_menus)",
            "eliminar_pedido(db, pedido_id)"
        ]
    ),
    (
        "Estadísticas",
        "estadistica_crud.py",
        [
            "contar_pedidos_por_cliente(db)",
            "listar_pedidos_detallados(db, cliente_id=None)",
            "eliminar_pedido_completo(db, pedido_id)",
            "ventas_por_periodo(db, periodo)",
            "menus_mas_comprados(db, limite)",
            "ingredientes_mas_usados(db, limite)",
            "resumen_general(db)"
        ]
    )
]


def _centro(clase):
    return clase["x"] + clase["w"] / 2, clase["y"] + clase["h"] / 2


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


def _dibujar_clase(axes, clase):
    x, y, w, h = clase["x"], clase["y"], clase["w"], clase["h"]
    alto_titulo = 0.046

    axes.add_patch(Rectangle(
        (x, y), w, h,
        facecolor="#F8FAFC", edgecolor="#264653", linewidth=1.4
    ))
    axes.add_patch(Rectangle(
        (x, y + h - alto_titulo), w, alto_titulo,
        facecolor="#264653", edgecolor="#264653"
    ))
    axes.text(
        x + w / 2, y + h - alto_titulo / 2, clase["nombre"],
        ha="center", va="center", fontsize=10.5,
        fontweight="bold", color="white"
    )

    y_texto = y + h - alto_titulo - 0.030
    for linea in clase["atributos"]:
        axes.text(
            x + 0.012, y_texto, linea,
            ha="left", va="center", fontsize=7.8, family="DejaVu Sans"
        )
        y_texto -= 0.028

    if clase["notas"]:
        y_texto -= 0.004
        axes.plot(
            [x + 0.010, x + w - 0.010],
            [y_texto + 0.011, y_texto + 0.011],
            color="#264653", linewidth=0.7
        )
        y_texto -= 0.020
        for nota in clase["notas"]:
            axes.text(
                x + 0.012, y_texto, nota,
                ha="left", va="center", fontsize=6.9,
                family="DejaVu Sans", color="#B45309"
            )
            y_texto -= 0.024


def _pagina_clases(pdf):
    fig = Figure(figsize=(12, 8), dpi=150)
    fig.patch.set_facecolor("white")
    axes = fig.add_axes([0, 0, 1, 1])
    axes.set_xlim(0, 1)
    axes.set_ylim(0, 1)
    axes.axis("off")

    axes.text(
        0.5, 0.965,
        "Diagrama de clases · Sistema de Gestión de Restaurante",
        ha="center", va="center", fontsize=16, fontweight="bold"
    )
    axes.text(
        0.5, 0.935,
        "Modelos ORM (SQLAlchemy) · restricciones de unicidad y relaciones",
        ha="center", va="center", fontsize=9.5, color="#555555"
    )

    por_nombre = {clase["nombre"]: clase for clase in CLASES}

    for clase in CLASES:
        _dibujar_clase(axes, clase)

    for origen, destino, mult_origen, mult_destino, tipo in RELACIONES:
        clase_a = por_nombre[origen]
        clase_b = por_nombre[destino]
        centro_a = _centro(clase_a)
        centro_b = _centro(clase_b)
        punto_a = _punto_borde(clase_a, centro_b)
        punto_b = _punto_borde(clase_b, centro_a)

        axes.add_patch(FancyArrowPatch(
            punto_a, punto_b,
            arrowstyle="-", connectionstyle="arc3,rad=0",
            linewidth=1.2, color="#457B9D"
        ))

        signo = 0.016 if punto_a[0] < punto_b[0] else -0.016
        axes.text(
            punto_a[0] + signo, punto_a[1] + 0.014, mult_origen,
            ha="center", va="center", fontsize=7.6,
            fontweight="bold", color="#457B9D"
        )
        axes.text(
            punto_b[0] + signo, punto_b[1] + 0.014, mult_destino,
            ha="center", va="center", fontsize=7.6,
            fontweight="bold", color="#457B9D"
        )

    axes.text(
        0.5, 0.055,
        "Leyenda: 1 = exactamente uno · 0..* = cero o muchos · "
        "{FK} = clave foránea · {unique} = restricción única. "
        "Pedido–DetallePedido es asociación: eliminar_pedido bloquea si hay detalles. "
        "Menu–MenuIngrediente es composición: cascade='all, delete-orphan'.",
        ha="center", va="center", fontsize=7.2, color="#555555",
        wrap=True
    )
    axes.text(
        0.5, 0.022,
        "Las firmas de los CRUD están en la página 2.",
        ha="center", va="center", fontsize=8, color="#264653"
    )

    pdf.savefig(fig, bbox_inches="tight", facecolor="white")


def _pagina_crud(pdf):
    fig = Figure(figsize=(12, 8), dpi=150)
    fig.patch.set_facecolor("white")
    axes = fig.add_axes([0, 0, 1, 1])
    axes.set_xlim(0, 1)
    axes.set_ylim(0, 1)
    axes.axis("off")

    axes.text(
        0.5, 0.955,
        "Operaciones por entidad (CRUD + consultas)",
        ha="center", va="center", fontsize=16, fontweight="bold"
    )
    axes.text(
        0.5, 0.925,
        "Corresponde a los archivos de crud/ y a crud/estadistica_crud.py",
        ha="center", va="center", fontsize=9.5, color="#555555"
    )

    por_entidad = {entidad: (archivo, funciones) for entidad, archivo, funciones in CRUD}
    columnas = [
        (0.04, ["Cliente", "Ingrediente", "Pedido"]),
        (0.51, ["Menu", "Estadísticas"])
    ]

    ancho = 0.45
    for x, entidades in columnas:
        y = 0.875

        for entidad in entidades:
            archivo, funciones = por_entidad[entidad]
            alto = 0.065 + len(funciones) * 0.023
            top = y
            bottom = y - alto

            axes.add_patch(Rectangle(
                (x, bottom), ancho, alto,
                facecolor="#F8FAFC", edgecolor="#CBD5E1", linewidth=1.0
            ))
            axes.add_patch(Rectangle(
                (x, top - 0.045), ancho, 0.045,
                facecolor="#264653", edgecolor="#264653"
            ))
            axes.text(
                x + 0.015, top - 0.0225, f"{entidad}  ·  {archivo}",
                ha="left", va="center", fontsize=9,
                fontweight="bold", color="white"
            )

            for indice, funcion in enumerate(funciones):
                axes.text(
                    x + 0.018, top - 0.063 - indice * 0.023,
                    "• " + funcion,
                    ha="left", va="center", fontsize=7.1,
                    family="DejaVu Sans Mono", color="#1D3557"
                )

            y = bottom - 0.022

    axes.text(
        0.5, 0.035,
        "Documentación detallada: docs/DOCUMENTACION.md",
        ha="center", va="center", fontsize=8.5, color="#555555"
    )

    pdf.savefig(fig, bbox_inches="tight", facecolor="white")


def generar(ruta_salida="UML.pdf"):
    ruta = Path(ruta_salida)
    with PdfPages(ruta) as pdf:
        _pagina_clases(pdf)
        _pagina_crud(pdf)

    print(f"Diagrama generado: {ruta.resolve()}")


if __name__ == "__main__":
    generar()
