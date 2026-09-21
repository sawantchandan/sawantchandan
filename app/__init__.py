from flask import Flask
from flask_sqlalchemy import SQLAlchemy

from config import Config

db = SQLAlchemy()


def create_app(config_class=Config):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)

    db.init_app(app)

    from app.routes.main import main_bp
    from app.routes.products import products_bp
    from app.routes.production import production_bp
    from app.routes.sales import sales_bp
    from app.routes.stock import stock_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(products_bp, url_prefix="/products")
    app.register_blueprint(production_bp, url_prefix="/production")
    app.register_blueprint(sales_bp, url_prefix="/sales")
    app.register_blueprint(stock_bp, url_prefix="/stock")

    from app import models  # noqa: F401

    with app.app_context():
        db.create_all()

    register_cli(app)

    return app


def register_cli(app):
    @app.cli.command("init-db")
    def init_db():
        """Create all database tables."""
        db.create_all()
        print("Database initialized.")

    @app.cli.command("seed-demo")
    def seed_demo():
        """Seed the database with a couple of demo products and entries."""
        from datetime import date
        from app.models import Product, StockMovement, MovementType

        if Product.query.first():
            print("Demo data already present, skipping.")
            return

        p1 = Product(
            name="PJ Door Frame Moulding 3\"",
            code="PJM-DF-3",
            unit="Pcs",
            category="Door Mouldings",
            rate=250.0,
            low_stock_threshold=50,
        )
        p2 = Product(
            name="PJ Window Beading 1.5\"",
            code="PJM-WB-1.5",
            unit="Pcs",
            category="Window Mouldings",
            rate=90.0,
            low_stock_threshold=100,
        )
        db.session.add_all([p1, p2])
        db.session.flush()

        db.session.add_all(
            [
                StockMovement(
                    product_id=p1.id,
                    entry_date=date.today(),
                    movement_type=MovementType.OPENING,
                    quantity_in=320,
                    notes="Opening stock carried over from previous records",
                ),
                StockMovement(
                    product_id=p2.id,
                    entry_date=date.today(),
                    movement_type=MovementType.OPENING,
                    quantity_in=540,
                    notes="Opening stock carried over from previous records",
                ),
            ]
        )
        db.session.commit()
        print("Demo data seeded.")
