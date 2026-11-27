
from database import Base
from database_pruebas import engine_pruebas, SessionPruebas

from models import Cliente, Menu, Pedido, DetallePedido
from crud.pedido_crud import crear_pedido, actualizar_pedido
from crud.cliente_crud import eliminar_cliente
from compra import crear_carrito, agregar_al_carrito, confirmar_compra

import uuid

# Este codigo ayuda a probar las conexiones par que no se pueda borrar a un cliente con pedidos o detalles
# Crear tablas exclusivamente en pruebas.db
Base.metadata.create_all(bind=engine_pruebas)

db = SessionPruebas()

cliente_id = None
menu_id = None
pedido_compra_id = None
pedido_manual_id = None

try:
    print("\n--- PREPARAR DATOS ---")

    cliente = Cliente(
        nombre="Cliente de Correcciones",
        correo=f"correcciones_{uuid.uuid4().hex}@gmail.com"
    )

    menu = Menu(
        nombre="Menú de Correcciones",
        descripcion="Producto temporal",
        precio=5000
    )

    db.add_all([cliente, menu])
    db.commit()

    cliente_id = cliente.id
    menu_id = menu.id

    # PRUEBA 1: CREAR COMPRA
    print("\n--- PRUEBA 1: CREAR COMPRA ---")

    carrito = crear_carrito()
    agregar_al_carrito(db, carrito, menu_id, 2)

    pedido = confirmar_compra(db, cliente_id, carrito)
    pedido_compra_id = pedido.id

    assert pedido.total == 10000
    assert pedido.cantidad_menus == 2
    assert len(pedido.detalles) == 1

    print("Compra creada correctamente.")

    # PRUEBA 2: PROTEGER PEDIDO CONFIRMADO
    print("\n--- PRUEBA 2: ACTUALIZAR PEDIDO ---")

    try:
        actualizar_pedido(
            db,
            pedido_compra_id,
            cliente_id,
            "Compra modificada",
            15000,
            2
        )
    except ValueError as error:
        assert "detalles" in str(error).lower()
        print("Actualización rechazada:", error)
    else:
        raise AssertionError(
            "Se permitió modificar un pedido confirmado."
        )

    db.expire_all()
    pedido = db.get(Pedido, pedido_compra_id)

    assert pedido.total == 10000
    assert pedido.descripcion != "Compra modificada"

    print("El pedido conserva sus datos originales.")

    # PRUEBA 3: PROTEGER CLIENTE CON PEDIDOS
    print("\n--- PRUEBA 3: ELIMINAR CLIENTE ---")

    try:
        eliminar_cliente(db, cliente_id)
    except ValueError as error:
        assert "pedidos asociados" in str(error).lower()
        print("Eliminación rechazada:", error)
    else:
        raise AssertionError(
            "Se permitió eliminar un cliente con pedidos."
        )

    db.expire_all()
    assert db.get(Cliente, cliente_id) is not None

    print("El cliente sigue existiendo.")

    # PRUEBA 4: ACTUALIZAR PEDIDO SIN DETALLES
    print("\n--- PRUEBA 4: PEDIDO SIN DETALLES ---")

    pedido_manual = crear_pedido(
        db,
        cliente_id,
        "Pedido manual",
        3000,
        1
    )

    pedido_manual_id = pedido_manual.id

    actualizado = actualizar_pedido(
        db,
        pedido_manual_id,
        cliente_id,
        "Pedido manual actualizado",
        4000,
        1
    )

    assert actualizado.total == 4000
    assert actualizado.descripcion == "Pedido manual actualizado"

    print("Pedido sin detalles actualizado correctamente.")

    print("\nTODAS LAS PRUEBAS FUERON EXITOSAS.")

except Exception as error:
    db.rollback()
    print("\nERROR EN LAS PRUEBAS:", error)
    raise

finally:
    # Eliminar solamente los registros creados por este script
    print("\n--- LIMPIAR DATOS TEMPORALES ---")

    try:
        db.rollback()

        for pedido_id in (pedido_compra_id, pedido_manual_id):
            if pedido_id is not None:
                detalles = db.query(DetallePedido).filter(
                    DetallePedido.pedido_id == pedido_id
                ).all()

                for detalle in detalles:
                    db.delete(detalle)

        db.flush()

        for pedido_id in (pedido_compra_id, pedido_manual_id):
            if pedido_id is not None:
                pedido = db.get(Pedido, pedido_id)
                if pedido is not None:
                    db.delete(pedido)

        db.flush()

        if cliente_id is not None:
            cliente = db.get(Cliente, cliente_id)
            if cliente is not None:
                db.delete(cliente)

        if menu_id is not None:
            menu = db.get(Menu, menu_id)
            if menu is not None:
                db.delete(menu)

        db.commit()
        print("Datos temporales eliminados.")

    except Exception as error:
        db.rollback()
        print("Error durante la limpieza:", error)

    finally:
        db.close()
        print("Sesión de pruebas cerrada.")
