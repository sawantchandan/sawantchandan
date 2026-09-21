from flask import Blueprint, flash, redirect, render_template, url_for

from app import db
from app.forms import AdjustmentEntryForm
from app.models import MovementType, Product, StockMovement

stock_bp = Blueprint("stock", __name__)


def _active_product_choices():
    return [
        (p.id, f"{p.name} ({p.code})")
        for p in Product.query.filter_by(is_active=True).order_by(Product.name).all()
    ]


@stock_bp.route("/")
def summary():
    products = Product.query.order_by(Product.name).all()
    rows = [
        {
            "product": p,
            "current_stock": p.current_stock,
            "stock_value": round(p.current_stock * (p.rate or 0), 2),
            "is_low_stock": p.is_low_stock,
        }
        for p in products
    ]
    total_stock_value = round(sum(r["stock_value"] for r in rows), 2)
    low_stock_count = sum(1 for r in rows if r["is_low_stock"])
    return render_template(
        "stock/summary.html",
        rows=rows,
        total_stock_value=total_stock_value,
        low_stock_count=low_stock_count,
    )


@stock_bp.route("/product/<int:product_id>")
def product_ledger(product_id):
    product = Product.query.get_or_404(product_id)
    movements = (
        product.movements.order_by(StockMovement.entry_date.asc(), StockMovement.id.asc()).all()
    )
    running_balance = 0
    ledger_rows = []
    for m in movements:
        running_balance += (m.quantity_in or 0) - (m.quantity_out or 0)
        ledger_rows.append({"movement": m, "balance": running_balance})
    ledger_rows.reverse()
    return render_template("stock/ledger.html", product=product, ledger_rows=ledger_rows)


@stock_bp.route("/adjustment/new", methods=["GET", "POST"])
def new_adjustment():
    form = AdjustmentEntryForm()
    form.product_id.choices = _active_product_choices()

    if not form.product_id.choices:
        flash("Add at least one product before recording an adjustment.", "warning")
        return redirect(url_for("products.new_product"))

    if form.validate_on_submit():
        product = Product.query.get(form.product_id.data)
        quantity_in = form.quantity.data if form.direction.data == "IN" else 0
        quantity_out = form.quantity.data if form.direction.data == "OUT" else 0

        if quantity_out and quantity_out > product.current_stock:
            flash(
                f"Cannot remove {quantity_out} {product.unit} - only "
                f"{product.current_stock:g} {product.unit} in stock.",
                "danger",
            )
        else:
            movement = StockMovement(
                product_id=product.id,
                entry_date=form.entry_date.data,
                movement_type=MovementType.ADJUSTMENT,
                quantity_in=quantity_in,
                quantity_out=quantity_out,
                notes=form.notes.data.strip(),
            )
            db.session.add(movement)
            db.session.commit()
            flash(
                f"Stock adjustment recorded for '{product.name}'. Current stock: "
                f"{product.current_stock:g}.",
                "success",
            )
            return redirect(url_for("stock.summary"))

    return render_template("stock/adjustment_form.html", form=form)
