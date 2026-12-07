"""
CAPA DE NEGOCIO (Business Layer) - Autenticación con JWT
---------------------------------------------------------
Reglas de negocio de la autenticación:
    - Un cliente inicia sesión con su usuario (o correo) y su contraseña.
    - Si las credenciales son correctas se emite un token JWT firmado (HS256)
      con una caducidad limitada.
    - Un token es válido solo si la firma es correcta y no ha expirado.

Igual que el resto de servicios, esta clase recibe sus dependencias por el
constructor (repositorio y configuración del token) y no conoce Flask ni
HTTP: si algo falla lanza BusinessRuleError con una CLAVE de mensaje que la
capa de presentación traduce y convierte en un código HTTP.

Estructura del token (claims):
    sub       id del cliente (como texto, así lo exige el estándar JWT)
    username  nombre de usuario
    iat       instante de emisión
    exp       instante de expiración
"""

from datetime import datetime, timedelta, timezone

import jwt
from werkzeug.security import check_password_hash

from business.errors import BusinessRuleError

ALGORITHM = "HS256"


class AuthService:

    def __init__(self, repository, secret_key, expires_minutes=30):
        if not secret_key:
            raise ValueError("Se necesita una clave secreta para firmar los tokens JWT.")
        self.repository = repository
        self.secret_key = secret_key
        self.expires_minutes = expires_minutes

    # --- Casos de uso ---
    def login(self, identifier, password):
        """Valida las credenciales y devuelve (token, segundos_de_vida, cliente).

        `identifier` puede ser el nombre de usuario o el correo.
        Lanza BusinessRuleError si faltan datos o si las credenciales no son válidas.
        """
        identifier = (identifier or "").strip()
        if not identifier or not password:
            raise BusinessRuleError("err_credentials_required")

        customer = (self.repository.get_by_username(identifier)
                    or self.repository.get_by_email(identifier))

        # Mismo error si el usuario no existe o la contraseña es incorrecta:
        # así no se revela qué usuarios están registrados.
        if customer is None or not check_password_hash(customer.password_hash, password):
            raise BusinessRuleError("err_invalid_credentials")

        return self._issue_token(customer), self.expires_minutes * 60, customer

    def verify_token(self, token):
        """Valida un token y devuelve sus claims. Lanza BusinessRuleError si no sirve."""
        if not token:
            raise BusinessRuleError("err_token_missing")
        try:
            return jwt.decode(
                token,
                self.secret_key,
                algorithms=[ALGORITHM],          # nunca aceptar "none" ni otros algoritmos
                options={"require": ["exp", "sub"]},
            )
        except jwt.ExpiredSignatureError:
            raise BusinessRuleError("err_token_expired")
        except jwt.InvalidTokenError:
            raise BusinessRuleError("err_token_invalid")

    def get_current_customer(self, token):
        """Devuelve el cliente dueño del token (por si fue eliminado tras emitirse)."""
        claims = self.verify_token(token)
        customer = self.repository.get_by_username(claims.get("username", ""))
        if customer is None or str(customer.id) != claims["sub"]:
            raise BusinessRuleError("err_token_invalid")
        return customer

    # --- Interno ---
    def _issue_token(self, customer):
        now = datetime.now(timezone.utc)
        payload = {
            "sub": str(customer.id),
            "username": customer.username,
            "iat": now,
            "exp": now + timedelta(minutes=self.expires_minutes),
        }
        return jwt.encode(payload, self.secret_key, algorithm=ALGORITHM)
