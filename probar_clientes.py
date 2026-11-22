
from database_pruebas import engine_pruebas, SessionPruebas
from database import Base
import models
from crud.cliente_crud import (
    crear_cliente,
    listar_clientes,
    buscar_cliente,
    actualizar_cliente,
    eliminar_cliente
)

import uuid

Base.metadata.create_all(bind=engine_pruebas)
db = SessionPruebas()

try:
    # Generamos un correo diferente en cada ejecución
    correo = f"prueba_{uuid.uuid4().hex[:8]}@gmail.com"

    # 1. CREAR CLIENTE
    print("\n--- CREAR CLIENTE ---")

    cliente = crear_cliente(
        db,
        "Carlos Pérez",
        correo
    )

    print("Cliente creado:", cliente.nombre)
    print("ID:", cliente.id)

    # 2. LISTAR CLIENTES
    print("\n--- LISTAR CLIENTES ---")

    clientes = listar_clientes(db)

    for c in clientes:
        print(c.id, c.nombre, c.correo)

    # 3. BUSCAR CLIENTE
    print("\n--- BUSCAR CLIENTE ---")

    encontrado = buscar_cliente(db, cliente.id)

    print("Cliente encontrado:", encontrado.nombre)

    # 4. PROBAR CORREO DUPLICADO
    print("\n--- PROBAR DUPLICADOS ---")

    try:
        crear_cliente(db, "Otro Nombre", correo)
    except ValueError as error:
        print("Validación correcta:", error)

    # 5. ACTUALIZAR CLIENTE
    print("\n--- ACTUALIZAR CLIENTE ---")

    actualizado = actualizar_cliente(
        db,
        cliente.id,
        "Carlos González",
        correo
    )

    print("Nuevo nombre:", actualizado.nombre)

    # 6. ELIMINAR CLIENTE
    print("\n--- ELIMINAR CLIENTE ---")

    eliminado = eliminar_cliente(db, cliente.id)

    print("¿Se eliminó correctamente?", eliminado)

except Exception as error:
    print("Ocurrió un error:", error)

finally:
    db.close()
