
from database import Base
from database_pruebas import engine_pruebas, SessionPruebas

from models import Cliente, Menu, Pedido, DetallePedido

from compra import (
    crear_carrito,
    agregar_al_carrito,
    quitar_del_carrito,
    vaciar_carrito,
    calcular_total,
    confirmar_compra
)

import uuid


# Crear las tablas exclusivamente en pruebas.db
Base.metadata.create_all(bind=engine_pruebas)

db = SessionPruebas()

try:
    print("\n--- PREPARAR DATOS DE PRUEBA ---")

    # Crear un cliente temporal
    cliente = Cliente(
        nombre="Cliente de Compra",
        correo=f"compra_{uuid.uuid4().hex}@gmail.com"
    )

    # Crear menús temporales
    hamburguesa = Menu(
        nombre="Hamburguesa de Prueba",
        descripcion="Hamburguesa para probar el carrito",
        precio=5000
    )

    bebida = Menu(
        nombre="Bebida de Prueba",
        descripcion="Bebida para probar el carrito",
        precio=2000
    )

    db.add_all([cliente, hamburguesa, bebida])
    db.commit()

    db.refresh(cliente)
    db.refresh(hamburguesa)
    db.refresh(bebida)

    # Guardar sus IDs
    cliente_id = cliente.id
    hamburguesa_id = hamburguesa.id
    bebida_id = bebida.id

    print("Cliente y menús de prueba creados.")

    # 1. CREAR CARRITO
    print("\n--- CREAR CARRITO ---")

    carrito = crear_carrito()
    print("Carrito inicial:", carrito)

    # 2. AGREGAR PRODUCTOS
    print("\n--- AGREGAR PRODUCTOS ---")

    agregar_al_carrito(db, carrito, hamburguesa_id, 3)
    agregar_al_carrito(db, carrito, bebida_id, 2)

    print("Carrito:", carrito)

    # 3. QUITAR UN PRODUCTO
    print("\n--- QUITAR PRODUCTOS ---")

    quitar_del_carrito(carrito, hamburguesa_id, 1)
    print("Carrito actualizado:", carrito)

    # 4. CALCULAR TOTAL
    print("\n--- CALCULAR TOTAL ---")

    total, cantidad = calcular_total(db, carrito)

    print("Total:", total)
    print("Cantidad de unidades:", cantidad)

    assert total == 14000
    assert cantidad == 4

    # 5. CONFIRMAR COMPRA
    print("\n--- CONFIRMAR COMPRA ---")

    pedido = confirmar_compra(db, cliente_id, carrito)
    pedido_id = pedido.id

    print("Pedido guardado con ID:", pedido_id)
    print("Total del pedido:", pedido.total)

    # 6. VERIFICAR DATOS GUARDADOS
    print("\n--- VERIFICAR DETALLES ---")

    detalles = db.query(DetallePedido).filter(
        DetallePedido.pedido_id == pedido_id
    ).all()

    for detalle in detalles:
        print(
            "Menú:", detalle.menu_id,
            "Cantidad:", detalle.cantidad,
            "Precio:", detalle.precio_unitario
        )

    assert len(detalles) == 2
    assert pedido.total == 14000
    assert pedido.cantidad_menus == 4
    assert carrito == {}

    print("\nTodas las comprobaciones fueron correctas.")

    # 7. PROBAR CARRITO VACÍO
    print("\n--- VALIDAR CARRITO VACÍO ---")

    try:
        confirmar_compra(db, cliente_id, carrito)
        raise AssertionError(
            "Se permitió confirmar un carrito vacío."
        )

    except ValueError as error:
        print("Validación correcta:", error)

    # 8. PROBAR VACIAR CARRITO
    print("\n--- VACIAR CARRITO ---")

    agregar_al_carrito(db, carrito, bebida_id, 1)
    vaciar_carrito(carrito)

    assert carrito == {}
    print("Carrito vaciado correctamente.")

    # 9. LIMPIAR DATOS DE PRUEBA
    print("\n--- LIMPIAR DATOS ---")

    # Primero eliminamos los detalles
    for detalle in detalles:
        db.delete(detalle)

    # Después eliminamos el pedido
    db.delete(pedido)

    # Finalmente, el cliente y los menús temporales
    db.delete(cliente)
    db.delete(hamburguesa)
    db.delete(bebida)

    db.commit()

    print("Datos temporales eliminados correctamente.")

except Exception as error:
    db.rollback()
    print("\nOcurrió un error:", error)
    print(
        "Si quedaron registros temporales, "
        "están únicamente en pruebas.db."
    )

finally:
    db.close()
    print("\nSesión de pruebas cerrada.")
