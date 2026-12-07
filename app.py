"""
Punto de entrada de la aplicación.

Aquí se "ensamblan" las capas:
    Presentación (Blueprint de Flask)
        -> Negocio (ProductService / CustomerService)
            -> Datos (ProductRepository / CustomerRepository -> SQLite)

Ejecutar con:
    python app.py
y abrir http://127.0.0.1:5000 en el navegador.
"""

import os
import warnings

from flask import Flask

from business.auth_service import AuthService
from data.customer_repository import CustomerRepository
from data.database import init_db
from presentation.i18n import init_i18n
from presentation.routes import bp as main_bp


_DEV_JWT_SECRET = "dev-jwt-secret-change-me-in-production-0123456789"


def create_app():
    app = Flask(
        __name__,
        template_folder="presentation/templates",
        static_folder="presentation/static",  # CSS y JS también pertenecen a la capa de presentación
    )
    app.secret_key = "dev-secret-key"  # solo para demo, en producción usar variable de entorno

    # Configuración de JWT (en producción definir JWT_SECRET_KEY como variable de entorno)
    app.config["JWT_SECRET_KEY"] = os.environ.get("JWT_SECRET_KEY") or _DEV_JWT_SECRET
    app.config["JWT_EXPIRES_MINUTES"] = int(os.environ.get("JWT_EXPIRES_MINUTES", "30"))
    if app.config["JWT_SECRET_KEY"] == _DEV_JWT_SECRET:
        warnings.warn("Usando clave JWT de desarrollo: define JWT_SECRET_KEY en producción.")

    # Servicio de autenticación (capa de negocio) con su repositorio inyectado
    app.extensions["auth_service"] = AuthService(
        CustomerRepository(),
        secret_key=app.config["JWT_SECRET_KEY"],
        expires_minutes=app.config["JWT_EXPIRES_MINUTES"],
    )

    # Inicializa la capa de datos (crea la BD y tablas si no existen)
    init_db()

    # Registra la capa de presentación (idiomas + rutas)
    init_i18n(app)
    app.register_blueprint(main_bp)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
