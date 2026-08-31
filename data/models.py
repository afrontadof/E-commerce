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
