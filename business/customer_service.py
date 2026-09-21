"""
CAPA DE NEGOCIO (Business Layer) - Clientes
--------------------------------------------
Reglas de negocio del registro de clientes:
    - Cada dato debe cumplir su expresión regular (ver validation_rules.py).
    - La contraseña de confirmación debe ser idéntica a la contraseña.
    - El correo, el DNI y el usuario no pueden estar ya registrados.
    - La contraseña jamás se guarda tal cual: se guarda su "hash".

Igual que ProductService, esta clase recibe el repositorio por el constructor
(inyección de dependencias), así que no sabe si los datos están en SQLite o
en otra parte. Tampoco conoce Flask ni los idiomas: si algo falla lanza
ValidationError con CLAVES de mensaje, que la presentación traduce.
"""

from werkzeug.security import generate_password_hash

from business.errors import ValidationError
from business.validation_rules import CUSTOMER_RULES, check_field, clean
from data.models import Customer


class CustomerService:

    def __init__(self, repository):
        self.repository = repository

    def list_customers(self):
        return self.repository.get_all()

    def register_customer(self, data):
        """Registra un cliente nuevo y devuelve su id.

        `data` es un diccionario con los campos del formulario. Lanza
        ValidationError si algún campo es inválido o ya está en uso.
        """
        # 1) Formato de cada campo (expresiones regulares)
        errors = self._validate_format(data)
        if errors:
            raise ValidationError(errors)

        # 2) Unicidad (regla de negocio que necesita consultar los datos)
        errors = self._validate_uniqueness(data)
        if errors:
            raise ValidationError(errors)

        customer = Customer(
            id=None,
            full_name=clean("full_name", data.get("full_name")),
            email=clean("email", data.get("email")).lower(),
            phone=clean("phone", data.get("phone")),
            dni=clean("dni", data.get("dni")),
            username=clean("username", data.get("username")),
            password_hash=generate_password_hash(data.get("password")),
            postal_code=clean("postal_code", data.get("postal_code")) or None,
        )
        return self.repository.create(customer)

    # --- Reglas de negocio internas ---
    def _validate_format(self, data):
        errors = {}
        for name in CUSTOMER_RULES:
            error = check_field(name, data.get(name))
            if error:
                errors[name] = error

        # La confirmación no es una regex: se compara con la contraseña.
        confirm = clean("password_confirm", data.get("password_confirm"))
        if not confirm:
            errors["password_confirm"] = "err_required"
        elif "password" not in errors and confirm != data.get("password"):
            errors["password_confirm"] = "err_password_mismatch"
        return errors

    def _validate_uniqueness(self, data):
        errors = {}
        if self.repository.get_by_email(clean("email", data.get("email"))):
            errors["email"] = "err_email_taken"
        if self.repository.get_by_dni(clean("dni", data.get("dni"))):
            errors["dni"] = "err_dni_taken"
        if self.repository.get_by_username(clean("username", data.get("username"))):
            errors["username"] = "err_username_taken"
        return errors
