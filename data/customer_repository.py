"""
CAPA DE DATOS (Data Layer) - Patrón Repository
-----------------------------------------------
Traduce las operaciones sobre clientes a sentencias SQL concretas.
Igual que ProductRepository: no valida nada, solo guarda y consulta.
"""

from data.database import get_connection
from data.models import Customer

# Solo estas columnas se pueden usar para buscar (evita armar SQL con texto libre).
_SEARCHABLE = ("email", "dni", "username")


class CustomerRepository:

    def get_all(self):
        conn = get_connection()
        rows = conn.execute("SELECT * FROM customers ORDER BY id DESC").fetchall()
        conn.close()
        return [Customer(**dict(row)) for row in rows]

    def get_by_email(self, email):
        return self._find("email", email)

    def get_by_dni(self, dni):
        return self._find("dni", dni)

    def get_by_username(self, username):
        return self._find("username", username)

    def create(self, customer: Customer):
        conn = get_connection()
        cursor = conn.execute(
            "INSERT INTO customers (full_name, email, phone, dni, username, password_hash, postal_code) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (customer.full_name, customer.email, customer.phone, customer.dni,
             customer.username, customer.password_hash, customer.postal_code),
        )
        conn.commit()
        new_id = cursor.lastrowid
        conn.close()
        return new_id

    def _find(self, column, value):
        assert column in _SEARCHABLE
        conn = get_connection()
        row = conn.execute(
            f"SELECT * FROM customers WHERE {column} = ?", (value,)
        ).fetchone()
        conn.close()
        return Customer(**dict(row)) if row else None
