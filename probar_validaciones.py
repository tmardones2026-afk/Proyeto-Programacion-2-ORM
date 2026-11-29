
from database import Base
from database_pruebas import engine_pruebas, SessionPruebas
from models import Ingrediente, Menu, MenuIngrediente
from crud.ingrediente_crud import (
    crear_ingrediente,
    actualizar_ingrediente,
    eliminar_ingrediente,
    listar_ingredientes
)

Base.metadata.create_all(bind=engine_pruebas)
db = SessionPruebas()


def ejecutar_prueba(nombre, funcion):
    print(f"\n--- {nombre} ---")

    try:
        funcion()
        print("RESULTADO: Prueba completada")
    except Exception as error:
        db.rollback()
        print("ERROR INESPERADO:", error)


def prueba_cantidad_negativa():
    try:
        crear_ingrediente(
            db, "Ingrediente Negativo",
            "Vegetal", -10, "Unidades"
        )
        raise AssertionError("Se aceptó una cantidad negativa")
    except ValueError as error:
        assert "negativa" in str(error).lower()
        print("CORRECTO:", error)


def prueba_nombre_duplicado():
    ingrediente = db.query(Ingrediente).filter_by(
        nombre="Tomate"
    ).first()

    if ingrediente is None:
        crear_ingrediente(
            db, "Tomate", "Vegetal", 10, "Unidades"
        )

    try:
        crear_ingrediente(
            db, "Tomate", "Vegetal", 20, "Unidades"
        )
        raise AssertionError("Se aceptó un nombre duplicado")
    except ValueError as error:
        assert "existe" in str(error).lower() or "duplicado" in str(error).lower()
        print("CORRECTO:", error)


def prueba_actualizacion_duplicada():
    ingrediente = crear_ingrediente(
        db, "Temporal Validacion",
        "Vegetal", 5, "Unidades"
    )

    try:
        try:
            actualizar_ingrediente(
                db, ingrediente.id,
                "Tomate", "Vegetal", 5, "Unidades"
            )
            raise AssertionError("Se permitió duplicar un nombre")
        except ValueError as error:
            assert "existe" in str(error).lower()
            print("CORRECTO:", error)
    finally:
        db.rollback()
        eliminar_ingrediente(db, ingrediente.id)


def prueba_ingrediente_relacionado():
    ingrediente = crear_ingrediente(
        db, "Ingrediente Relacionado",
        "Vegetal", 10, "Unidades"
    )

    menu = Menu(
        nombre="Menu de prueba",
        descripcion="Prueba de relaciones",
        precio=1000
    )

    db.add(menu)
    db.commit()
    db.refresh(menu)

    relacion = MenuIngrediente(
        menu_id=menu.id,
        ingrediente_id=ingrediente.id,
        cantidad_requerida=1
    )

    db.add(relacion)
    db.commit()

    try:
        try:
            eliminar_ingrediente(db, ingrediente.id)
            raise AssertionError(
                "Se eliminó un ingrediente relacionado"
            )
        except ValueError as error:
            print("CORRECTO:", error)
    finally:
        db.rollback()
        db.delete(relacion)
        db.commit()
        db.delete(menu)
        db.commit()
        eliminar_ingrediente(db, ingrediente.id)


def prueba_persistencia():
    ingredientes = listar_ingredientes(db)

    assert any(
        i.nombre == "Tomate" for i in ingredientes
    ), "Tomate no aparece en la base de datos"

    print("CORRECTO: Tomate sigue guardado en SQLite")


try:
    ejecutar_prueba(
        "1. Cantidad negativa",
        prueba_cantidad_negativa
    )

    ejecutar_prueba(
        "2. Nombre duplicado",
        prueba_nombre_duplicado
    )

    ejecutar_prueba(
        "3. Actualizacion duplicada",
        prueba_actualizacion_duplicada
    )

    ejecutar_prueba(
        "4. Ingrediente relacionado",
        prueba_ingrediente_relacionado
    )

    ejecutar_prueba(
        "5. Persistencia",
        prueba_persistencia
    )

finally:
    db.close()
