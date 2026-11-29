from database import Base
from database_pruebas import engine_pruebas, SessionPruebas
import models  # noqa: F401  (registra las tablas del ORM)
from crud.ingrediente_crud import crear_ingrediente
from crud.menu_crud import (
    crear_menu,
    listar_menus,
    actualizar_menu,
    agregar_o_actualizar_ingrediente_menu,
    quitar_ingrediente_menu,
    calcular_compra_menus,
    eliminar_menu,
)

Base.metadata.create_all(bind=engine_pruebas)
db = SessionPruebas()

try:
    # 1. Crear ingredientes de prueba si no existen
    for nombre, tipo, cant, unidad in [
        ("Carne vacuno", "Proteína", 20.0, "kg"),
        ("Papas", "Verdura", 50.0, "kg"),
        ("Arroz", "Grano", 30.0, "kg"),
        ("Ensalada mixta", "Verdura", 15.0, "kg"),
    ]:
        try:
            crear_ingrediente(db, nombre, tipo, cant, unidad)
        except ValueError:
            pass

    from models import Ingrediente
    carne = db.query(Ingrediente).filter_by(nombre="Carne vacuno").first()
    papas = db.query(Ingrediente).filter_by(nombre="Papas").first()
    arroz = db.query(Ingrediente).filter_by(nombre="Arroz").first()
    ensalada = db.query(Ingrediente).filter_by(nombre="Ensalada mixta").first()

    # 2. Crear menú con ingredientes existentes y cantidades
    menu1 = crear_menu(
        db,
        nombre="Lomo a lo pobre",
        descripcion="Lomo liso con papas fritas y huevo",
        precio=8900,
        ingredientes=[
            {"ingrediente_id": carne.id, "cantidad_requerida": 0.25},
            {"ingrediente_id": papas.id, "cantidad_requerida": 0.30},
        ],
    )
    print("Creado:", menu1.nombre, menu1.precio)

    # 3. Editar ingredientes (agregar uno y cambiar cantidad de otro)
    agregar_o_actualizar_ingrediente_menu(db, menu1.id, papas.id, 0.35)
    agregar_o_actualizar_ingrediente_menu(db, menu1.id, ensalada.id, 0.15)
    quitar_ingrediente_menu(db, menu1.id, ensalada.id)

    # 4. Actualizar precio/datos del menú
    actualizar_menu(
        db,
        menu_id=menu1.id,
        nombre="Lomo a lo pobre especial",
        descripcion="Lomo liso con papas fritas caseras",
        precio=9500,
    )

    # 5. Calcular compra usando precios de menús
    resumen = calcular_compra_menus(
        db,
        [{"menu_id": menu1.id, "cantidad": 3}]
    )
    print("Total compra (3 menús):", resumen["total_compra"])
    print("Ingredientes requeridos:", resumen["ingredientes_requeridos"])

    # 6. Listar y limpiar prueba
    print("Menús actuales:", [m.nombre for m in listar_menus(db)])
    eliminar_menu(db, menu1.id)
    print("Menú eliminado correctamente.")
finally:
    db.close()
