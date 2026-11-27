
from datetime import datetime, timezone

from sqlalchemy import (
    Column, Integer, String, Float,
    DateTime, ForeignKey, UniqueConstraint
)
from sqlalchemy.orm import relationship

from database import Base


# TABLA CLIENTES
class Cliente(Base):
    __tablename__ = "clientes"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    correo = Column(String(150), unique=True, nullable=False)

    __table_args__ = (
        UniqueConstraint("nombre", name="uq_cliente_nombre"),
    )

    pedidos = relationship("Pedido", back_populates="cliente")


# TABLA INGREDIENTES
class Ingrediente(Base):
    __tablename__ = "ingredientes"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    tipo = Column(String(50), nullable=False)
    cantidad = Column(Float, nullable=False)
    unidad_medida = Column(String(30), nullable=False)

    __table_args__ = (
        UniqueConstraint("nombre", name="uq_ingrediente_nombre"),
        UniqueConstraint(
            "nombre", "tipo",
            name="uq_ingrediente_nombre_tipo"
        ),
    )

    menus = relationship(
        "MenuIngrediente",
        back_populates="ingrediente"
    )


# TABLA MENUS
class Menu(Base):
    __tablename__ = "menus"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    descripcion = Column(String(255), nullable=False)
    precio = Column(Float, nullable=False)

    ingredientes = relationship(
        "MenuIngrediente",
        back_populates="menu",
        cascade="all, delete-orphan"
    )

    detalles_pedido = relationship(
        "DetallePedido",
        back_populates="menu"
    )


# RELACION ENTRE MENUS E INGREDIENTES
class MenuIngrediente(Base):
    __tablename__ = "menu_ingredientes"

    id = Column(Integer, primary_key=True)
    menu_id = Column(
        Integer, ForeignKey("menus.id"), nullable=False
    )
    ingrediente_id = Column(
        Integer, ForeignKey("ingredientes.id"), nullable=False
    )
    cantidad_requerida = Column(Float, nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "menu_id", "ingrediente_id",
            name="uq_menu_ingrediente"
        ),
    )

    menu = relationship("Menu", back_populates="ingredientes")
    ingrediente = relationship(
        "Ingrediente", back_populates="menus"
    )


# TABLA PEDIDOS
class Pedido(Base):
    __tablename__ = "pedidos"

    id = Column(Integer, primary_key=True, index=True)
    cliente_id = Column(
        Integer, ForeignKey("clientes.id"), nullable=False
    )
    descripcion = Column(String(255), nullable=False)
    total = Column(Float, nullable=False)
    fecha_creacion = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    cantidad_menus = Column(Integer, nullable=False)

    cliente = relationship("Cliente", back_populates="pedidos")
    detalles = relationship(
        "DetallePedido",
        back_populates="pedido"
    )


# DETALLE DE LOS MENUS COMPRADOS
class DetallePedido(Base):
    __tablename__ = "detalle_pedidos"

    id = Column(Integer, primary_key=True)
    pedido_id = Column(
        Integer, ForeignKey("pedidos.id"), nullable=False
    )
    menu_id = Column(
        Integer, ForeignKey("menus.id"), nullable=False
    )
    cantidad = Column(Integer, nullable=False)
    precio_unitario = Column(Float, nullable=False)

    pedido = relationship("Pedido", back_populates="detalles")
    menu = relationship("Menu", back_populates="detalles_pedido")
