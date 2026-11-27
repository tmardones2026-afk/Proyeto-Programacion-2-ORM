"""Funciones para generar los gráficos estadísticos del restaurante.

Ubicación solicitada en la pauta: ``graficos.py`` en la raíz del proyecto.
Las consultas a la base de datos viven en ``crud.estadistica_crud`` y este
módulo se encarga de transformar esos datos en figuras de Matplotlib.

Funciones principales:
    - consultar_ventas(db, periodo)
    - consultar_menus_mas_comprados(db)
    - consultar_ingredientes_mas_usados(db)
    - crear_grafico_barras(etiquetas, valores, titulo, color)
    - crear_grafico_pastel(etiquetas, valores, titulo)
"""

import matplotlib

matplotlib.use("Agg")

from matplotlib.figure import Figure

from crud.estadistica_crud import (
    ingredientes_mas_usados as _ingredientes_mas_usados,
    menus_mas_comprados as _menus_mas_comprados,
    resumen_general as _resumen_general,
    ventas_por_periodo as _ventas_por_periodo
)

COLORES = [
    "#4cc9f0", "#4361ee", "#2a9d8f", "#f4a261", "#e63946",
    "#9b59b6", "#1abc9c", "#e67e22"
]


def consultar_ventas(db, periodo):
    """Retorna (etiquetas, valores) de ventas para el periodo indicado."""
    return _ventas_por_periodo(db, periodo)


def consultar_menus_mas_comprados(db, limite=8):
    """Retorna (nombres, cantidades) de los menús más comprados."""
    return _menus_mas_comprados(db, limite)


def consultar_ingredientes_mas_usados(db, limite=8):
    """Retorna (nombres, cantidades) de los ingredientes más usados."""
    return _ingredientes_mas_usados(db, limite)


def consultar_resumen(db):
    """Retorna el resumen general usado en las tarjetas."""
    return _resumen_general(db)


def crear_grafico_barras(
    etiquetas,
    valores,
    titulo="",
    color=COLORES[0],
    horizontal=False
):
    """Crea y retorna una Figure de Matplotlib con un gráfico de barras."""
    figura = Figure(figsize=(7, 4), dpi=100)
    ejes = figura.add_subplot(111)

    if horizontal:
        ejes.barh(etiquetas, valores, color=color, height=0.6)
        ejes.set_xlabel("Cantidad")
    else:
        ejes.bar(etiquetas, valores, color=color, width=0.6)
        ejes.set_ylabel("Valor")

    ejes.set_title(titulo)
    ejes.grid(axis="y" if not horizontal else "x", linestyle="--", alpha=0.4)
    figura.tight_layout()
    return figura


def crear_grafico_pastel(etiquetas, valores, titulo=""):
    """Crea y retorna una Figure con un gráfico de pastel."""
    figura = Figure(figsize=(7, 4), dpi=100)
    ejes = figura.add_subplot(111)

    if etiquetas and valores and sum(valores) > 0:
        ejes.pie(
            valores,
            labels=etiquetas,
            autopct="%1.1f%%",
            startangle=90,
            colors=COLORES[:len(etiquetas)],
            wedgeprops={"edgecolor": "white", "linewidth": 1}
        )
        ejes.set_title(titulo)

    return figura
