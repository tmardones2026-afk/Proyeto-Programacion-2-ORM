"""Consultas de apoyo para la interfaz gráfica.

Los CRUD de clientes, menús y pedidos provienen de las ramas del equipo.
Este módulo agrupa las consultas que usa la GUI: listados con datos del
cliente, eliminación de pedidos con detalle y estadísticas para los
gráficos. No reemplaza los CRUD originales.
"""

from datetime import date, datetime, timedelta

from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from crud.pedido_crud import eliminar_pedido
from models import (
    Cliente,
    DetallePedido,
    Ingrediente,
    Menu,
    MenuIngrediente,
    Pedido
)

MESES_CORTOS = [
    "ene", "feb", "mar", "abr", "may", "jun",
    "jul", "ago", "sep", "oct", "nov", "dic"
]


# ---------------------------------------------------------------------
# CONSULTAS PARA LAS TABLAS DE LA GUI
# ---------------------------------------------------------------------

def contar_pedidos_por_cliente(db: Session):
    filas = (
        db.query(Pedido.cliente_id, func.count(Pedido.id))
        .group_by(Pedido.cliente_id)
        .all()
    )
    return {cliente_id: total for cliente_id, total in filas}


def listar_pedidos_detallados(db: Session, cliente_id=None):
    consulta = (
        db.query(Pedido)
        .options(joinedload(Pedido.cliente))
        .order_by(Pedido.fecha_creacion.desc())
    )

    if cliente_id is not None:
        consulta = consulta.filter(Pedido.cliente_id == cliente_id)

    return [
        {
            "id": pedido.id,
            "cliente": pedido.cliente.nombre,
            "correo": pedido.cliente.correo,
            "descripcion": pedido.descripcion,
            "fecha": pedido.fecha_creacion,
            "total": pedido.total,
            "cantidad_menus": pedido.cantidad_menus
        }
        for pedido in consulta.all()
    ]


def eliminar_pedido_completo(db: Session, pedido_id: int):
    """Elimina primero los detalles y luego el pedido.

    El CRUD del equipo bloquea la eliminación cuando el pedido tiene
    detalles; la GUI necesita poder borrar pedidos de prueba o
    registrados por error.
    """
    pedido = db.get(Pedido, pedido_id)

    if pedido is None:
        raise ValueError("El pedido no existe.")

    detalles = db.query(DetallePedido).filter(
        DetallePedido.pedido_id == pedido_id
    ).all()

    for detalle in detalles:
        db.delete(detalle)

    db.flush()
    db.expire_all()

    return eliminar_pedido(db, pedido_id)


# ---------------------------------------------------------------------
# ESTADÍSTICAS PARA LOS GRÁFICOS
# ---------------------------------------------------------------------

def _a_fecha_local(fecha):
    if fecha is None:
        return None
    if isinstance(fecha, datetime):
        if fecha.tzinfo is not None:
            return fecha.astimezone().date()
        return fecha.date()
    return fecha


def _restar_meses(anio: int, mes: int, cantidad: int):
    indice = anio * 12 + (mes - 1) - cantidad
    return indice // 12, indice % 12 + 1


