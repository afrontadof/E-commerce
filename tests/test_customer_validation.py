"""
Pruebas de la validación con expresiones regulares y del CustomerService.

Ejecutar desde la raíz del proyecto:
    python -m unittest discover -v

El servicio se prueba con un repositorio FALSO en memoria: no toca SQLite.
Esto es posible porque CustomerService recibe el repositorio por el constructor
(inyección de dependencias).
"""

import unittest

from business.customer_service import CustomerService
from business.errors import ValidationError
from business.validation_rules import check_field


class FakeCustomerRepository:
    def __init__(self):
        self.saved = []

    def get_all(self):
        return self.saved

    def _find(self, attr, value):
        return next((c for c in self.saved if getattr(c, attr).lower() == value.lower()), None)

    def get_by_email(self, email): return self._find("email", email)
    def get_by_dni(self, dni): return self._find("dni", dni)
    def get_by_username(self, username): return self._find("username", username)

    def create(self, customer):
        customer.id = len(self.saved) + 1
        self.saved.append(customer)
        return customer.id


class RegexTests(unittest.TestCase):

    def check(self, field, valid, invalid):
        for value in valid:
            self.assertIsNone(check_field(field, value), f"{field}: '{value}' debería ser válido")
        for value in invalid:
            self.assertIsNotNone(check_field(field, value), f"{field}: '{value}' debería ser inválido")

    def test_full_name(self):
        self.check("full_name",
                   ["María Quispe", "José Ñáñez", "Ana-Lucía O'Brien", "João Pereira"],
                   ["A", "Juan123", "   ", "Ana  Ruiz", "<script>"])

    def test_email(self):
        self.check("email",
                   ["ana@ejemplo.com", "a.b+c@sub.dominio.pe"],
                   ["ana@", "ana@ejemplo", "@ejemplo.com", "ana ejemplo@x.com"])

    def test_phone(self):
        self.check("phone",
                   ["987654321", "+51 987654321", "+51-987654321"],
                   ["98765432", "9876543210", "+51 98765", "abc123456"])

    def test_dni(self):
        self.check("dni", ["12345678", "00000001"], ["1234567", "123456789", "1234567a"])

    def test_username(self):
        self.check("username",
                   ["maria_q", "Ana2026", "abcd"],
                   ["1maria", "abc", "usuario_demasiado_largo", "ana-ruiz", "ana ruiz"])

    def test_password(self):
        self.check("password",
                   ["Abcdef1!", "Clave.Segura2026"],
                   ["abcdefg1!", "ABCDEFG1!", "Abcdefgh!", "Abcdefg1", "Ab1!"])

    def test_postal_code_is_optional(self):
        self.check("postal_code", ["", "15001"], ["1500", "150011", "abcde"])

    def test_required_fields_report_err_required(self):
        self.assertEqual(check_field("email", ""), "err_required")
        self.assertEqual(check_field("email", None), "err_required")


class CustomerServiceTests(unittest.TestCase):

    def setUp(self):
        self.repo = FakeCustomerRepository()
        self.service = CustomerService(self.repo)
        self.data = {
            "full_name": "María Quispe", "email": "Maria@Ejemplo.com", "phone": "+51 987654321",
            "dni": "12345678", "username": "maria_q", "password": "Abcdef1!",
            "password_confirm": "Abcdef1!", "postal_code": "",
        }

    def errors_of(self, data):
        with self.assertRaises(ValidationError) as ctx:
            self.service.register_customer(data)
        return ctx.exception.errors

    def test_valid_customer_is_saved_with_hashed_password(self):
        new_id = self.service.register_customer(self.data)
        saved = self.repo.saved[0]
        self.assertEqual(new_id, 1)
        self.assertEqual(saved.email, "maria@ejemplo.com")          # correo en minúsculas
        self.assertIsNone(saved.postal_code)                         # opcional vacío -> None
        self.assertNotIn("Abcdef1!", saved.password_hash)            # nunca en texto plano

    def test_invalid_formats_return_field_errors(self):
        self.data.update(email="no-es-correo", dni="123")
        self.assertEqual(self.errors_of(self.data), {"email": "err_email", "dni": "err_dni"})

    def test_password_confirmation_must_match(self):
        self.data["password_confirm"] = "Otra1234!"
        self.assertEqual(self.errors_of(self.data), {"password_confirm": "err_password_mismatch"})

    def test_missing_fields_are_required(self):
        errors = self.errors_of({})
        self.assertEqual(errors["full_name"], "err_required")
        self.assertEqual(errors["password_confirm"], "err_required")
        self.assertNotIn("postal_code", errors)

    def test_duplicates_are_rejected_case_insensitively(self):
        self.service.register_customer(self.data)
        again = dict(self.data, email="MARIA@ejemplo.COM", username="MARIA_Q")
        self.assertEqual(self.errors_of(again),
                         {"email": "err_email_taken", "dni": "err_dni_taken", "username": "err_username_taken"})


if __name__ == "__main__":
    unittest.main()
