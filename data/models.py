"""
CAPA DE DATOS (Data Layer)
--------------------------
Define la estructura de la entidad de negocio "Producto" tal y como se
representa en la base de datos. No contiene lógica de negocio, solo la
forma de los datos (Separation of Concerns).
"""

from dataclasses import dataclass


@dataclass
class Product:
    id: int
    name: str
    description: str
    price: float
    stock: int

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "price": self.price,
            "stock": self.stock,
        }


@dataclass
class Customer:
    id: int
    full_name: str
    email: str
    phone: str
    dni: str
    username: str
    password_hash: str
    postal_code: str = None
    created_at: str = None

    def to_dict(self):
        # Nunca se expone el hash de la contraseña.
        return {
            "id": self.id,
            "full_name": self.full_name,
            "email": self.email,
            "phone": self.phone,
            "dni": self.dni,
            "username": self.username,
            "postal_code": self.postal_code,
            "created_at": self.created_at,
        }
