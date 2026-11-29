
from sqlalchemy.orm import Session

from database import confirmar_cambios
from models import Ingrediente


def crear_ingrediente(
    db: Session,
    nombre: str,
    tipo: str,
    cantidad: float,
    unidad_medida: str
):
    """Crea un ingrediente validando campos, cantidad >= 0 y nombre único."""
    # Validar los datos
    nombre = nombre.strip()
    tipo = tipo.strip()
    unidad_medida = unidad_medida.strip()

    if not nombre or not tipo or not unidad_medida:
        raise ValueError("Todos los campos son obligatorios.")

    if cantidad < 0:
        raise ValueError("La cantidad no puede ser negativa.")

    # El nombre del ingrediente debe ser único
    existente = db.query(Ingrediente).filter(
        Ingrediente.nombre.ilike(nombre)
    ).first()

    if existente:
        raise ValueError(
            "Ya existe un ingrediente con ese nombre."
        )

    # Crear el ingrediente
    ingrediente = Ingrediente(
        nombre=nombre,
        tipo=tipo,
        cantidad=cantidad,
        unidad_medida=unidad_medida
    )

    db.add(ingrediente)
    confirmar_cambios(
        db,
        ingrediente,
        "No se pudo guardar: ingrediente duplicado."
    )

    return ingrediente


def listar_ingredientes(db: Session):
    """Retorna todos los ingredientes ordenados por nombre."""
    return db.query(Ingrediente).order_by(
        Ingrediente.nombre
    ).all()


def obtener_ingrediente(db: Session, ingrediente_id: int):
    """Retorna un ingrediente por su ID o None si no existe."""
    return db.get(Ingrediente, ingrediente_id)


def actualizar_ingrediente(
    db: Session,
    ingrediente_id: int,
    nombre: str,
    tipo: str,
    cantidad: float,
    unidad_medida: str
):
    """Actualiza los datos de un ingrediente evitando duplicados por nombre."""
    ingrediente = db.get(Ingrediente, ingrediente_id)

    if ingrediente is None:
        raise ValueError("El ingrediente no existe.")

    nombre = nombre.strip()
    tipo = tipo.strip()
    unidad_medida = unidad_medida.strip()

    if not nombre or not tipo or not unidad_medida:
        raise ValueError("Todos los campos son obligatorios.")

    if cantidad < 0:
        raise ValueError("La cantidad no puede ser negativa.")

    duplicado = db.query(Ingrediente).filter(
        Ingrediente.nombre.ilike(nombre),
        Ingrediente.id != ingrediente_id
    ).first()

    if duplicado:
        raise ValueError(
            "Ya existe otro ingrediente con ese nombre."
        )

    ingrediente.nombre = nombre
    ingrediente.tipo = tipo
    ingrediente.cantidad = cantidad
    ingrediente.unidad_medida = unidad_medida

    confirmar_cambios(
        db,
        ingrediente,
        "No se pudo actualizar el ingrediente."
    )

    return ingrediente


def eliminar_ingrediente(db: Session, ingrediente_id: int):
    """Elimina un ingrediente si no está asociado a ningún menú."""
    ingrediente = db.get(Ingrediente, ingrediente_id)

    if ingrediente is None:
        raise ValueError("El ingrediente no existe.")

    db.delete(ingrediente)
    confirmar_cambios(
        db,
        mensaje_error=(
            "No se puede eliminar el ingrediente porque "
            "está relacionado con otros registros."
        )
    )

    return True
