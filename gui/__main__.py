"""Permite ejecutar la interfaz con: python -m gui"""

import models  # noqa: F401  (registra las tablas del ORM)
from database import Base, engine
from gui.app import ejecutar

if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    ejecutar()
