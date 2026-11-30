import math
from sqlalchemy.orm import Session, joinedload

from database import confirmar_cambios
from models import Ingrediente, Menu, MenuIngrediente


def _es_numero_valido(valor) -> bool:
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        return False
    return not math.isnan(valor) and not math.isinf(valor)


def _validar_datos_menu(
    nombre: str, descripcion: str, precio: float
) -> tuple[str, str, float]:
    nombre_limpio = (nombre or "").strip()
    descripcion_limpia = (descripcion or "").strip()

    if not nombre_limpio or not descripcion_limpia:
        raise ValueError("El nombre y la descripción del menú son obligatorios.")

    if not _es_numero_valido(precio) or precio <= 0:
        raise ValueError("El precio del menú debe ser mayor a 0.")

    return nombre_limpio, descripcion_limpia, float(precio)


def _validar_y_resolver_ingredientes(
    db: Session,
    ingredientes_data: list[dict] | None,
) -> list[tuple[Ingrediente, float]]:
    """
    Valida que cada ingrediente exista en la BD, no esté repetido en la misma lista
    y tenga cantidad_requerida > 0.
    Espera elementos tipo: {"ingrediente_id": int, "cantidad_requerida": float}
    """
    if not ingredientes_data:
        raise ValueError("El menú debe tener al menos un ingrediente.")

    resueltos: list[tuple[Ingrediente, float]] = []
    ids_vistos: set[int] = set()

    for item in ingredientes_data:
        ingrediente_id = item.get("ingrediente_id")
        cantidad_requerida = item.get("cantidad_requerida")

        if ingrediente_id is None or cantidad_requerida is None:
            raise ValueError(
                "Cada ingrediente debe incluir 'ingrediente_id' y 'cantidad_requerida'."
            )

        if not _es_numero_valido(cantidad_requerida) or cantidad_requerida <= 0:
            raise ValueError(
                "La cantidad requerida de cada ingrediente debe ser mayor a 0."
            )

        if ingrediente_id in ids_vistos:
            raise ValueError(
                f"El ingrediente con ID {ingrediente_id} está duplicado en el menú."
            )

        ingrediente = db.get(Ingrediente, ingrediente_id)
        if ingrediente is None:
            raise ValueError(
                f"No existe un ingrediente registrado con ID {ingrediente_id}."
            )

        ids_vistos.add(ingrediente_id)
        resueltos.append((ingrediente, float(cantidad_requerida)))

    return resueltos


def crear_menu(
    db: Session,
    nombre: str,
    descripcion: str,
    precio: float,
    ingredientes: list[dict] | None = None,
):
    """
    Crea un menú con precio y asocia ingredientes existentes con su cantidad requerida.
    `ingredientes`: lista de dicts con {"ingrediente_id": int, "cantidad_requerida": float}.
    """
    nombre_limpio, descripcion_limpia, precio_valido = _validar_datos_menu(
        nombre, descripcion, precio
    )

    existente = db.query(Menu).filter(Menu.nombre.ilike(nombre_limpio)).first()
    if existente:
        raise ValueError("Ya existe un menú con ese nombre.")

    ingredientes_resueltos = _validar_y_resolver_ingredientes(db, ingredientes)

    menu = Menu(
        nombre=nombre_limpio,
        descripcion=descripcion_limpia,
        precio=precio_valido,
    )

    for ingrediente, cantidad_requerida in ingredientes_resueltos:
        menu.ingredientes.append(
            MenuIngrediente(
                ingrediente_id=ingrediente.id,
                cantidad_requerida=cantidad_requerida,
            )
        )

    db.add(menu)
    confirmar_cambios(
        db, menu, "No se pudo crear el menú por un error de integridad."
    )

    return menu


def listar_menus(db: Session):
    """Retorna todos los menús ordenados por nombre, cargando sus ingredientes."""
    return (
        db.query(Menu)
        .options(
            joinedload(Menu.ingredientes).joinedload(MenuIngrediente.ingrediente)
        )
        .order_by(Menu.nombre)
        .all()
    )


def obtener_menu_por_id(db: Session, menu_id: int):
    """Obtiene un menú por ID incluyendo sus relaciones de ingredientes."""
    menu = (
        db.query(Menu)
        .options(
            joinedload(Menu.ingredientes).joinedload(MenuIngrediente.ingrediente)
        )
        .filter(Menu.id == menu_id)
        .first()
    )
    if menu is None:
        raise ValueError("El menú no existe.")
    return menu


def actualizar_menu(
    db: Session,
    menu_id: int,
    nombre: str,
    descripcion: str,
    precio: float,
):
    """Actualiza los datos básicos (nombre, descripción, precio) de un menú."""
    menu = db.get(Menu, menu_id)
    if menu is None:
        raise ValueError("El menú no existe.")

    nombre_limpio, descripcion_limpia, precio_valido = _validar_datos_menu(
        nombre, descripcion, precio
    )

    duplicado = (
        db.query(Menu)
        .filter(
            Menu.nombre.ilike(nombre_limpio),
            Menu.id != menu_id,
        )
        .first()
    )
    if duplicado:
        raise ValueError("Ya existe otro menú con ese nombre.")

    menu.nombre = nombre_limpio
    menu.descripcion = descripcion_limpia
    menu.precio = precio_valido

    confirmar_cambios(db, menu, "No se pudo actualizar el menú.")

    return menu


