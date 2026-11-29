
from models import Cliente, Menu, Pedido, DetallePedido
import math

# Crear un carrito vacío
def crear_carrito():
    return {}


# Agregar un menú al carrito
def agregar_al_carrito(db, carrito, menu_id, cantidad):

    # Verificar que el menú exista
    menu = db.get(Menu, menu_id)

    if menu is None:
        raise ValueError("El menú no existe.")

    # Validar la cantidad
    if type(cantidad) is not int or cantidad <= 0:
        raise ValueError(
            "La cantidad debe ser un entero mayor a cero."
        )

    # Comprobar que el precio sea válido
    
    if (
        menu.precio is None
        or not math.isfinite(menu.precio)
        or menu.precio < 0
    ):
        raise ValueError("El menú tiene un precio inválido.")

    # Agregar o aumentar la cantidad
    if menu_id in carrito:
        carrito[menu_id] += cantidad
    else:
        carrito[menu_id] = cantidad

    return carrito



# QUITAR PRODUCTOS DEL CARRITO
def quitar_del_carrito(carrito, menu_id, cantidad=None):

    # Comprobar que el menú esté en el carrito
    if menu_id not in carrito:
        raise ValueError("El menú no está en el carrito.")

    # Si no indicamos cantidad, quitar todo el menú
    if cantidad is None:
        del carrito[menu_id]
        return carrito

    # Validar la cantidad
    if type(cantidad) is not int or cantidad <= 0:
        raise ValueError(
            "La cantidad debe ser un entero mayor a cero."
        )

    # Restar la cantidad indicada
    if cantidad >= carrito[menu_id]:
        del carrito[menu_id]
    else:
        carrito[menu_id] -= cantidad

    return carrito




# VACIAR CARRITO
def vaciar_carrito(carrito):
    carrito.clear()
    return carrito



# CALCULAR TOTAL DEL CARRITO
def calcular_total(db, carrito):

    total = 0
    cantidad_total = 0

    for menu_id, cantidad in carrito.items():

        # Buscar el menú en la base de datos
        menu = db.get(Menu, menu_id)

        if menu is None:
            raise ValueError(
                f"El menú con ID {menu_id} no existe."
            )

        # Validar cantidad y precio
        if type(cantidad) is not int or cantidad <= 0:
            raise ValueError("Cantidad inválida en el carrito.")

                
        if (
            menu.precio is None
            or not math.isfinite(menu.precio)
            or menu.precio < 0
        ):
            raise ValueError("El menú tiene un precio inválido.")


        # Calcular subtotal
        subtotal = menu.precio * cantidad

        # Acumular los resultados
        total += subtotal
        cantidad_total += cantidad

    return total, cantidad_total



# CONFIRMAR COMPRA
def confirmar_compra(db, cliente_id, carrito):

    # 1. Comprobar que el cliente exista
    cliente = db.get(Cliente, cliente_id)

    if cliente is None:
        raise ValueError("El cliente no existe.")

    # 2. Comprobar que el carrito no esté vacío
    if not carrito:
        raise ValueError("El carrito está vacío.")

    # 3. Preparar los datos de la compra
    total = 0
    cantidad_total = 0
    productos = []

    for menu_id, cantidad in carrito.items():

        menu = db.get(Menu, menu_id)

        if menu is None:
            raise ValueError(
                f"El menú con ID {menu_id} no existe."
            )

        if type(cantidad) is not int or cantidad <= 0:
            raise ValueError("Cantidad inválida.")

        
        if (
            menu.precio is None
            or not math.isfinite(menu.precio)
            or menu.precio < 0
        ):
            raise ValueError("El menú tiene un precio inválido.")


        # Guardar el precio utilizado en la compra
        productos.append(
            (menu.id, menu.nombre, cantidad, menu.precio)
        )

        total += menu.precio * cantidad
        cantidad_total += cantidad

    # 4. Crear una descripción del pedido
    descripcion = ", ".join(
        f"{cantidad} x {nombre}"
        for _, nombre, cantidad, _ in productos
    )

    if len(descripcion) > 255:
        raise ValueError(
            "La descripción del pedido es demasiado larga."
        )

    try:
        # 5. Crear el pedido
        pedido = Pedido(
            cliente_id=cliente_id,
            descripcion=descripcion,
            total=total,
            cantidad_menus=cantidad_total
        )

        db.add(pedido)

        # Obtener el ID sin confirmar todavía
        db.flush()

        # 6. Crear los detalles del pedido
        for menu_id, nombre, cantidad, precio in productos:

            detalle = DetallePedido(
                pedido_id=pedido.id,
                menu_id=menu_id,
                cantidad=cantidad,
                precio_unitario=precio
            )

            db.add(detalle)

        # 7. Guardar el pedido y todos sus detalles
        db.commit()
        db.refresh(pedido)

    except Exception:
        # Deshacer los cambios si algo falla
        db.rollback()
        raise

    # 8. Vaciar el carrito después de guardar
    vaciar_carrito(carrito)

    return pedido
