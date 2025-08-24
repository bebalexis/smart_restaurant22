from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class TimestampMixin:
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class MenuItem(db.Model, TimestampMixin):
    __tablename__ = "menu_items"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    price = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(80), nullable=True)
    available = db.Column(db.Boolean, default=True)

    def to_dict(self):
        return dict(id=self.id, name=self.name, price=self.price, category=self.category, available=self.available)

class Table(db.Model, TimestampMixin):
    __tablename__ = "tables"
    id = db.Column(db.Integer, primary_key=True)
    label = db.Column(db.String(50), nullable=False)
    capacity = db.Column(db.Integer, default=2)
    occupied = db.Column(db.Boolean, default=False)

    def to_dict(self):
        return dict(id=self.id, label=self.label, capacity=self.capacity, occupied=self.occupied)

class Order(db.Model, TimestampMixin):
    __tablename__ = "orders"
    id = db.Column(db.Integer, primary_key=True)
    table_id = db.Column(db.Integer, db.ForeignKey("tables.id"), nullable=False)
    status = db.Column(db.String(30), default="new")  # new, in_progress, served, paid

    table = db.relationship("Table", backref="orders")

    def to_dict(self):
        return dict(
            id=self.id,
            table_id=self.table_id,
            status=self.status,
            items=[oi.to_dict() for oi in self.items],
            created_at=self.created_at.isoformat() if self.created_at else None
        )

class OrderItem(db.Model):
    __tablename__ = "order_items"
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    menu_item_id = db.Column(db.Integer, db.ForeignKey("menu_items.id"), nullable=False)
    qty = db.Column(db.Integer, default=1)

    order = db.relationship("Order", backref="items")
    menu_item = db.relationship("MenuItem")

    def to_dict(self):
        return dict(
            id=self.id,
            order_id=self.order_id,
            menu_item_id=self.menu_item_id,
            name=self.menu_item.name if self.menu_item else None,
            price=self.menu_item.price if self.menu_item else None,
            qty=self.qty
        )

class Reservation(db.Model, TimestampMixin):
    __tablename__ = "reservations"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(50))
    size = db.Column(db.Integer, default=2)
    time = db.Column(db.DateTime, nullable=False)

    def to_dict(self):
        return dict(
            id=self.id, name=self.name, phone=self.phone, size=self.size,
            time=self.time.isoformat() if self.time else None
        )
