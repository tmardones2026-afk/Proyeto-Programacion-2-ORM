
import re

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from models import Cliente


def validar_correo(correo):
    patron = r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$"

    if not re.match(patron, correo):
        raise ValueError("El correo electrónico no es válido.")


def crear_cliente(db: Session, nombre: str, correo: str):

    nombre = nombre.strip()
    correo = correo.strip().lower()

    if not nombre or not correo:
        raise ValueError("Todos los campos son obligatorios.")

    validar_correo(correo)

    existente = db.query(Cliente).filter(
        Cliente.correo.ilike(correo)
    ).first()

    if existente:
        raise ValueError("Ya existe un cliente con ese correo.")

    duplicado_nombre = db.query(Cliente).filter(
        Cliente.nombre.ilike(nombre)
    ).first()

    if duplicado_nombre:
        raise ValueError("Ya existe un cliente con ese nombre.")

    cliente = Cliente(
        nombre=nombre,
        correo=correo
    )

    db.add(cliente)

    try:
        db.commit()
        db.refresh(cliente)
    except IntegrityError:
        db.rollback()
        raise ValueError("No se pudo guardar el cliente.")

    return cliente


def listar_clientes(db: Session):

    return db.query(Cliente).order_by(
        Cliente.nombre
    ).all()


def buscar_cliente(db: Session, cliente_id: int):

    cliente = db.get(Cliente, cliente_id)

    if cliente is None:
        raise ValueError("El cliente no existe.")

    return cliente


def actualizar_cliente(
    db: Session,
    cliente_id: int,
    nombre: str,
    correo: str
):

    cliente = buscar_cliente(db, cliente_id)

    nombre = nombre.strip()
    correo = correo.strip().lower()

    if not nombre or not correo:
        raise ValueError("Todos los campos son obligatorios.")

    validar_correo(correo)

    duplicado = db.query(Cliente).filter(
        Cliente.correo.ilike(correo),
        Cliente.id != cliente_id
    ).first()

    if duplicado:
        raise ValueError("Ese correo ya pertenece a otro cliente.")

    duplicado_nombre = db.query(Cliente).filter(
        Cliente.nombre.ilike(nombre),
        Cliente.id != cliente_id
    ).first()

    if duplicado_nombre:
        raise ValueError("Ya existe otro cliente con ese nombre.")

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

    cliente = buscar_cliente(db, cliente_id)
    
    if cliente.pedidos:
        raise ValueError(
            "No se puede eliminar el cliente "
            "porque tiene pedidos asociados."
        )

    try:
        db.delete(cliente)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ValueError(
            "No se puede eliminar el cliente porque tiene pedidos asociados."
        )

    return True
