
import uuid

from database import Base
from database_pruebas import engine_pruebas, SessionPruebas
from models import Cliente, Pedido
from crud.pedido_crud import (
    crear_pedido,
    listar_pedidos_por_cliente
)


# Crear tablas solamente en pruebas.db
Base.metadata.create_all(bind=engine_pruebas)

db = SessionPruebas()

clientes_ids = []
pedidos_ids = []

try:
    print("\n--- CREAR CLIENTES DE PRUEBA ---")

    clientes = []

    for nombre in ["Carlos", "María", "Ana"]:
        cliente = Cliente(
            nombre=nombre,
            correo=f"{uuid.uuid4().hex}@prueba.com"
        )
        db.add(cliente)
        clientes.append(cliente)

    db.commit()

    for cliente in clientes:
        db.refresh(cliente)
        clientes_ids.append(cliente.id)

    carlos, maria, ana = clientes

    print("Tres clientes creados.")

    print("\n--- CREAR PEDIDOS ---")

    datos = [
        (carlos.id, "Hamburguesa", 5000, 1),
        (carlos.id, "Bebida", 2000, 1),
        (maria.id, "Pizza", 8000, 1)
    ]

    for cliente_id, descripcion, total, cantidad in datos:
        pedido = crear_pedido(
            db, cliente_id, descripcion, total, cantidad
        )
        pedidos_ids.append(pedido.id)

    print("Tres pedidos creados.")

    # PRUEBA 1: CARLOS TIENE DOS PEDIDOS
    print("\n--- PRUEBA 1: CARLOS ---")

    pedidos_carlos = listar_pedidos_por_cliente(
        db, carlos.id
    )

    assert len(pedidos_carlos) == 2
    assert all(
        pedido.cliente_id == carlos.id
        for pedido in pedidos_carlos
    )

    print("Carlos tiene 2 pedidos. Correcto.")

    # PRUEBA 2: MARÍA TIENE UN PEDIDO
    print("\n--- PRUEBA 2: MARÍA ---")

    pedidos_maria = listar_pedidos_por_cliente(
        db, maria.id
    )

    assert len(pedidos_maria) == 1
    assert pedidos_maria[0].cliente_id == maria.id

    print("María tiene 1 pedido. Correcto.")

    # PRUEBA 3: ANA NO TIENE PEDIDOS
    print("\n--- PRUEBA 3: ANA ---")

    pedidos_ana = listar_pedidos_por_cliente(
        db, ana.id
    )

    assert pedidos_ana == []

    print("Ana tiene una lista vacía. Correcto.")

    # PRUEBA 4: CLIENTE INEXISTENTE
    print("\n--- PRUEBA 4: CLIENTE INEXISTENTE ---")

    try:
        listar_pedidos_por_cliente(db, -1)

    except ValueError as error:
        assert "no existe" in str(error).lower()
        print("Validación correcta:", error)

    else:
        raise AssertionError(
            "Se aceptó un cliente inexistente."
        )

    print("\nTODAS LAS PRUEBAS FUERON EXITOSAS.")

finally:
    print("\n--- LIMPIAR DATOS TEMPORALES ---")

    try:
        db.rollback()

        for pedido_id in pedidos_ids:
            pedido = db.get(Pedido, pedido_id)
            if pedido is not None:
                db.delete(pedido)

        db.flush()

        for cliente_id in clientes_ids:
            cliente = db.get(Cliente, cliente_id)
            if cliente is not None:
                db.delete(cliente)

        db.commit()
        print("Datos temporales eliminados.")

    except Exception as error:
        db.rollback()
        print("Error durante la limpieza:", error)

    finally:
        db.close()
        print("Sesión de pruebas cerrada.")
