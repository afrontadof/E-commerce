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

from flask import Flask

from data.database import init_db
from presentation.i18n import init_i18n
from presentation.routes import bp as main_bp


def create_app():
    app = Flask(
        __name__,
        template_folder="presentation/templates",
        static_folder="presentation/static",  # CSS y JS también pertenecen a la capa de presentación
    )
    app.secret_key = "dev-secret-key"  # solo para demo, en producción usar variable de entorno

    # Inicializa la capa de datos (crea la BD y tablas si no existen)
    init_db()

    # Registra la capa de presentación (idiomas + rutas)
    init_i18n(app)
    app.register_blueprint(main_bp)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
