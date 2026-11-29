
import re

from sqlalchemy.orm import Session

from database import confirmar_cambios
from models import Cliente


def validar_correo(correo):
    """Valida el formato básico de un correo electrónico."""
    patron = r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$"

    if not re.match(patron, correo):
        raise ValueError("El correo electrónico no es válido.")


def crear_cliente(db: Session, nombre: str, correo: str):
    """Registra un nuevo cliente validando nombre y correo único."""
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

    cliente = Cliente(
        nombre=nombre,
        correo=correo
    )

    db.add(cliente)
    confirmar_cambios(db, cliente, "No se pudo guardar el cliente.")

    return cliente


def listar_clientes(db: Session):
    """Retorna todos los clientes ordenados alfabéticamente por nombre."""
    return db.query(Cliente).order_by(
        Cliente.nombre
    ).all()


def buscar_cliente(db: Session, cliente_id: int):
    """Busca un cliente por ID o lanza ValueError si no existe."""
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
    """Actualiza el nombre y el correo único de un cliente existente."""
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

    cliente.nombre = nombre
    cliente.correo = correo

    confirmar_cambios(db, cliente, "No se pudo actualizar el cliente.")

    return cliente


def eliminar_cliente(db: Session, cliente_id: int):
    """Elimina un cliente si no tiene pedidos asociados."""
    cliente = buscar_cliente(db, cliente_id)

    if cliente.pedidos:
        raise ValueError(
            "No se puede eliminar el cliente "
            "porque tiene pedidos asociados."
        )

    db.delete(cliente)
    confirmar_cambios(
        db,
        mensaje_error=(
            "No se puede eliminar el cliente porque tiene pedidos asociados."
        )
    )

    return True
