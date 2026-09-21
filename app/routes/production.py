from flask import Blueprint, flash, redirect, render_template, request, url_for

from app import db
from app.forms import ProductionEntryForm
from app.models import MovementType, Product, StockMovement

production_bp = Blueprint("production", __name__)


def _active_product_choices():
    return [
        (p.id, f"{p.name} ({p.code})")
        for p in Product.query.filter_by(is_active=True).order_by(Product.name).all()
    ]


@production_bp.route("/")
def list_production():
    entries = (
        StockMovement.query.filter(
            StockMovement.movement_type.in_([MovementType.OPENING, MovementType.PRODUCTION])
        )
        .order_by(StockMovement.entry_date.desc(), StockMovement.id.desc())
        .all()
    )
    return render_template("production/list.html", entries=entries)


@production_bp.route("/new", methods=["GET", "POST"])
def new_production():
    form = ProductionEntryForm()
    form.product_id.choices = _active_product_choices()

    if not form.product_id.choices:
        flash("Add at least one product before recording production.", "warning")
        return redirect(url_for("products.new_product"))

    if form.validate_on_submit():
        movement = StockMovement(
            product_id=form.product_id.data,
            entry_date=form.entry_date.data,
            movement_type=form.movement_type.data,
            quantity_in=form.quantity.data,
            reference=(form.reference.data or "").strip() or None,
            notes=(form.notes.data or "").strip() or None,
        )
        db.session.add(movement)
        db.session.commit()
        product = Product.query.get(form.product_id.data)
        flash(
            f"Recorded {form.quantity.data} {product.unit} of '{product.name}'. "
            f"Current stock: {product.current_stock}.",
            "success",
        )
        return redirect(url_for("production.list_production"))

    return render_template("production/form.html", form=form)
