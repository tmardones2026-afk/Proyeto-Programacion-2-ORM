
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

# Base de datos exclusiva para pruebas, junto al código del proyecto
RUTA_BASE = Path(__file__).resolve().parent
RUTA_DB = RUTA_BASE / "pruebas.db"
DATABASE_URL = f"sqlite:///{RUTA_DB.as_posix()}"

engine_pruebas = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Activar claves foráneas también en las pruebas
@event.listens_for(engine_pruebas, "connect")
def activar_claves_foraneas(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

SessionPruebas = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine_pruebas
)
