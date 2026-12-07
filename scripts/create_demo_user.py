"""
Crea un cliente de demostración para probar el login JWT.

Uso (desde la raíz del proyecto):
    python -m scripts.create_demo_user

Usuario: demo_user    Contraseña: Demo#2024
Pasa por CustomerService, así que se aplican las mismas validaciones y la
contraseña se guarda hasheada.
"""

from business.customer_service import CustomerService
from business.errors import ValidationError
from data.customer_repository import CustomerRepository
from data.database import init_db

DEMO = {
    "full_name": "Usuario Demo", "email": "demo@ejemplo.com", "phone": "987654321",
    "dni": "00000001", "username": "demo_user", "password": "Demo#2024",
    "password_confirm": "Demo#2024", "postal_code": "15001",
}

if __name__ == "__main__":
    init_db()
    try:
        CustomerService(CustomerRepository()).register_customer(DEMO)
        print("Cliente demo creado: demo_user / Demo#2024")
    except ValidationError as e:
        print("No se creó (¿ya existe?):", e.errors)
