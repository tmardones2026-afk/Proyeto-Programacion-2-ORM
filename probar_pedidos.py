
from database import Base
from database_pruebas import engine_pruebas, SessionPruebas

from crud.cliente_crud import crear_cliente, eliminar_cliente
from crud.pedido_crud import (
    crear_pedido,
    listar_pedidos,
    buscar_pedido,
    actualizar_pedido,
    eliminar_pedido
)

import models
import uuid


# Crear las tablas en la base de datos de pruebas
Base.metadata.create_all(bind=engine_pruebas)

# Abrir una sesión de pruebas
db = SessionPruebas()

cliente_id = None
pedido_id = None

try:
    # 1. CREAR CLIENTE DE PRUEBA
    print("\n--- CREAR CLIENTE DE PRUEBA ---")

    correo = f"pedido_{uuid.uuid4().hex[:8]}@gmail.com"

    cliente = crear_cliente(db, "Cliente de Prueba", correo)
    cliente_id = cliente.id

    print("Cliente creado:", cliente.nombre)
    print("ID del cliente:", cliente_id)

    # 2. CREAR PEDIDO
    print("\n--- CREAR PEDIDO ---")

    pedido = crear_pedido(
        db,
        cliente_id=cliente_id,
        descripcion="2 hamburguesas",
        total=10000,
        cantidad_menus=2
    )

    pedido_id = pedido.id

    print("Pedido creado:", pedido.id)
    print("Total:", pedido.total)
    print("Fecha:", pedido.fecha_creacion)

    # 3. LISTAR PEDIDOS
    print("\n--- LISTAR PEDIDOS ---")

    pedidos = listar_pedidos(db)

    for p in pedidos:
        print(p.id, p.descripcion, p.total)

    # 4. BUSCAR PEDIDO
    print("\n--- BUSCAR PEDIDO ---")

    encontrado = buscar_pedido(db, pedido_id)

    print("Pedido encontrado:", encontrado.descripcion)

    # 5. ACTUALIZAR PEDIDO
    print("\n--- ACTUALIZAR PEDIDO ---")

    actualizado = actualizar_pedido(
        db,
        pedido_id=pedido_id,
        cliente_id=cliente_id,
        descripcion="2 hamburguesas y 1 bebida",
        total=12000,
        cantidad_menus=3
    )

    print("Nueva descripción:", actualizado.descripcion)
    print("Nuevo total:", actualizado.total)
    print("Nueva cantidad:", actualizado.cantidad_menus)

    # 6. PROBAR CLIENTE INEXISTENTE
    print("\n--- VALIDAR CLIENTE INEXISTENTE ---")

    try:
        crear_pedido(
            db,
            cliente_id=-1,
            descripcion="Pedido inválido",
            total=5000,
            cantidad_menus=1
        )
        print("ERROR: Se aceptó un cliente inexistente.")

    except ValueError as error:
        print("Validación correcta:", error)

    # 7. ELIMINAR PEDIDO
    print("\n--- ELIMINAR PEDIDO ---")

    eliminar_pedido(db, pedido_id)
    pedido_id = None

    print("Pedido eliminado correctamente.")

    # 8. ELIMINAR CLIENTE DE PRUEBA
    print("\n--- ELIMINAR CLIENTE DE PRUEBA ---")

    eliminar_cliente(db, cliente_id)
    cliente_id = None

    print("Cliente eliminado correctamente.")

except Exception as error:
    db.rollback()
    print("\nOcurrió un error:", error)

finally:
    # Intentar limpiar los datos temporales si hubo un error
    if pedido_id is not None:
        try:
            eliminar_pedido(db, pedido_id)
        except Exception as error:
            db.rollback()
            print("No se pudo limpiar el pedido:", error)

    if cliente_id is not None:
        try:
            eliminar_cliente(db, cliente_id)
        except Exception as error:
            db.rollback()
            print("No se pudo limpiar el cliente:", error)

    db.close()
    print("\nSesión de pruebas cerrada.")
