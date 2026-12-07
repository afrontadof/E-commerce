"""
Pruebas de la autenticación JWT.

Ejecutar desde la raíz del proyecto:
    python -m unittest discover -v

- AuthServiceTests: capa de negocio con un repositorio FALSO (sin SQLite ni Flask).
- AuthApiTests: la API completa (login + Bearer token) con Flask y una base de datos
  temporal, para no tocar data/store.db.
"""

import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

import jwt

import data.database as database
from app import create_app
from business.auth_service import ALGORITHM, AuthService
from business.customer_service import CustomerService
from business.errors import BusinessRuleError
from data.customer_repository import CustomerRepository
from tests.test_customer_validation import FakeCustomerRepository

SECRET = "clave-de-pruebas-con-al-menos-32-bytes-0123456789"

CUSTOMER = {
    "full_name": "Maria Quispe", "email": "maria@ejemplo.com", "phone": "987654321",
    "dni": "12345678", "username": "maria_q", "password": "Clave#2024",
    "password_confirm": "Clave#2024", "postal_code": "15001",
}


class AuthServiceTests(unittest.TestCase):

    def setUp(self):
        self.repo = FakeCustomerRepository()
        CustomerService(self.repo).register_customer(CUSTOMER)
        self.auth = AuthService(self.repo, SECRET, expires_minutes=30)

    def key_of_error(self, func, *args):
        with self.assertRaises(BusinessRuleError) as ctx:
            func(*args)
        return ctx.exception.key

    def test_login_ok_devuelve_token_valido(self):
        token, expires_in, customer = self.auth.login("maria_q", "Clave#2024")
        self.assertEqual(expires_in, 1800)
        self.assertEqual(customer.username, "maria_q")
        claims = self.auth.verify_token(token)
        self.assertEqual(claims["sub"], "1")
        self.assertEqual(claims["username"], "maria_q")

    def test_login_con_correo(self):
        token, _, _ = self.auth.login("MARIA@ejemplo.com", "Clave#2024")
        self.assertTrue(token)

    def test_login_contrasena_incorrecta(self):
        self.assertEqual(self.key_of_error(self.auth.login, "maria_q", "otra"), "err_invalid_credentials")

    def test_login_usuario_inexistente_da_el_mismo_error(self):
        self.assertEqual(self.key_of_error(self.auth.login, "nadie", "Clave#2024"), "err_invalid_credentials")

    def test_login_sin_datos(self):
        self.assertEqual(self.key_of_error(self.auth.login, "", ""), "err_credentials_required")
        self.assertEqual(self.key_of_error(self.auth.login, None, "x"), "err_credentials_required")

    def test_token_ausente(self):
        self.assertEqual(self.key_of_error(self.auth.verify_token, None), "err_token_missing")

    def test_token_basura(self):
        self.assertEqual(self.key_of_error(self.auth.verify_token, "no.es.un.jwt"), "err_token_invalid")

    def test_token_firmado_con_otra_clave(self):
        otro = jwt.encode({"sub": "1", "exp": datetime.now(timezone.utc) + timedelta(minutes=5)},
                          "otra-clave-distinta-de-32-bytes-o-mas-0123456", algorithm=ALGORITHM)
        self.assertEqual(self.key_of_error(self.auth.verify_token, otro), "err_token_invalid")

    def test_token_expirado(self):
        viejo = jwt.encode({"sub": "1", "exp": datetime.now(timezone.utc) - timedelta(seconds=1)},
                           SECRET, algorithm=ALGORITHM)
        self.assertEqual(self.key_of_error(self.auth.verify_token, viejo), "err_token_expired")

    def test_token_sin_exp_se_rechaza(self):
        sin_exp = jwt.encode({"sub": "1"}, SECRET, algorithm=ALGORITHM)
        self.assertEqual(self.key_of_error(self.auth.verify_token, sin_exp), "err_token_invalid")

    def test_token_alg_none_se_rechaza(self):
        falso = jwt.encode({"sub": "1", "exp": datetime.now(timezone.utc) + timedelta(minutes=5)},
                           None, algorithm="none")
        self.assertEqual(self.key_of_error(self.auth.verify_token, falso), "err_token_invalid")

    def test_sin_clave_secreta_no_se_puede_crear(self):
        with self.assertRaises(ValueError):
            AuthService(self.repo, "")


