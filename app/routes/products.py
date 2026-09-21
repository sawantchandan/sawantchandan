from flask import Blueprint, flash, redirect, render_template, request, url_for

from app import db
from app.forms import ProductForm
from app.models import Product

products_bp = Blueprint("products", __name__)


@products_bp.route("/")
def list_products():
    products = Product.query.order_by(Product.name).all()
    return render_template("products/list.html", products=products)


@products_bp.route("/new", methods=["GET", "POST"])
def new_product():
    form = ProductForm()
    if form.validate_on_submit():
        existing = Product.query.filter_by(code=form.code.data.strip()).first()
        if existing:
            flash(f"A product with code '{form.code.data}' already exists.", "danger")
        else:
            product = Product(
                name=form.name.data.strip(),
                code=form.code.data.strip(),
                unit=form.unit.data.strip(),
                category=(form.category.data or "").strip() or None,
                rate=form.rate.data or 0,
                low_stock_threshold=form.low_stock_threshold.data or 0,
            )
            db.session.add(product)
            db.session.commit()
            flash(f"Product '{product.name}' created.", "success")
            return redirect(url_for("products.list_products"))
    return render_template("products/form.html", form=form, title="Add Product")


@products_bp.route("/<int:product_id>/edit", methods=["GET", "POST"])
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)
    form = ProductForm(obj=product)
    if form.validate_on_submit():
        duplicate = Product.query.filter(
            Product.code == form.code.data.strip(), Product.id != product.id
        ).first()
        if duplicate:
            flash(f"Another product already uses code '{form.code.data}'.", "danger")
        else:
            product.name = form.name.data.strip()
            product.code = form.code.data.strip()
            product.unit = form.unit.data.strip()
            product.category = (form.category.data or "").strip() or None
            product.rate = form.rate.data or 0
            product.low_stock_threshold = form.low_stock_threshold.data or 0
            db.session.commit()
            flash(f"Product '{product.name}' updated.", "success")
            return redirect(url_for("products.list_products"))
    return render_template("products/form.html", form=form, title="Edit Product", product=product)


@products_bp.route("/<int:product_id>/toggle-active", methods=["POST"])
def toggle_active(product_id):
    product = Product.query.get_or_404(product_id)
    product.is_active = not product.is_active
    db.session.commit()
    state = "activated" if product.is_active else "deactivated"
    flash(f"Product '{product.name}' {state}.", "info")
    return redirect(url_for("products.list_products"))
