
from database import Base
from database_pruebas import engine_pruebas, SessionPruebas

from models import Cliente, Menu, Pedido, DetallePedido
from compra import crear_carrito, agregar_al_carrito, confirmar_compra
from boleta import generar_boleta

import uuid


# Crear tablas solamente en pruebas.db
Base.metadata.create_all(bind=engine_pruebas)

db = SessionPruebas()

try:
    print("\n--- PREPARAR DATOS DE PRUEBA ---")

    # Crear cliente temporal
    cliente = Cliente(
        nombre="Cliente de Boleta",
        correo=f"boleta_{uuid.uuid4().hex}@gmail.com"
    )

    # Crear menús temporales
    hamburguesa = Menu(
        nombre="Hamburguesa de Prueba",
        descripcion="Hamburguesa para probar boletas",
        precio=5000
    )

    bebida = Menu(
        nombre="Bebida de Prueba",
        descripcion="Bebida para probar boletas",
        precio=2000
    )

    db.add_all([cliente, hamburguesa, bebida])
    db.commit()

    cliente_id = cliente.id
    hamburguesa_id = hamburguesa.id
    bebida_id = bebida.id

    print("Datos creados correctamente.")

    # 1. CREAR CARRITO
    print("\n--- CREAR CARRITO ---")

    carrito = crear_carrito()

    agregar_al_carrito(db, carrito, hamburguesa_id, 2)
    agregar_al_carrito(db, carrito, bebida_id, 2)

    print("Carrito:", carrito)

    # 2. CONFIRMAR COMPRA
    print("\n--- CONFIRMAR COMPRA ---")

    pedido = confirmar_compra(db, cliente_id, carrito)
    pedido_id = pedido.id

    print("Pedido creado:", pedido_id)

    # 3. GENERAR BOLETA
    print("\n--- BOLETA GENERADA ---")

    boleta = generar_boleta(db, pedido_id)

    print(boleta)

    assert "Cliente de Boleta" in boleta
    assert "Hamburguesa de Prueba" in boleta
    assert "Bebida de Prueba" in boleta
    assert "14,000" in boleta

    print("\nBoleta generada correctamente.")

    # 4. MODIFICAR PRECIO ACTUAL
    print("\n--- PROBAR PRECIO HISTÓRICO ---")

    hamburguesa.precio = 6000
    db.commit()

    print("Nuevo precio del menú:", hamburguesa.precio)

    boleta_historica = generar_boleta(db, pedido_id)

    print(boleta_historica)

    # Debe conservar el total original
    assert "14,000" in boleta_historica
    assert "5,000" in boleta_historica

    print("\nEl precio histórico se conservó correctamente.")

    # 5. PROBAR PEDIDO INEXISTENTE
    print("\n--- VALIDAR PEDIDO INEXISTENTE ---")

    try:
        generar_boleta(db, -1)
        raise AssertionError("Se aceptó un pedido inexistente.")

    except ValueError as error:
        print("Validación correcta:", error)

    # 6. LIMPIAR DATOS TEMPORALES
    print("\n--- LIMPIAR DATOS ---")

    detalles = db.query(DetallePedido).filter(
        DetallePedido.pedido_id == pedido_id
    ).all()

    for detalle in detalles:
        db.delete(detalle)

    db.flush()

    db.delete(pedido)
    db.flush()

    db.delete(cliente)
    db.delete(hamburguesa)
    db.delete(bebida)

    db.commit()

    print("Datos temporales eliminados correctamente.")
    print("\nTodas las pruebas fueron exitosas.")

except Exception as error:
    db.rollback()
    print("\nOcurrió un error:", error)
    print("Revisa si quedaron datos temporales en pruebas.db.")

finally:
    db.close()
    print("\nSesión de pruebas cerrada.")
