from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from models import (
    DetallePedido,
    Ingrediente,
    Menu,
    MenuIngrediente
)


def _validar_datos(nombre: str, descripcion: str, precio: float):
    nombre = (nombre or "").strip()
    descripcion = (descripcion or "").strip()

    if not nombre or not descripcion:
        raise ValueError("El nombre y la descripción son obligatorios.")

    if precio is None or precio <= 0:
        raise ValueError("El precio debe ser mayor que cero.")

    return nombre, descripcion, float(precio)


def _normalizar_ingredientes(ingredientes):
    if not ingredientes:
        raise ValueError("El menú debe tener al menos un ingrediente.")

    normalizados = []
    vistos = set()

    for ingrediente_id, cantidad in ingredientes:
        if ingrediente_id in vistos:
            raise ValueError(
                "No se puede repetir un ingrediente en el mismo menú."
            )

        if cantidad is None or cantidad <= 0:
            raise ValueError(
                "La cantidad de cada ingrediente debe ser mayor que cero."
            )

        vistos.add(ingrediente_id)
        normalizados.append((int(ingrediente_id), float(cantidad)))

    return normalizados


def _comprobar_ingredientes(db: Session, ingredientes):
    ids = [ingrediente_id for ingrediente_id, _ in ingredientes]
    filas = db.query(Ingrediente.id).filter(Ingrediente.id.in_(ids)).all()
    encontrados = {fila[0] for fila in filas}

    if len(encontrados) != len(ids):
        raise ValueError("Alguno de los ingredientes seleccionados no existe.")


def crear_menu(
    db: Session,
    nombre: str,
    descripcion: str,
    precio: float,
    ingredientes
):
    nombre, descripcion, precio = _validar_datos(
        nombre, descripcion, precio
    )
    ingredientes = _normalizar_ingredientes(ingredientes)
    _comprobar_ingredientes(db, ingredientes)

    existente = db.query(Menu).filter(Menu.nombre.ilike(nombre)).first()
    if existente:
        raise ValueError("Ya existe un menú con ese nombre.")

    menu = Menu(
        nombre=nombre,
        descripcion=descripcion,
        precio=precio
    )
    db.add(menu)

    try:
        db.flush()

        for ingrediente_id, cantidad in ingredientes:
            db.add(MenuIngrediente(
                menu_id=menu.id,
                ingrediente_id=ingrediente_id,
                cantidad_requerida=cantidad
            ))

        db.commit()
        db.refresh(menu)
    except IntegrityError:
        db.rollback()
        raise ValueError("No se pudo guardar el menú.")

    return menu


def listar_menus(db: Session):
    return (
        db.query(Menu)
        .options(joinedload(Menu.ingredientes))
        .order_by(Menu.nombre)
        .all()
    )


def obtener_menu(db: Session, menu_id: int):
    return (
        db.query(Menu)
        .options(
            joinedload(Menu.ingredientes)
            .joinedload(MenuIngrediente.ingrediente)
        )
        .filter(Menu.id == menu_id)
        .first()
    )


def actualizar_menu(
    db: Session,
    menu_id: int,
    nombre: str,
    descripcion: str,
    precio: float,
    ingredientes
):
    menu = db.get(Menu, menu_id)

    if menu is None:
        raise ValueError("El menú no existe.")

    nombre, descripcion, precio = _validar_datos(
        nombre, descripcion, precio
    )
    ingredientes = _normalizar_ingredientes(ingredientes)
    _comprobar_ingredientes(db, ingredientes)

    duplicado = db.query(Menu).filter(
        Menu.nombre.ilike(nombre),
        Menu.id != menu_id
    ).first()

    if duplicado:
        raise ValueError("Ya existe otro menú con ese nombre.")

    menu.nombre = nombre
    menu.descripcion = descripcion
    menu.precio = precio

    try:
        relaciones = db.query(MenuIngrediente).filter(
            MenuIngrediente.menu_id == menu_id
        ).all()

        for relacion in relaciones:
            db.delete(relacion)

        db.flush()

        for ingrediente_id, cantidad in ingredientes:
            db.add(MenuIngrediente(
                menu_id=menu_id,
                ingrediente_id=ingrediente_id,
                cantidad_requerida=cantidad
            ))

        db.commit()
        db.refresh(menu)
    except IntegrityError:
        db.rollback()
        raise ValueError("No se pudo actualizar el menú.")

    return menu


def eliminar_menu(db: Session, menu_id: int):
    menu = db.get(Menu, menu_id)

    if menu is None:
        raise ValueError("El menú no existe.")

    en_pedidos = db.query(DetallePedido).filter(
        DetallePedido.menu_id == menu_id
    ).first()

    if en_pedidos:
        raise ValueError(
            "No se puede eliminar el menú porque aparece en pedidos "
            "registrados."
        )

    relaciones = db.query(MenuIngrediente).filter(
        MenuIngrediente.menu_id == menu_id
    ).all()

    for relacion in relaciones:
        db.delete(relacion)

    db.flush()
    db.delete(menu)
    db.commit()
    return True