def ventas_por_periodo(db: Session, periodo: str = "diario"):
    filas = db.query(Pedido.fecha_creacion, Pedido.total).all()
    hoy = date.today()

    if periodo == "diario":
        dias = 14
        inicio = hoy - timedelta(days=dias - 1)
        etiquetas = [
            (inicio + timedelta(days=i)).strftime("%d/%m")
            for i in range(dias)
        ]
        valores = [0.0] * dias

        for fecha, total in filas:
            dia = _a_fecha_local(fecha)
            if dia is None:
                continue

            if inicio <= dia <= hoy:
                valores[(dia - inicio).days] += float(total or 0)

        return etiquetas, valores

    if periodo == "semanal":
        semanas = 8
        lunes_actual = hoy - timedelta(days=hoy.weekday())
        inicios = [
            lunes_actual - timedelta(weeks=semanas - 1 - i)
            for i in range(semanas)
        ]
        etiquetas = [
            f"Sem {inicio.strftime('%d/%m')}" for inicio in inicios
        ]
        valores = [0.0] * semanas

        for fecha, total in filas:
            dia = _a_fecha_local(fecha)
            if dia is None:
                continue

            lunes = dia - timedelta(days=dia.weekday())

            if lunes in inicios:
                valores[inicios.index(lunes)] += float(total or 0)

        return etiquetas, valores

    if periodo == "mensual":
        meses = 12
        claves = [
            _restar_meses(hoy.year, hoy.month, i)
            for i in range(meses - 1, -1, -1)
        ]
        etiquetas = [
            f"{MESES_CORTOS[mes - 1]} {str(anio)[2:]}"
            for anio, mes in claves
        ]
        valores = [0.0] * meses

        for fecha, total in filas:
            dia = _a_fecha_local(fecha)
            if dia is None:
                continue

            clave = (dia.year, dia.month)

            if clave in claves:
                valores[claves.index(clave)] += float(total or 0)

        return etiquetas, valores

    if periodo == "anual":
        fechas_validas = [
            _a_fecha_local(fecha)
            for fecha, _ in filas
            if _a_fecha_local(fecha) is not None
        ]
        anios = sorted({dia.year for dia in fechas_validas})

        if not anios:
            return [], []

        etiquetas = [str(anio) for anio in anios]
        valores = [0.0] * len(anios)

        for fecha, total in filas:
            dia = _a_fecha_local(fecha)
            if dia is None:
                continue

            valores[anios.index(dia.year)] += float(total or 0)

        return etiquetas, valores

    raise ValueError("Periodo de ventas no válido.")


def menus_mas_comprados(db: Session, limite: int = 8):
    total = func.sum(DetallePedido.cantidad)
    filas = (
        db.query(Menu.nombre, total)
        .join(DetallePedido, DetallePedido.menu_id == Menu.id)
        .group_by(Menu.id)
        .order_by(total.desc())
        .limit(limite)
        .all()
    )
    filas = list(reversed(filas))

    return (
        [fila[0] for fila in filas],
        [int(fila[1] or 0) for fila in filas]
    )


def ingredientes_mas_usados(db: Session, limite: int = 8):
    uso = func.sum(
        DetallePedido.cantidad * MenuIngrediente.cantidad_requerida
    )
    filas = (
        db.query(Ingrediente.nombre, Ingrediente.unidad_medida, uso)
        .join(
            MenuIngrediente,
            MenuIngrediente.ingrediente_id == Ingrediente.id
        )
        .join(
            DetallePedido,
            DetallePedido.menu_id == MenuIngrediente.menu_id
        )
        .group_by(Ingrediente.id, Ingrediente.nombre, Ingrediente.unidad_medida)
        .order_by(uso.desc())
        .limit(limite)
        .all()
    )
    filas = list(reversed(filas))

    etiquetas = [
        f"{nombre} ({unidad})".strip() if unidad else nombre
        for nombre, unidad, _ in filas
    ]
    valores = [float(fila[2] or 0) for fila in filas]

    return etiquetas, valores


def resumen_general(db: Session):
    total_ventas = db.query(
        func.coalesce(func.sum(Pedido.total), 0.0)
    ).scalar() or 0.0
    total_pedidos = db.query(func.count(Pedido.id)).scalar() or 0

    hoy = date.today()
    pedidos_hoy = 0

    for (fecha,) in db.query(Pedido.fecha_creacion).all():
        dia = _a_fecha_local(fecha)

        if dia is not None and dia == hoy:
            pedidos_hoy += 1

    ticket = (total_ventas / total_pedidos) if total_pedidos else 0.0

    return {
        "clientes": db.query(func.count(Cliente.id)).scalar() or 0,
        "menus": db.query(func.count(Menu.id)).scalar() or 0,
        "ingredientes": db.query(
            func.count(Ingrediente.id)
        ).scalar() or 0,
        "pedidos": total_pedidos,
        "ventas": float(total_ventas),
        "ticket_promedio": float(ticket),
        "pedidos_hoy": pedidos_hoy
    }
