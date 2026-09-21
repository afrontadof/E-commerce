"""
CAPA DE DATOS (Data Layer)
--------------------------
Responsable exclusivamente de la conexión física a la base de datos
(SQLite en este ejemplo). Ninguna otra capa debe abrir conexiones a la
base de datos directamente: todo pasa por aquí (Single Responsibility).
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "store.db")


def get_connection():
    """Devuelve una conexión a la base de datos SQLite."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Crea las tablas necesarias si no existen y agrega datos de ejemplo."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            stock INTEGER NOT NULL
        )
        """
    )
    # Clientes registrados desde el formulario validado con regex.
    # COLLATE NOCASE: "Ana@x.com" y "ana@x.com" cuentan como el mismo correo.
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            phone TEXT NOT NULL,
            dni TEXT NOT NULL UNIQUE,
            username TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            postal_code TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()

    # Datos de ejemplo (solo si la tabla está vacía)
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        sample_products = [
            ("Laptop Lenovo ThinkPad", "Laptop de 14 pulgadas, 16GB RAM", 3200.00, 10),
            ("Mouse inalámbrico", "Mouse ergonómico con batería recargable", 45.50, 50),
            ("Teclado mecánico", "Teclado mecánico retroiluminado RGB", 120.00, 25),
        ]
        cursor.executemany(
            "INSERT INTO products (name, description, price, stock) VALUES (?, ?, ?, ?)",
            sample_products,
        )
        conn.commit()

    conn.close()
