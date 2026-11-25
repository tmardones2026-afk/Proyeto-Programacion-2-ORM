"""Carga datos de ejemplo para probar y demostrar la aplicación.

Uso:
    python seed.py

Es seguro ejecutarlo varias veces: solo crea lo que falta.
"""

import random
from datetime import datetime, timedelta

from crud.cliente_crud import crear_cliente
from crud.ingrediente_crud import crear_ingrediente
from crud.menu_crud import crear_menu
from database import Base, engine, SessionLocal
from models import Cliente, DetallePedido, Ingrediente, Menu, Pedido

INGREDIENTES = [
    ("Pan de completo", "Carbohidrato", 50, "Unidades"),
    ("Vienesa", "Proteína", 40, "Unidades"),
    ("Palta", "Vegetal", 20, "Unidades"),
    ("Tomate", "Vegetal", 30, "Unidades"),
    ("Mayonesa", "Condimento", 5, "Kilogramos"),
    ("Papas fritas", "Carbohidrato", 15, "Kilogramos"),
    ("Churrasco", "Proteína", 25, "Unidades"),
    ("Queso", "Lácteo", 10, "Kilogramos"),
    ("Lechuga", "Vegetal", 12, "Unidades"),
    ("Bebida cola", "Bebida", 60, "Unidades"),
    ("Harina", "Carbohidrato", 25, "Kilogramos"),
    ("Chocolate", "Otro", 8, "Kilogramos")
]

MENUS = [
    (
        "Completo Italiano",
        "Completo con vienesa, palta, tomate y mayonesa",
        3500,
        [
            ("Pan de completo", 1),
            ("Vienesa", 1),
            ("Palta", 0.5),
            ("Tomate", 0.5),
            ("Mayonesa", 0.05)
        ]
    ),
    (
        "Churrasco Italiano",
        "Churrasco con palta, tomate y mayonesa",
        4500,
        [
            ("Pan de completo", 1),
            ("Churrasco", 1),
            ("Palta", 0.5),
            ("Tomate", 0.5),
            ("Mayonesa", 0.05)
        ]
    ),
    (
        "Papas Fritas Grandes",
        "Porción grande de papas fritas",
        2500,
        [("Papas fritas", 0.3)]
    ),
    (
        "Hamburguesa Clásica",
        "Hamburguesa con queso, lechuga, tomate y mayonesa",
        5000,
        [
            ("Pan de completo", 1),
            ("Churrasco", 1),
            ("Queso", 0.05),
            ("Lechuga", 0.2),
            ("Tomate", 0.3),
            ("Mayonesa", 0.05)
        ]
    ),
    (
        "Brownie de Chocolate",
        "Brownie casero de chocolate",
        3000,
        [("Harina", 0.2), ("Chocolate", 0.15)]
    ),
    (
        "Bebida Cola",
        "Bebida cola individual",
        1500,
        [("Bebida cola", 1)]
    )
]

CLIENTES = [
    ("Diego Vásquez", "diego@correo.cl"),
    ("Tomás Mardones", "tomas@correo.cl"),
    ("Benjamín Arrué", "benjamin@correo.cl"),
    ("Paula Pastén", "paula@correo.cl")
]


def _buscar_ingrediente(db, nombre):
    return db.query(Ingrediente).filter(
        Ingrediente.nombre.ilike(nombre)
    ).first()


def _buscar_menu(db, nombre):
    return db.query(Menu).filter(Menu.nombre.ilike(nombre)).first()


def _buscar_cliente(db, correo):
    return db.query(Cliente).filter(
        Cliente.correo.ilike(correo)
    ).first()


def _sembrar_pedidos(db):
    random.seed(7)

    clientes = db.query(Cliente).all()
    menus = db.query(Menu).all()

    if not clientes or not menus:
        return

    ahora = datetime.now()

    for _ in range(24):
        fecha = ahora - timedelta(
            days=random.randint(0, 75),
            hours=random.randint(0, 8)
        )
        elegidos = random.sample(menus, k=random.randint(1, 2))

        pedido = Pedido(
            cliente_id=random.choice(clientes).id,
            descripcion="",
            total=0,
            cantidad_menus=0,
            fecha_creacion=fecha
        )
        db.add(pedido)
        db.flush()

        total = 0
        cantidad_total = 0
        partes = []

        for menu in elegidos:
            cantidad = random.randint(1, 3)
            db.add(DetallePedido(
                pedido_id=pedido.id,
                menu_id=menu.id,
                cantidad=cantidad,
                precio_unitario=menu.precio
            ))
            total += menu.precio * cantidad
            cantidad_total += cantidad
            partes.append(f"{cantidad}x {menu.nombre}")

        pedido.descripcion = ", ".join(partes)[:255]
        pedido.total = total
        pedido.cantidad_menus = cantidad_total

    db.commit()


def sembrar():
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:
        for nombre, tipo, cantidad, unidad in INGREDIENTES:
            if _buscar_ingrediente(db, nombre) is None:
                crear_ingrediente(db, nombre, tipo, cantidad, unidad)

        mapa_ingredientes = {
            ingrediente.nombre: ingrediente
            for ingrediente in db.query(Ingrediente).all()
        }

        for nombre, descripcion, precio, receta in MENUS:
            if _buscar_menu(db, nombre) is not None:
                continue

            items = [
                {
                    "ingrediente_id": mapa_ingredientes[ingrediente].id,
                    "cantidad_requerida": cantidad
                }
                for ingrediente, cantidad in receta
            ]
            crear_menu(db, nombre, descripcion, precio, items)

        for nombre, correo in CLIENTES:
            if _buscar_cliente(db, correo) is None:
                crear_cliente(db, nombre, correo)

        if db.query(Pedido).count() == 0:
            _sembrar_pedidos(db)

        print("Datos de ejemplo listos.")
        print(f"  Ingredientes: {db.query(Ingrediente).count()}")
        print(f"  Menús:        {db.query(Menu).count()}")
        print(f"  Clientes:     {db.query(Cliente).count()}")
        print(f"  Pedidos:      {db.query(Pedido).count()}")


if __name__ == "__main__":
    sembrar()
