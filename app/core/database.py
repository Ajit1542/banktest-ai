from contextlib import contextmanager
from pathlib import Path
import sqlite3
from app.core.config import DATABASE_PATH, TEST_DATABASE_PATH

ACTIVE_DATABASE_PATH = DATABASE_PATH

def configure_database(database_path):
    global ACTIVE_DATABASE_PATH
    ACTIVE_DATABASE_PATH = database_path

@contextmanager
def get_connection(database_path=None):
    if database_path is None:
        database_path = ACTIVE_DATABASE_PATH

    connection = sqlite3.connect(
        database_path,
        timeout=5
    )

    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()