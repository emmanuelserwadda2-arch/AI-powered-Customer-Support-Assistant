

import json
import os
import sqlite3
from datetime import datetime, timezone

DATABASE_NAME = os.environ.get("GMD_DATABASE_NAME", "gmd_farm.db")


def get_connection():
    connection = sqlite3.connect(
        DATABASE_NAME,
        timeout=30
    )
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA busy_timeout = 30000")
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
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

        # Migrate existing databases safely.
        columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(orders)"
            ).fetchall()
        }

        if "idempotency_key" not in columns:
            connection.execute("""
                ALTER TABLE orders
                ADD COLUMN idempotency_key TEXT
            """)

        connection.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_orders_idempotency_key
            ON orders(idempotency_key)
            WHERE idempotency_key IS NOT NULL
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS order_sessions (
                customer_id TEXT PRIMARY KEY,
                session_data TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

        connection.commit()

    finally:
        connection.close()


def save_order_session(customer_id, session_data):
    if not customer_id:
        raise ValueError("Customer ID is required.")

    serialized_data = json.dumps(session_data)

    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO order_sessions (
                customer_id, session_data, updated_at
            )
            VALUES (?, ?, ?)
            ON CONFLICT(customer_id)
            DO UPDATE SET
                session_data = excluded.session_data,
                updated_at = excluded.updated_at
        """, (
            customer_id,
            serialized_data,
            datetime.now(timezone.utc).isoformat()
        ))

        connection.commit()

    finally:
        connection.close()


def get_order_session(customer_id):
    connection = get_connection()

    try:
        result = connection.execute("""
            SELECT session_data
            FROM order_sessions
            WHERE customer_id = ?
        """, (customer_id,)).fetchone()

        if result is None:
            return None

        return json.loads(result["session_data"])

    finally:
        connection.close()


def get_all_order_sessions():
    connection = get_connection()

    try:
        results = connection.execute("""
            SELECT customer_id, session_data
            FROM order_sessions
        """).fetchall()

        return {
            row["customer_id"]: json.loads(row["session_data"])
            for row in results
        }

    finally:
        connection.close()


def delete_order_session(customer_id):
    connection = get_connection()

    try:
        connection.execute("""
            DELETE FROM order_sessions
            WHERE customer_id = ?
        """, (customer_id,))

        connection.commit()

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
    print("GMD database initialized successfully!")
