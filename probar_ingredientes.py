
from database import Base
from database_pruebas import engine_pruebas, SessionPruebas
import models  # noqa: F401  (registra las tablas del ORM)
from crud.ingrediente_crud import (
    crear_ingrediente,
    listar_ingredientes
)

Base.metadata.create_all(bind=engine_pruebas)
db = SessionPruebas()

try:
    # Crear un ingrediente de prueba
    ingrediente = crear_ingrediente(
        db,
        nombre="Tomate",
        tipo="Vegetal",
        cantidad=10,
        unidad_medida="Unidades"
    )

    print("Ingrediente creado:", ingrediente.nombre)

    # Mostrar todos los ingredientes
    print("\nLista de ingredientes:")

    for ingrediente in listar_ingredientes(db):
        print(
            ingrediente.id,
            ingrediente.nombre,
            ingrediente.tipo,
            ingrediente.cantidad,
            ingrediente.unidad_medida
        )

except ValueError as error:
    print("Error:", error)

finally:
    db.close()
