from flask import Blueprint, render_template

from app.models import MovementType, Product, StockMovement

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def dashboard():
    products = Product.query.filter_by(is_active=True).all()
    total_products = len(products)
    total_stock_value = round(sum((p.current_stock or 0) * (p.rate or 0) for p in products), 2)
    low_stock_products = [p for p in products if p.is_low_stock]

    recent_production = (
        StockMovement.query.filter(
            StockMovement.movement_type.in_([MovementType.OPENING, MovementType.PRODUCTION])
        )
        .order_by(StockMovement.entry_date.desc(), StockMovement.id.desc())
        .limit(5)
        .all()
    )
    recent_sales = (
        StockMovement.query.filter_by(movement_type=MovementType.SALE)
        .order_by(StockMovement.entry_date.desc(), StockMovement.id.desc())
        .limit(5)
        .all()
    )
    total_sales_amount = round(
        sum(
            m.amount or 0
            for m in StockMovement.query.filter_by(movement_type=MovementType.SALE).all()
        ),
        2,
    )

    return render_template(
        "dashboard.html",
        total_products=total_products,
        total_stock_value=total_stock_value,
        low_stock_products=low_stock_products,
        recent_production=recent_production,
        recent_sales=recent_sales,
        total_sales_amount=total_sales_amount,
    )