def reemplazar_ingredientes_menu(
    db: Session,
    menu_id: int,
    ingredientes: list[dict],
):
    """
    Reemplaza por completo la lista de ingredientes y cantidades de un menú existente.
    """
    menu = obtener_menu_por_id(db, menu_id)
    ingredientes_resueltos = _validar_y_resolver_ingredientes(db, ingredientes)

    try:
        menu.ingredientes.clear()
        db.flush()

        for ingrediente, cantidad_requerida in ingredientes_resueltos:
            menu.ingredientes.append(
                MenuIngrediente(
                    ingrediente_id=ingrediente.id,
                    cantidad_requerida=cantidad_requerida,
                )
            )

        confirmar_cambios(
            db, menu, "No se pudieron actualizar los ingredientes del menú."
        )
    except Exception:
        db.rollback()
        raise

    return menu


def agregar_o_actualizar_ingrediente_menu(
    db: Session,
    menu_id: int,
    ingrediente_id: int,
    cantidad_requerida: float,
):
    """
    Agrega un ingrediente existente a un menú o actualiza su cantidad_requerida
    si ya estaba asociado al menú.
    """
    menu = obtener_menu_por_id(db, menu_id)

    if not _es_numero_valido(cantidad_requerida) or cantidad_requerida <= 0:
        raise ValueError("La cantidad requerida debe ser mayor a 0.")

    ingrediente = db.get(Ingrediente, ingrediente_id)
    if ingrediente is None:
        raise ValueError(f"No existe un ingrediente con ID {ingrediente_id}.")

    relacion = (
        db.query(MenuIngrediente)
        .filter(
            MenuIngrediente.menu_id == menu.id,
            MenuIngrediente.ingrediente_id == ingrediente.id,
        )
        .first()
    )

    if relacion:
        relacion.cantidad_requerida = float(cantidad_requerida)
    else:
        relacion = MenuIngrediente(
            menu_id=menu.id,
            ingrediente_id=ingrediente.id,
            cantidad_requerida=float(cantidad_requerida),
        )
        db.add(relacion)

    confirmar_cambios(
        db, menu, "No se pudo guardar el ingrediente en el menú."
    )

    return menu


def quitar_ingrediente_menu(db: Session, menu_id: int, ingrediente_id: int):
    """Quita un ingrediente específico de un menú existente."""
    menu = obtener_menu_por_id(db, menu_id)

    relacion = (
        db.query(MenuIngrediente)
        .filter(
            MenuIngrediente.menu_id == menu.id,
            MenuIngrediente.ingrediente_id == ingrediente_id,
        )
        .first()
    )

    if relacion is None:
        raise ValueError("Ese ingrediente no está asociado al menú.")

    db.delete(relacion)
    confirmar_cambios(
        db, menu, "No se pudo quitar el ingrediente del menú."
    )

    return menu


def eliminar_menu(db: Session, menu_id: int):
    """
    Elimina un menú y sus asociaciones en menu_ingredientes.
    Si tiene detalles de pedidos asociados, captura IntegrityError.
    """
    menu = obtener_menu_por_id(db, menu_id)

    if menu.detalles_pedido:
        raise ValueError(
            "No se puede eliminar el menú porque está asociado a pedidos."
        )

    for rel in list(menu.ingredientes):
        db.delete(rel)
    db.delete(menu)
    confirmar_cambios(
        db,
        mensaje_error=(
            "No se puede eliminar el menú porque está asociado a pedidos."
        ),
    )

    return True


def calcular_compra_menus(db: Session, items_compra: list[dict]) -> dict:
    """
    Calcula el total de compra a partir de los precios de los menús y las cantidades solicitadas,
    además de consolidar los ingredientes requeridos en total.
    `items_compra`: lista de dicts con {"menu_id": int, "cantidad": int}.
    """
    if not items_compra:
        raise ValueError("Debes indicar al menos un menú para calcular la compra.")

    detalle_menus = []
    total_compra = 0.0
    ingredientes_totales: dict[int, dict] = {}

    for item in items_compra:
        menu_id = item.get("menu_id")
        cantidad = item.get("cantidad")

        if (
            menu_id is None
            or cantidad is None
            or isinstance(cantidad, bool)
            or not isinstance(cantidad, int)
            or cantidad <= 0
        ):
            raise ValueError(
                "Cada elemento de compra debe tener 'menu_id' y 'cantidad' entera mayor a 0."
            )

        menu = obtener_menu_por_id(db, menu_id)
        subtotal = float(menu.precio) * cantidad
        total_compra += subtotal

        detalle_menus.append({
            "menu_id": menu.id,
            "nombre": menu.nombre,
            "precio_unitario": float(menu.precio),
            "cantidad": cantidad,
            "subtotal": subtotal,
        })

        for rel in menu.ingredientes:
            ing = rel.ingrediente
            req_total = float(rel.cantidad_requerida) * cantidad
            if ing.id not in ingredientes_totales:
                ingredientes_totales[ing.id] = {
                    "ingrediente_id": ing.id,
                    "nombre": ing.nombre,
                    "unidad_medida": ing.unidad_medida,
                    "cantidad_requerida_total": req_total,
                    "stock_disponible": float(ing.cantidad),
                }
            else:
                ingredientes_totales[ing.id]["cantidad_requerida_total"] += req_total

    return {
        "detalle_menus": detalle_menus,
        "total_compra": total_compra,
        "ingredientes_requeridos": list(ingredientes_totales.values()),
    }
