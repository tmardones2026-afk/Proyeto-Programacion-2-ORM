import re

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models import Cliente, Pedido

PATRON_CORREO = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _validar_datos(nombre: str, correo: str):
    nombre = (nombre or "").strip()
    correo = (correo or "").strip().lower()

    if not nombre or not correo:
        raise ValueError("El nombre y el correo son obligatorios.")

    if not PATRON_CORREO.match(correo):
        raise ValueError("El correo no tiene un formato válido.")

    return nombre, correo


def crear_cliente(db: Session, nombre: str, correo: str):
    nombre, correo = _validar_datos(nombre, correo)

    existente = db.query(Cliente).filter(
        Cliente.correo.ilike(correo)
    ).first()

    if existente:
        raise ValueError("Ya existe un cliente con ese correo.")

    cliente = Cliente(nombre=nombre, correo=correo)
    db.add(cliente)

    try:
        db.commit()
        db.refresh(cliente)
    except IntegrityError:
        db.rollback()
        raise ValueError("No se pudo guardar: el correo ya está registrado.")

    return cliente


def listar_clientes(db: Session):
    return db.query(Cliente).order_by(Cliente.nombre).all()


def obtener_cliente(db: Session, cliente_id: int):
    return db.get(Cliente, cliente_id)


def contar_pedidos_por_cliente(db: Session):
    filas = (
        db.query(Pedido.cliente_id, func.count(Pedido.id))
        .group_by(Pedido.cliente_id)
        .all()
    )
    return {cliente_id: total for cliente_id, total in filas}


def actualizar_cliente(
    db: Session,
    cliente_id: int,
    nombre: str,
    correo: str
):
    cliente = db.get(Cliente, cliente_id)

    if cliente is None:
        raise ValueError("El cliente no existe.")

    nombre, correo = _validar_datos(nombre, correo)

    duplicado = db.query(Cliente).filter(
        Cliente.correo.ilike(correo),
        Cliente.id != cliente_id
    ).first()

    if duplicado:
        raise ValueError("Ya existe otro cliente con ese correo.")

    cliente.nombre = nombre
    cliente.correo = correo

    try:
        db.commit()
        db.refresh(cliente)
    except IntegrityError:
        db.rollback()
        raise ValueError("No se pudo actualizar el cliente.")

    return cliente


def eliminar_cliente(db: Session, cliente_id: int):
    cliente = db.get(Cliente, cliente_id)

    if cliente is None:
        raise ValueError("El cliente no existe.")

    if db.query(Pedido).filter(Pedido.cliente_id == cliente_id).first():
        raise ValueError(
            "No se puede eliminar el cliente porque tiene pedidos "
            "registrados."
        )

    db.delete(cliente)
    db.commit()
    return True
