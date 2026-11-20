from datetime import date, timedelta

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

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
# CRUD DE PEDIDOS
# ---------------------------------------------------------------------

def crear_pedido(db: Session, cliente_id: int, items):
    cliente = db.get(Cliente, cliente_id)

    if cliente is None:
        raise ValueError("El cliente seleccionado no existe.")

    if not items:
        raise ValueError("Debes agregar al menos un menú al pedido.")

    pedido = Pedido(
        cliente_id=cliente_id,
        descripcion="",
        total=0,
        cantidad_menus=0
    )
    db.add(pedido)

    total = 0.0
    cantidad_menus = 0
    partes = []

    try:
        db.flush()

        for menu_id, cantidad in items:
            cantidad = int(cantidad)

            if cantidad <= 0:
                raise ValueError(
                    "La cantidad de cada menú debe ser mayor que cero."
                )

            menu = db.get(Menu, menu_id)

            if menu is None:
                raise ValueError(
                    "Uno de los menús seleccionados ya no existe."
                )

            db.add(DetallePedido(
                pedido_id=pedido.id,
                menu_id=menu.id,
                cantidad=cantidad,
                precio_unitario=menu.precio
            ))

            total += menu.precio * cantidad
            cantidad_menus += cantidad
            partes.append(f"{cantidad}x {menu.nombre}")

        pedido.descripcion = ", ".join(partes)[:255]
        pedido.total = total
        pedido.cantidad_menus = cantidad_menus

        db.commit()
        db.refresh(pedido)
    except ValueError:
        db.rollback()
        raise
    except IntegrityError:
        db.rollback()
        raise ValueError("No se pudo registrar el pedido.")

    return obtener_pedido(db, pedido.id)


def _pedido_resumen(pedido: Pedido):
    return {
        "id": pedido.id,
        "cliente": pedido.cliente.nombre,
        "correo": pedido.cliente.correo,
        "descripcion": pedido.descripcion,
        "fecha": pedido.fecha_creacion,
        "total": pedido.total,
        "cantidad_menus": pedido.cantidad_menus
    }


def _pedido_detallado(pedido: Pedido):
    datos = _pedido_resumen(pedido)
    datos["items"] = [
        {
            "menu": detalle.menu.nombre,
            "cantidad": detalle.cantidad,
            "precio_unitario": detalle.precio_unitario,
            "subtotal": detalle.precio_unitario * detalle.cantidad
        }
        for detalle in pedido.detalles
    ]
    return datos


def listar_pedidos(db: Session, cliente_id=None):
    consulta = (
        db.query(Pedido)
        .options(joinedload(Pedido.cliente))
        .order_by(Pedido.fecha_creacion.desc())
    )

    if cliente_id is not None:
        consulta = consulta.filter(Pedido.cliente_id == cliente_id)

    return [_pedido_resumen(pedido) for pedido in consulta.all()]


def obtener_pedido(db: Session, pedido_id: int):
    pedido = (
        db.query(Pedido)
        .options(
            joinedload(Pedido.cliente),
            joinedload(Pedido.detalles).joinedload(DetallePedido.menu)
        )
        .filter(Pedido.id == pedido_id)
        .first()
    )

    if pedido is None:
        return None

    return _pedido_detallado(pedido)


def eliminar_pedido(db: Session, pedido_id: int):
    pedido = db.get(Pedido, pedido_id)

    if pedido is None:
        raise ValueError("El pedido no existe.")

    detalles = db.query(DetallePedido).filter(
        DetallePedido.pedido_id == pedido_id
    ).all()

    for detalle in detalles:
        db.delete(detalle)

    db.flush()
    db.delete(pedido)
    db.commit()
    return True


# ---------------------------------------------------------------------
# ESTADÍSTICAS PARA LOS GRÁFICOS
# ---------------------------------------------------------------------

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
            if fecha is None:
                continue

            dia = fecha.date()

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
        etiquetas = [f"Sem {inicio.strftime('%d/%m')}" for inicio in inicios]
        valores = [0.0] * semanas

        for fecha, total in filas:
            if fecha is None:
                continue

            dia = fecha.date()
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
            if fecha is None:
                continue

            clave = (fecha.year, fecha.month)

            if clave in claves:
                valores[claves.index(clave)] += float(total or 0)

        return etiquetas, valores

    if periodo == "anual":
        anios = sorted({
            fecha.year for fecha, _ in filas if fecha is not None
        })

        if not anios:
            return [], []

        etiquetas = [str(anio) for anio in anios]
        valores = [0.0] * len(anios)

        for fecha, total in filas:
            if fecha is None:
                continue

            valores[anios.index(fecha.year)] += float(total or 0)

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
        db.query(Ingrediente.nombre, uso)
        .join(
            MenuIngrediente,
            MenuIngrediente.ingrediente_id == Ingrediente.id
        )
        .join(
            DetallePedido,
            DetallePedido.menu_id == MenuIngrediente.menu_id
        )
        .group_by(Ingrediente.id)
        .order_by(uso.desc())
        .limit(limite)
        .all()
    )
    filas = list(reversed(filas))

    return (
        [fila[0] for fila in filas],
        [float(fila[1] or 0) for fila in filas]
    )


def resumen_general(db: Session):
    total_ventas = db.query(
        func.coalesce(func.sum(Pedido.total), 0.0)
    ).scalar() or 0.0
    total_pedidos = db.query(func.count(Pedido.id)).scalar() or 0

    hoy = date.today()
    pedidos_hoy = sum(
        1
        for (fecha,) in db.query(Pedido.fecha_creacion).all()
        if fecha is not None and fecha.date() == hoy
    )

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
