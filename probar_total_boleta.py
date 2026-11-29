
import uuid

from database import Base
from database_pruebas import engine_pruebas, SessionPruebas

from models import Cliente, Menu, Pedido, DetallePedido
from compra import crear_carrito, agregar_al_carrito, confirmar_compra
from boleta import generar_boleta


# Trabajar exclusivamente con pruebas.db
Base.metadata.create_all(bind=engine_pruebas)

db = SessionPruebas()

cliente_id = None
menu_id = None
pedido_id = None

try:
    print("\n--- CREAR DATOS DE PRUEBA ---")

    cliente = Cliente(
        nombre="Cliente Prueba Total",
        correo=f"total_{uuid.uuid4().hex}@gmail.com"
    )

    menu = Menu(
        nombre="Hamburguesa de Prueba",
        descripcion="Producto temporal",
        precio=5000
    )

    db.add_all([cliente, menu])
    db.commit()

    cliente_id = cliente.id
    menu_id = menu.id

    # Crear una compra real
    carrito = crear_carrito()
    agregar_al_carrito(db, carrito, menu_id, 2)

    pedido = confirmar_compra(db, cliente_id, carrito)
    pedido_id = pedido.id

    assert pedido.total == 10000

    print("Pedido creado con total de $10.000.")

    # PRUEBA 1: BOLETA CORRECTA
    print("\n--- PRUEBA 1: TOTAL CORRECTO ---")

    boleta = generar_boleta(db, pedido_id)

    assert "10,000" in boleta

    print("Boleta correcta generada.")

    # PRUEBA 2: TOTAL INCORRECTO
    print("\n--- PRUEBA 2: TOTAL INCORRECTO ---")

    # Modificar el total solamente en memoria
    pedido.total = 15000

    try:
        generar_boleta(db, pedido_id)

    except ValueError as error:
        assert "no coincide" in str(error).lower()
        print("Inconsistencia detectada:", error)

    else:
        raise AssertionError(
            "La boleta aceptó un total incorrecto."
        )

    # Recuperar el valor original desde la BD
    db.refresh(pedido)

    assert pedido.total == 10000

    print("Total original recuperado correctamente.")

    print("\nTODAS LAS PRUEBAS FUERON EXITOSAS.")

finally:
    print("\n--- LIMPIAR DATOS TEMPORALES ---")

    try:
        db.rollback()

        if pedido_id is not None:
            detalles = db.query(DetallePedido).filter(
                DetallePedido.pedido_id == pedido_id
            ).all()

            for detalle in detalles:
                db.delete(detalle)

            db.flush()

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
