
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify

from business.product_service import ProductService, BusinessRuleError
from data.product_repository import ProductRepository

bp = Blueprint("main", __name__)
 
repository = ProductRepository()
service = ProductService(repository)

 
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
            flash("Producto creado correctamente.", "success")
            return redirect(url_for("main.index"))
        except BusinessRuleError as e:
            flash(str(e), "error")
    return render_template("form.html", product=None)


@bp.route("/products/<int:product_id>/edit", methods=["GET", "POST"])
def edit_product(product_id):
    try:
        product = service.get_product(product_id)
    except BusinessRuleError as e:
        flash(str(e), "error")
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
            flash("Producto actualizado correctamente.", "success")
            return redirect(url_for("main.index"))
        except BusinessRuleError as e:
            flash(str(e), "error")

    return render_template("form.html", product=product)


@bp.route("/products/<int:product_id>/delete", methods=["POST"])
def delete_product(product_id):
    try:
        service.delete_product(product_id)
        flash("Producto eliminado correctamente.", "success")
    except BusinessRuleError as e:
        flash(str(e), "error")
    return redirect(url_for("main.index"))


# ---------- API REST (JSON) ----------
# Se expone también como API para mostrar que la misma capa de negocio
# puede servir tanto a una UI web como a una API REST.

@bp.route("/api/products", methods=["GET"])
def api_list_products():
    products = service.list_products()
    return jsonify([p.to_dict() for p in products])


@bp.route("/api/products/<int:product_id>", methods=["GET"])
def api_get_product(product_id):
    try:
        product = service.get_product(product_id)
        return jsonify(product.to_dict())
    except BusinessRuleError as e:
        return jsonify({"error": str(e)}), 404


@bp.route("/api/products", methods=["POST"])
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
        return jsonify({"error": str(e)}), 400
