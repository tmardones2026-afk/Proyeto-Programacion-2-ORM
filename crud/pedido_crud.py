
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from models import Pedido, Cliente


# CREAR PEDIDO (c)
def crear_pedido(
    db: Session,
    cliente_id: int,
    descripcion: str,
    total: float,
    cantidad_menus: int
):
    # Comprobar que el cliente exista
    cliente = db.get(Cliente, cliente_id)

    if cliente is None:
        raise ValueError("El cliente no existe.")

    # Validar los datos del pedido
    descripcion = descripcion.strip()

    if not descripcion:
        raise ValueError("La descripción es obligatoria.")

    if total < 0:
        raise ValueError("El total no puede ser negativo.")

    if cantidad_menus <= 0:
        raise ValueError("La cantidad de menús debe ser mayor a cero.")

    # Crear el objeto pedido
    pedido = Pedido(
        cliente_id=cliente_id,
        descripcion=descripcion,
        total=total,
        cantidad_menus=cantidad_menus
    )

    # Guardar en la base de datos
    db.add(pedido)

    try:
        db.commit()
        db.refresh(pedido)
    except IntegrityError:
        db.rollback()
        raise ValueError("No se pudo guardar el pedido.")

    return pedido


# LISTAR PEDIDOS
def listar_pedidos(db: Session):
    return db.query(Pedido).order_by(
        Pedido.fecha_creacion.desc()
    ).all()


def listar_pedidos_por_cliente(db: Session, cliente_id: int):

    # Comprobar que el cliente exista
    cliente = db.get(Cliente, cliente_id)

    if cliente is None:
        raise ValueError("El cliente no existe.")

    # Buscar solamente los pedidos de ese cliente
    pedidos = (
        db.query(Pedido)
        .filter(Pedido.cliente_id == cliente_id)
        .order_by(Pedido.fecha_creacion.desc())
        .all()
    )

    return pedidos


# BUSCAR PEDIDO (r)
def buscar_pedido(db: Session, pedido_id: int):
    pedido = db.get(Pedido, pedido_id)

    if pedido is None:
        raise ValueError("El pedido no existe.")

    return pedido


# ACTUALIZAR PEDIDO (u)
def actualizar_pedido(
    db: Session,
    pedido_id: int,
    cliente_id: int,
    descripcion: str,
    total: float | None = None,
    cantidad_menus: int | None = None
):
    # Buscar el pedido que queremos modificar
    pedido = buscar_pedido(db, pedido_id)

    # En pedidos con detalles, el total y la cantidad se derivan de ellos.
    # Se pueden editar el cliente y la descripción, pero no los montos.
    if pedido.detalles and (total is not None or cantidad_menus is not None):
        raise ValueError(
            "El total y la cantidad de menús se calculan desde los "
            "detalles del pedido y no se pueden editar manualmente."
        )

    # Comprobar que el cliente exista
    cliente = db.get(Cliente, cliente_id)

    if cliente is None:
        raise ValueError("El cliente no existe.")

    # Validar los nuevos datos
    descripcion = descripcion.strip()

    if not descripcion:
        raise ValueError("La descripción es obligatoria.")

    if total is not None:
        if total < 0:
            raise ValueError("El total no puede ser negativo.")
        pedido.total = total

    if cantidad_menus is not None:
        if cantidad_menus <= 0:
            raise ValueError(
                "La cantidad de menús debe ser mayor a cero."
            )
        pedido.cantidad_menus = cantidad_menus

    # Modificar los atributos del pedido
    pedido.cliente_id = cliente_id
    pedido.descripcion = descripcion

    # Guardamos en la base de datos
    try:
        db.commit()
        db.refresh(pedido)

    except IntegrityError:
        db.rollback()
        raise ValueError(
            "No se pudo actualizar el pedido."
        )

    return pedido


# ELIMINAR PEDIDO (d)
def eliminar_pedido(db: Session, pedido_id: int):

    # Buscar el pedido. La relación detalles usa cascade, por lo que
    # también se eliminan sus líneas de compra.
    pedido = buscar_pedido(db, pedido_id)

    # Intentar eliminarlo
    try:
        db.delete(pedido)
        db.commit()

    except IntegrityError:
        db.rollback()
        raise ValueError(
            "No se pudo eliminar el pedido."
        )

    return True
