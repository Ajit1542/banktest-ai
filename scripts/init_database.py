
from app.core.init_db import create_tables
from app.core.config import DATABASE_PATH


def initialize_database():
    print("Initializing BankTest AI database...")

    create_tables(DATABASE_PATH)

    print(f"Database initialized successfully: {DATABASE_PATH}")


if __name__ == "__main__":
    initialize_database()
