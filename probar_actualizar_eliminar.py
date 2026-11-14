
from database import SessionLocal
from crud.ingrediente_crud import (
    crear_ingrediente,
    actualizar_ingrediente,
    eliminar_ingrediente
)

db = SessionLocal()

try:
    # Crear un ingrediente temporal
    ingrediente = crear_ingrediente(
        db, "Prueba CRUD", "Vegetal", 10, "Unidades"
    )

    ingrediente_id = ingrediente.id
    print("CREADO:", ingrediente.nombre)

    # Actualizarlo
    actualizado = actualizar_ingrediente(
        db,
        ingrediente_id,
        "Prueba Actualizada",
        "Vegetal",
        25,
        "Unidades"
    )

    print("ACTUALIZADO:", actualizado.nombre, actualizado.cantidad)

    # Eliminarlo
    eliminar_ingrediente(db, ingrediente_id)
    print("ELIMINADO correctamente")

except ValueError as error:
    print("Error:", error)

finally:
    db.close()
