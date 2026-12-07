"""
CAPA DE PRESENTACIÓN (Presentation Layer) - Protección de rutas con Bearer token
---------------------------------------------------------------------------------
Aquí vive solo la parte HTTP de la autenticación: leer la cabecera
    Authorization: Bearer <token>
y devolver 401 si no es válida. La decisión de si el token sirve la toma la
capa de negocio (AuthService).

Uso en una ruta:

    @bp.route("/api/products", methods=["POST"])
    @jwt_required
    def api_create_product():
        ...                       # g.current_user = claims del token
"""

from functools import wraps

from flask import current_app, g, jsonify, request

from business.errors import BusinessRuleError
from presentation.i18n import translate


def get_auth_service():
    """AuthService de la aplicación actual (se crea en app.py)."""
    return current_app.extensions["auth_service"]


def auth_error_response(error, status=401):
    """Respuesta JSON de error de autenticación (traducida + clave en `code`)."""
    response = jsonify({"error": translate(error.key), "code": error.key})
    response.status_code = status
    if status == 401:
        # RFC 6750: indica al cliente que debe presentar un Bearer token.
        response.headers["WWW-Authenticate"] = 'Bearer realm="api"'
    return response


def get_bearer_token():
    """Devuelve el token de 'Authorization: Bearer <token>' o None."""
    header = request.headers.get("Authorization", "")
    scheme, _, token = header.partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        return None
    return token.strip()


def jwt_required(view):
    """Decorador: exige un Bearer token válido; si no, responde 401."""

    @wraps(view)
    def wrapper(*args, **kwargs):
        try:
            g.current_user = get_auth_service().verify_token(get_bearer_token())
        except BusinessRuleError as e:
            return auth_error_response(e)
        return view(*args, **kwargs)

    return wrapper
