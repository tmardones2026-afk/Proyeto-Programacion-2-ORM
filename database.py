
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import declarative_base, sessionmaker

# La base de datos vive junto al código, sin depender del directorio
# desde el que se ejecute la aplicación.
RUTA_BASE = Path(__file__).resolve().parent
RUTA_DB = RUTA_BASE / "restaurante.db"
DATABASE_URL = f"sqlite:///{RUTA_DB.as_posix()}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Activar las claves foraneas de SQLite
@event.listens_for(engine, "connect")
def activar_claves_foraneas(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()
