
import uuid

from sqlalchemy import event

from database import Base
from database_pruebas import engine_pruebas, SessionPruebas
from models import Cliente, Menu, Pedido, DetallePedido

from compra import (
    crear_carrito,
    agregar_al_carrito,
    confirmar_compra
)


# Crear las tablas solamente en pruebas.db
Base.metadata.create_all(bind=engine_pruebas)

db = SessionPruebas()

cliente_id = None
menu_id = None


# Simular un error al guardar un detalle
def provocar_error(mapper, connection, target):
    raise RuntimeError("Error simulado al guardar un detalle.")


try:
    print("\n--- PREPARAR DATOS DE PRUEBA ---")

    cliente = Cliente(
        nombre="Cliente Rollback",
        correo=f"rollback_{uuid.uuid4().hex}@gmail.com"
    )

    menu = Menu(
        nombre="Menú Rollback",
        descripcion="Producto temporal de prueba",
        precio=5000
    )

    db.add_all([cliente, menu])
    db.commit()

    cliente_id = cliente.id
    menu_id = menu.id

    # 1. Preparar el carrito
    print("\n--- PRUEBA 1: CREAR CARRITO ---")

    carrito = crear_carrito()
    agregar_al_carrito(db, carrito, menu_id, 2)

    assert carrito == {menu_id: 2}

    print("Carrito creado correctamente:", carrito)

    # 2. Contar registros antes de la compra
    print("\n--- PRUEBA 2: CONTAR REGISTROS ---")

    pedidos_antes = db.query(Pedido).count()
    detalles_antes = db.query(DetallePedido).count()

    print("Pedidos antes:", pedidos_antes)
    print("Detalles antes:", detalles_antes)

    # 3. Provocar un fallo controlado
    print("\n--- PRUEBA 3: SIMULAR ERROR ---")

    event.listen(
        DetallePedido,
        "before_insert",
        provocar_error
    )

    error_detectado = False

    try:
        confirmar_compra(db, cliente_id, carrito)

    except RuntimeError as error:
        assert str(error) == (
            "Error simulado al guardar un detalle."
        )

        error_detectado = True
        print("Error esperado:", error)

    finally:
        # Desactivar el error simulado
        event.remove(
            DetallePedido,
            "before_insert",
            provocar_error
        )

    assert error_detectado, (
        "La compra no produjo el error esperado."
    )

    # 4. Verificar el rollback
    print("\n--- PRUEBA 4: VERIFICAR ROLLBACK ---")

    pedidos_despues = db.query(Pedido).count()
    detalles_despues = db.query(DetallePedido).count()

    print("Pedidos después:", pedidos_despues)
    print("Detalles después:", detalles_despues)

    assert pedidos_despues == pedidos_antes
    assert detalles_despues == detalles_antes

    print("No quedaron registros de la compra fallida.")

    # 5. Verificar que el carrito no se vació
    print("\n--- PRUEBA 5: VERIFICAR CARRITO ---")

    assert carrito == {menu_id: 2}

    print("El carrito conserva sus productos.")

    print("\nTODAS LAS PRUEBAS FUERON EXITOSAS.")

finally:
    # Cerrar cualquier transacción pendiente
    db.rollback()

    # Limpiar solamente los datos temporales
    print("\n--- LIMPIAR DATOS TEMPORALES ---")

    try:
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
