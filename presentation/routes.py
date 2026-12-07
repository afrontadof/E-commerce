from urllib.parse import urlparse

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, session

from business.customer_service import CustomerService
from business.errors import ValidationError
from business.product_service import ProductService, BusinessRuleError
from business.validation_rules import CUSTOMER_RULES
from data.customer_repository import CustomerRepository
from data.product_repository import ProductRepository
from presentation.auth import auth_error_response, get_auth_service, get_bearer_token, jwt_required
from presentation.forms import CUSTOMER_FIELDS
from presentation.i18n import LANGUAGES, translate

bp = Blueprint("main", __name__)

repository = ProductRepository()
service = ProductService(repository)

customer_service = CustomerService(CustomerRepository())


def error_text(e):
    """Traduce una BusinessRuleError (que solo trae una clave) al idioma activo."""
    return translate(e.key, **e.params)


# ---------- Idioma ----------

@bp.route("/language")
def set_language():
    """Guarda el idioma elegido en el menú desplegable y vuelve a la página anterior."""
    code = request.args.get("lang")
    if code in LANGUAGES:
        session["lang"] = code
    return redirect(_safe_next(request.args.get("next")))


def _safe_next(target):
    """Solo permite volver a rutas de ESTE sitio (evita redirecciones abiertas)."""
    if target:
        parsed = urlparse(target)
        if not parsed.scheme and not parsed.netloc and target.startswith("/") and not target.startswith("//"):
            return target
    return url_for("main.index")


# ---------- Productos ----------

@bp.route("/")
def index():
    products = service.list_products()
    return render_template("index.html", products=products)


@bp.route("/products/new", methods=["GET", "POST"])
def new_product():
    if request.method == "POST":
        try:
            service.create_product(
                name=request.form.get("name"),
                description=request.form.get("description"),
                price=request.form.get("price"),
                stock=request.form.get("stock"),
            )
            flash(translate("flash_product_created"), "success")
            return redirect(url_for("main.index"))
        except BusinessRuleError as e:
            flash(error_text(e), "error")
    return render_template("form.html", product=None)


@bp.route("/products/<int:product_id>/edit", methods=["GET", "POST"])
def edit_product(product_id):
    try:
        product = service.get_product(product_id)
    except BusinessRuleError as e:
        flash(error_text(e), "error")
        return redirect(url_for("main.index"))

    if request.method == "POST":
        try:
            service.update_product(
                product_id,
                name=request.form.get("name"),
                description=request.form.get("description"),
                price=request.form.get("price"),
                stock=request.form.get("stock"),
            )
            flash(translate("flash_product_updated"), "success")
            return redirect(url_for("main.index"))
        except BusinessRuleError as e:
            flash(error_text(e), "error")

    return render_template("form.html", product=product)


@bp.route("/products/<int:product_id>/delete", methods=["POST"])
def delete_product(product_id):
    try:
        service.delete_product(product_id)
        flash(translate("flash_product_deleted"), "success")
    except BusinessRuleError as e:
        flash(error_text(e), "error")
    return redirect(url_for("main.index"))


# ---------- Clientes (formulario validado con expresiones regulares) ----------

@bp.route("/customers")
def customers():
    return render_template("customers.html", customers=customer_service.list_customers())


@bp.route("/customers/new", methods=["GET", "POST"])
def new_customer():
    values = {}   # lo que el usuario escribió (se vuelve a mostrar si hay errores)
    errors = {}   # campo -> mensaje ya traducido

    if request.method == "POST":
        form = request.form.to_dict()
        try:
            customer_service.register_customer(form)
            flash(translate("flash_customer_registered", name=form["full_name"].strip()), "success")
            return redirect(url_for("main.customers"))
        except ValidationError as e:
            errors = {field: translate(key) for field, key in e.errors.items()}
            flash(translate(e.key), "error")
            # Las contraseñas nunca se devuelven al navegador.
            values = {k: v for k, v in form.items() if not k.startswith("password")}

    # Datos para el JavaScript del navegador: los mismos regex + los mensajes ya traducidos.
    message_keys = {"err_required", "err_password_mismatch", "status_idle", "status_ok", "status_bad"}
    message_keys |= {rule["error"] for rule in CUSTOMER_RULES.values()}
    client_config = {
        "rules": CUSTOMER_RULES,
        "messages": {key: translate(key) for key in sorted(message_keys)},
    }
    return render_template(
        "register.html",
        fields=CUSTOMER_FIELDS,
        rules=CUSTOMER_RULES,
        values=values,
        errors=errors,
        client_config=client_config,
    )


# ---------- API REST (JSON) ----------
# Se expone también como API para mostrar que la misma capa de negocio
# puede servir tanto a una UI web como a una API REST.
# Todos los endpoints de productos exigen un Bearer token (JWT):
#     Authorization: Bearer <token>
# El token se obtiene en POST /api/auth/login.

@bp.route("/api/auth/login", methods=["POST"])
def api_login():
    """Recibe {"username": "...", "password": "..."} y devuelve un token JWT.

    En "username" también se acepta el correo del cliente.
    """
    data = request.get_json(silent=True) or {}
    try:
        token, expires_in, customer = get_auth_service().login(
            data.get("username") or data.get("email"), data.get("password")
        )
    except BusinessRuleError as e:
        # Faltan datos -> 400; credenciales incorrectas -> 401
        return auth_error_response(e, status=400 if e.key == "err_credentials_required" else 401)
    return jsonify({
        "access_token": token,
        "token_type": "Bearer",
        "expires_in": expires_in,
        "user": {"id": customer.id, "username": customer.username, "full_name": customer.full_name},
    })


@bp.route("/api/auth/me", methods=["GET"])
@jwt_required
def api_me():
    """Devuelve el cliente dueño del token (sirve para comprobar que el token funciona)."""
    try:
        customer = get_auth_service().get_current_customer(get_bearer_token())
    except BusinessRuleError as e:
        return auth_error_response(e)
    return jsonify(customer.to_dict())


@bp.route("/api/products", methods=["GET"])
@jwt_required
def api_list_products():
    products = service.list_products()
    return jsonify([p.to_dict() for p in products])


@bp.route("/api/products/<int:product_id>", methods=["GET"])
@jwt_required
def api_get_product(product_id):
    try:
        product = service.get_product(product_id)
        return jsonify(product.to_dict())
    except BusinessRuleError as e:
        return jsonify({"error": error_text(e), "code": e.key}), 404


@bp.route("/api/products", methods=["POST"])
@jwt_required
def api_create_product():
    data = request.get_json(force=True)
    try:
        new_id = service.create_product(
            name=data.get("name"),
            description=data.get("description"),
            price=data.get("price"),
            stock=data.get("stock"),
        )
        return jsonify({"id": new_id}), 201
    except BusinessRuleError as e:
        return jsonify({"error": error_text(e), "code": e.key}), 400