class AuthApiTests(unittest.TestCase):

    def setUp(self):
        fd, self.db_path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self._old_path = database.DB_PATH
        database.DB_PATH = self.db_path          # BD temporal solo para las pruebas
        os.environ["JWT_SECRET_KEY"] = SECRET
        self.client = create_app().test_client()
        CustomerService(CustomerRepository()).register_customer(CUSTOMER)

    def tearDown(self):
        database.DB_PATH = self._old_path
        os.environ.pop("JWT_SECRET_KEY", None)
        os.remove(self.db_path)

    def login(self, username="maria_q", password="Clave#2024"):
        return self.client.post("/api/auth/login", json={"username": username, "password": password})

    def bearer(self, token):
        return {"Authorization": f"Bearer {token}"}

    def test_login_ok(self):
        r = self.login()
        self.assertEqual(r.status_code, 200)
        body = r.get_json()
        self.assertEqual(body["token_type"], "Bearer")
        self.assertEqual(body["expires_in"], 1800)
        self.assertEqual(body["user"]["username"], "maria_q")
        self.assertNotIn("password", str(body))

    def test_login_incorrecto_401(self):
        r = self.login(password="mala")
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.get_json()["code"], "err_invalid_credentials")
        self.assertIn("Bearer", r.headers["WWW-Authenticate"])

    def test_login_sin_datos_400(self):
        r = self.client.post("/api/auth/login", json={})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.get_json()["code"], "err_credentials_required")

    def test_login_sin_json_400(self):
        self.assertEqual(self.client.post("/api/auth/login", data="x").status_code, 400)

    def test_productos_sin_token_401(self):
        for method, url in (("get", "/api/products"), ("get", "/api/products/1"), ("post", "/api/products")):
            r = getattr(self.client, method)(url)
            self.assertEqual(r.status_code, 401, f"{method} {url}")
            self.assertEqual(r.get_json()["code"], "err_token_missing")

    def test_productos_con_token_invalido_401(self):
        r = self.client.get("/api/products", headers=self.bearer("abc.def.ghi"))
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.get_json()["code"], "err_token_invalid")

    def test_esquema_distinto_de_bearer_401(self):
        token = self.login().get_json()["access_token"]
        r = self.client.get("/api/products", headers={"Authorization": f"Basic {token}"})
        self.assertEqual(r.status_code, 401)

    def test_flujo_completo_login_y_uso_del_token(self):
        token = self.login().get_json()["access_token"]
        h = self.bearer(token)

        r = self.client.get("/api/products", headers=h)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.get_json()), 3)

        r = self.client.post("/api/products", headers=h,
                             json={"name": "Monitor", "description": "24 pulgadas", "price": 400, "stock": 5})
        self.assertEqual(r.status_code, 201)

        r = self.client.get("/api/products/1", headers=h)
        self.assertEqual(r.status_code, 200)

        me = self.client.get("/api/auth/me", headers=h)
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.get_json()["username"], "maria_q")
        self.assertNotIn("password_hash", me.get_json())

    def test_token_expirado_401(self):
        viejo = jwt.encode({"sub": "1", "username": "maria_q",
                            "exp": datetime.now(timezone.utc) - timedelta(minutes=1)},
                           SECRET, algorithm=ALGORITHM)
        r = self.client.get("/api/products", headers=self.bearer(viejo))
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.get_json()["code"], "err_token_expired")

    def test_mensaje_traducido(self):
        r = self.client.get("/api/products", headers={"Accept-Language": "en"})
        self.assertIn("Missing token", r.get_json()["error"])

    def test_la_web_publica_sigue_funcionando(self):
        self.assertEqual(self.client.get("/").status_code, 200)


if __name__ == "__main__":
    unittest.main()
