
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from models import Ingrediente


def crear_ingrediente(
    db: Session,
    nombre: str,
    tipo: str,
    cantidad: float,
    unidad_medida: str
):
    # Validar los datos
    nombre = nombre.strip()
    tipo = tipo.strip()
    unidad_medida = unidad_medida.strip()

    if not nombre or not tipo or not unidad_medida:
        raise ValueError("Todos los campos son obligatorios.")

    if cantidad < 0:
        raise ValueError("La cantidad no puede ser negativa.")

    # Comprobar si ya existe un ingrediente con el mismo nombre y tipo
    existente = db.query(Ingrediente).filter(
        Ingrediente.nombre.ilike(nombre),
        Ingrediente.tipo.ilike(tipo)
    ).first()

    if existente:
        raise ValueError(
            "Ya existe un ingrediente con ese nombre y tipo."
        )

    # Crear el ingrediente
    ingrediente = Ingrediente(
        nombre=nombre,
        tipo=tipo,
        cantidad=cantidad,
        unidad_medida=unidad_medida
    )

    db.add(ingrediente)

    try:
        db.commit()
        db.refresh(ingrediente)
    except IntegrityError:
        db.rollback()
        raise ValueError("No se pudo guardar: ingrediente duplicado.")

    return ingrediente


def listar_ingredientes(db: Session):
    return db.query(Ingrediente).order_by(
        Ingrediente.nombre
    ).all()


def obtener_ingrediente(db: Session, ingrediente_id: int):
    return db.get(Ingrediente, ingrediente_id)


def actualizar_ingrediente(
    db: Session,
    ingrediente_id: int,
    nombre: str,
    tipo: str,
    cantidad: float,
    unidad_medida: str
):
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
        Ingrediente.tipo.ilike(tipo),
        Ingrediente.id != ingrediente_id
    ).first()

    if duplicado:
        raise ValueError(
            "Ya existe otro ingrediente con ese nombre y tipo."
        )

    ingrediente.nombre = nombre
    ingrediente.tipo = tipo
    ingrediente.cantidad = cantidad
    ingrediente.unidad_medida = unidad_medida

    try:
        db.commit()
        db.refresh(ingrediente)
    except IntegrityError:
        db.rollback()
        raise ValueError("No se pudo actualizar el ingrediente.")

    return ingrediente


def eliminar_ingrediente(db: Session, ingrediente_id: int):
    ingrediente = db.get(Ingrediente, ingrediente_id)

    if ingrediente is None:
        raise ValueError("El ingrediente no existe.")

    try:
        db.delete(ingrediente)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ValueError(
            "No se puede eliminar el ingrediente porque "
            "está relacionado con otros registros."
        )

    return True
