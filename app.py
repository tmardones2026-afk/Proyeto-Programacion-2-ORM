"""Punto de entrada de la interfaz gráfica.

Uso:
    python app.py
"""

import models  # noqa: F401  (registra las tablas del ORM)
from database import Base, engine
from gui.app import ejecutar


def main():
    Base.metadata.create_all(bind=engine)
    ejecutar()


if __name__ == "__main__":
    main()
