"""
CAPA DE NEGOCIO (Business Layer)
---------------------------------
Contiene las REGLAS DE NEGOCIO del sistema: validaciones, decisiones y
casos de uso. Esta capa NO sabe cómo se guardan los datos (no conoce
SQL ni SQLite): solo depende de una abstracción, el ProductRepository,
que recibe "inyectado" en el constructor (Dependency Inversion Principle).

De esta forma, la capa de presentación (Flask) nunca habla directamente
con la base de datos: siempre pasa por aquí.
"""

from data.models import Product


class BusinessRuleError(Exception):
    """Se lanza cuando una operación viola una regla de negocio."""
    pass


class ProductService:

    def __init__(self, repository):
        # Inyección de dependencias: el servicio no crea el repositorio,
        # lo recibe. Esto permite sustituirlo fácilmente (p. ej. en tests).
        self.repository = repository

    def list_products(self):
        return self.repository.get_all()

    def get_product(self, product_id):
        product = self.repository.get_by_id(product_id)
        if product is None:
            raise BusinessRuleError(f"El producto con id {product_id} no existe.")
        return product

    def create_product(self, name, description, price, stock):
        self._validate(name, price, stock)
        product = Product(id=None, name=name, description=description,
                           price=float(price), stock=int(stock))
        return self.repository.create(product)

    def update_product(self, product_id, name, description, price, stock):
        self._validate(name, price, stock)
        existing = self.get_product(product_id)  # lanza error si no existe
        existing.name = name
        existing.description = description
        existing.price = float(price)
        existing.stock = int(stock)
        self.repository.update(existing)

    def delete_product(self, product_id):
        self.get_product(product_id)  # lanza error si no existe
        self.repository.delete(product_id)

    # --- Reglas de negocio internas ---
    def _validate(self, name, price, stock):
        if not name or not name.strip():
            raise BusinessRuleError("El nombre del producto es obligatorio.")
        try:
            if float(price) <= 0:
                raise BusinessRuleError("El precio debe ser mayor que cero.")
        except (TypeError, ValueError):
            raise BusinessRuleError("El precio debe ser un número válido.")
        try:
            if int(stock) < 0:
                raise BusinessRuleError("El stock no puede ser negativo.")
        except (TypeError, ValueError):
            raise BusinessRuleError("El stock debe ser un número entero válido.")
