from datetime import date, datetime

from app import db


class MovementType:
    OPENING = "OPENING"
    PRODUCTION = "PRODUCTION"
    SALE = "SALE"
    ADJUSTMENT = "ADJUSTMENT"

    CHOICES = [
        (OPENING, "Opening Stock"),
        (PRODUCTION, "New Production"),
        (SALE, "Sale"),
        (ADJUSTMENT, "Adjustment"),
    ]

    LABELS = dict(CHOICES)


class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    code = db.Column(db.String(50), unique=True, nullable=False)
    unit = db.Column(db.String(20), nullable=False, default="Pcs")
    category = db.Column(db.String(100))
    rate = db.Column(db.Float, default=0.0)
    low_stock_threshold = db.Column(db.Float, default=0.0)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    movements = db.relationship(
        "StockMovement", backref="product", cascade="all, delete-orphan", lazy="dynamic"
    )

    @property
    def current_stock(self):
        total_in = self.movements.with_entities(
            db.func.coalesce(db.func.sum(StockMovement.quantity_in), 0.0)
        ).scalar()
        total_out = self.movements.with_entities(
            db.func.coalesce(db.func.sum(StockMovement.quantity_out), 0.0)
        ).scalar()
        return (total_in or 0.0) - (total_out or 0.0)

    @property
    def is_low_stock(self):
        return self.low_stock_threshold and self.current_stock <= self.low_stock_threshold

    def __repr__(self):
        return f"<Product {self.code} {self.name}>"


class StockMovement(db.Model):
    __tablename__ = "stock_movements"

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    entry_date = db.Column(db.Date, nullable=False, default=date.today)
    movement_type = db.Column(db.String(20), nullable=False)

    quantity_in = db.Column(db.Float, default=0.0)
    quantity_out = db.Column(db.Float, default=0.0)

    # Sales-specific fields
    customer_name = db.Column(db.String(150))
    rate = db.Column(db.Float)
    amount = db.Column(db.Float)

    reference = db.Column(db.String(150))
    notes = db.Column(db.String(300))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def movement_type_label(self):
        return MovementType.LABELS.get(self.movement_type, self.movement_type)

    def __repr__(self):
        return f"<StockMovement {self.movement_type} product={self.product_id}>"
