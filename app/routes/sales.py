from flask import Blueprint, flash, redirect, render_template, url_for

from app import db
from app.forms import SalesEntryForm
from app.models import MovementType, Product, StockMovement

sales_bp = Blueprint("sales", __name__)


def _active_product_choices():
    return [
        (p.id, f"{p.name} ({p.code}) - in stock: {p.current_stock:g}")
        for p in Product.query.filter_by(is_active=True).order_by(Product.name).all()
    ]


@sales_bp.route("/")
def list_sales():
    entries = (
        StockMovement.query.filter_by(movement_type=MovementType.SALE)
        .order_by(StockMovement.entry_date.desc(), StockMovement.id.desc())
        .all()
    )
    total_sales_amount = sum(e.amount or 0 for e in entries)
    return render_template("sales/list.html", entries=entries, total_sales_amount=total_sales_amount)


@sales_bp.route("/new", methods=["GET", "POST"])
def new_sale():
    form = SalesEntryForm()
    form.product_id.choices = _active_product_choices()

    if not form.product_id.choices:
        flash("Add at least one product before recording a sale.", "warning")
        return redirect(url_for("products.new_product"))

    if form.validate_on_submit():
        product = Product.query.get(form.product_id.data)
        if form.quantity.data > product.current_stock:
            flash(
                f"Cannot sell {form.quantity.data} {product.unit} of '{product.name}' - "
                f"only {product.current_stock:g} {product.unit} in stock.",
                "danger",
            )
        else:
            amount = round(form.quantity.data * form.rate.data, 2)
            movement = StockMovement(
                product_id=product.id,
                entry_date=form.entry_date.data,
                movement_type=MovementType.SALE,
                quantity_out=form.quantity.data,
                customer_name=form.customer_name.data.strip(),
                rate=form.rate.data,
                amount=amount,
                reference=(form.reference.data or "").strip() or None,
                notes=(form.notes.data or "").strip() or None,
            )
            db.session.add(movement)
            db.session.commit()
            flash(
                f"Sold {form.quantity.data} {product.unit} of '{product.name}' to "
                f"{form.customer_name.data}. Remaining stock: {product.current_stock:g}.",
                "success",
            )
            return redirect(url_for("sales.list_sales"))

    return render_template("sales/form.html", form=form)
