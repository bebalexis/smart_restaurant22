from datetime import datetime, timedelta
import os
from flask import Flask
from config import Config
from models import db, MenuItem, Table, Order, OrderItem, Reservation

def init_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    return app

def init_db():
    app = init_app()
    with app.app_context():
        db.drop_all()
        db.create_all()

        # Seed menu
        menu = [
            ("Margherita Pizza", 10.99, "Pizza"),
            ("Pepperoni Pizza", 12.59, "Pizza"),
            ("Caesar Salad", 7.99, "Salad"),
            ("Spaghetti Bolognese", 13.99, "Pasta"),
            ("Tiramisu", 6.49, "Dessert")
            ("Coca Colas", 2.50,  "Drunck")
        ]
        for name, price, cat in menu:
            db.session.add(MenuItem(name=name, price=price, category=cat))

        # Seed tables
        for i in range(1, 9):
            db.session.add(Table(label=f"T{i}", capacity=2 + (i % 4)))

        db.session.commit()

        # Seed a reservation
        res = Reservation(
            name="Alexis Beby ",
            phone="+1-555-0100",
            size=4,
            time=datetime.utcnow() + timedelta(hours=4)
        )
        db.session.add(res); db.session.commit()

        # Seed an order
        # order on table 1: 2x Pepperoni (id 2), 1x Tiramisu (id 5)
        o = Order(table_id=1, status="new")
        db.session.add(o); db.session.flush()
        db.session.add(OrderItem(order_id=o.id, menu_item_id=2, qty=2))
        db.session.add(OrderItem(order_id=o.id, menu_item_id=5, qty=1))
        db.session.commit()

def ensure_db():
    """Create DB if missing; do not drop if exists."""
    app = init_app()
    with app.app_context():
        from sqlalchemy import inspect
        inspector = inspect(db.engine)
        have_tables = inspector.get_table_names()
        if not have_tables:
            init_db()

if __name__ == "__main__":
    init_db()
    print("DB reset & seeded.")
