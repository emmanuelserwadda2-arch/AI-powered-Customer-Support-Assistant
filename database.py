
import os
import sqlite3

DATABASE_NAME = os.environ.get("GMD_DATABASE_NAME", "gmd_farm.db")


def get_connection():
    """Create a database connection configured for concurrent access."""
    connection = sqlite3.connect(
        DATABASE_NAME,
        timeout=30
    )

    connection.execute("PRAGMA busy_timeout = 30000")

    return connection


def initialize_database():
    """Initialize the database and configure SQLite for concurrent access."""

    connection = get_connection()

    try:
        connection.execute("PRAGMA journal_mode = WAL")

        connection.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY,
                product TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                customer_name TEXT NOT NULL,
                customer_contact TEXT NOT NULL,
                fulfilment TEXT NOT NULL,
                delivery_location TEXT,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        connection.commit()

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
    print("GMD database initialized successfully!")

