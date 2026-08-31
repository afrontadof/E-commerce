"""
CAPA DE DATOS (Data Layer) - Patrón Repository
-----------------------------------------------
Esta clase es la única responsable de traducir operaciones de negocio
(guardar, buscar, actualizar, eliminar) a sentencias SQL concretas.

Si en el futuro se quisiera cambiar SQLite por PostgreSQL o MySQL, solo
este archivo tendría que modificarse; la capa de negocio no se entera
del cambio (Dependency Inversion / bajo acoplamiento).
"""

from data.database import get_connection
from data.models import Product


class ProductRepository:

    def get_all(self):
        conn = get_connection()
        rows = conn.execute("SELECT * FROM products ORDER BY id").fetchall()
        conn.close()
        return [Product(**dict(row)) for row in rows]

    def get_by_id(self, product_id):
        conn = get_connection()
        row = conn.execute(
            "SELECT * FROM products WHERE id = ?", (product_id,)
        ).fetchone()
        conn.close()
        return Product(**dict(row)) if row else None

    def create(self, product: Product):
        conn = get_connection()
        cursor = conn.execute(
            "INSERT INTO products (name, description, price, stock) VALUES (?, ?, ?, ?)",
            (product.name, product.description, product.price, product.stock),
        )
        conn.commit()
        new_id = cursor.lastrowid
        conn.close()
        return new_id

    def update(self, product: Product):
        conn = get_connection()
        conn.execute(
            "UPDATE products SET name = ?, description = ?, price = ?, stock = ? WHERE id = ?",
            (product.name, product.description, product.price, product.stock, product.id),
        )
        conn.commit()
        conn.close()

    def delete(self, product_id):
        conn = get_connection()
        conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
        conn.commit()
        conn.close()
