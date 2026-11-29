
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


def confirmar_cambios(
    db,
    registro=None,
    mensaje_error="No se pudo completar la operación en la base de datos."
):
    """Confirma los cambios de la sesión y revierte en caso de error."""
    try:
        db.commit()
        if registro is not None:
            db.refresh(registro)
    except IntegrityError:
        db.rollback()
        raise ValueError(mensaje_error)
    except SQLAlchemyError as error:
        db.rollback()
        raise ValueError(f"{mensaje_error} ({error})")
