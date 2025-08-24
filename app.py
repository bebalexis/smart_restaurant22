from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
from flask_socketio import SocketIO
from datetime import datetime
from config import Config
from models import db, MenuItem, Table, Order, OrderItem, Reservation

app = Flask(__name__, static_folder="static", template_folder="templates")
app.config.from_object(Config)

CORS(app, resources={r"/*": {"origins": app.config.get("CORS_ORIGINS", "*")}})
db.init_app(app)
socketio = SocketIO(app, cors_allowed_origins="*")

@app.get("/")
def home():
    return render_template("index.html")

# ------- MENU -------
@app.get("/api/menu")
def get_menu():
    items = MenuItem.query.order_by(MenuItem.id).all()
    return jsonify([m.to_dict() for m in items])

@app.post("/api/menu")
def create_menu():
    data = request.get_json(force=True)
    m = MenuItem(name=data["name"], price=float(data["price"]), category=data.get("category"), available=bool(data.get("available", True)))
    db.session.add(m); db.session.commit()
    return jsonify(m.to_dict()), 201

@app.get("/api/menu/<int:mid>")
def get_menu_one(mid):
    m = MenuItem.query.get_or_404(mid)
    return jsonify(m.to_dict())

@app.put("/api/menu/<int:mid>")
def update_menu(mid):
    m = MenuItem.query.get_or_404(mid)
    data = request.get_json(force=True)
    m.name = data.get("name", m.name)
    if "price" in data: m.price = float(data["price"])
    m.category = data.get("category", m.category)
    if "available" in data: m.available = bool(data["available"])
    db.session.commit()
    return jsonify(m.to_dict())

@app.delete("/api/menu/<int:mid>")
def delete_menu(mid):
    m = MenuItem.query.get_or_404(mid)
    db.session.delete(m); db.session.commit()
    return "", 204

# ------- TABLES -------
@app.get("/api/tables")
def get_tables():
    tables = Table.query.order_by(Table.id).all()
    return jsonify([t.to_dict() for t in tables])

@app.post("/api/tables")
def create_table():
    data = request.get_json(force=True)
    t = Table(label=data["label"], capacity=int(data.get("capacity", 2)), occupied=bool(data.get("occupied", False)))
    db.session.add(t); db.session.commit()
    return jsonify(t.to_dict()), 201

@app.get("/api/tables/<int:tid>")
def get_table(tid):
    t = Table.query.get_or_404(tid)
    return jsonify(t.to_dict())

@app.put("/api/tables/<int:tid>")
def update_table(tid):
    t = Table.query.get_or_404(tid)
    data = request.get_json(force=True)
    t.label = data.get("label", t.label)
    if "capacity" in data: t.capacity = int(data["capacity"])
    if "occupied" in data: t.occupied = bool(data["occupied"])
    db.session.commit()
    return jsonify(t.to_dict())

@app.delete("/api/tables/<int:tid>")
def delete_table(tid):
    t = Table.query.get_or_404(tid)
    db.session.delete(t); db.session.commit()
    return "", 204

# ------- ORDERS -------
@app.get("/api/orders")
def list_orders():
    orders = Order.query.order_by(Order.id.desc()).all()
    return jsonify([o.to_dict() for o in orders])

@app.post("/api/orders")
def create_order():
    data = request.get_json(force=True)
    table_id = int(data["table_id"])
    items = data.get("items", [])
    order = Order(table_id=table_id, status="new")
    db.session.add(order)
    db.session.flush()  # get order.id

    for it in items:
        oi = OrderItem(order_id=order.id, menu_item_id=int(it["menu_id"]), qty=int(it.get("qty",1)))
        db.session.add(oi)

    db.session.commit()
    # Re-fetch for full serialization
    order = Order.query.get(order.id)
    payload = order.to_dict()
    try:
        socketio.emit("new_order", payload, broadcast=True)
    except TypeError:
        # recent python-socketio removed broadcast kw; keep for compatibility
        socketio.emit("new_order", payload)
    return jsonify(payload), 201

@app.get("/api/orders/<int:oid>")
def get_order(oid):
    o = Order.query.get_or_404(oid)
    return jsonify(o.to_dict())

# ------- RESERVATIONS -------
@app.get("/api/reservations")
def list_reservations():
    rs = Reservation.query.order_by(Reservation.time.desc()).all()
    return jsonify([r.to_dict() for r in rs])

@app.post("/api/reservations")
def create_reservation():
    data = request.get_json(force=True)
    r = Reservation(
        name=data["name"],
        phone=data.get("phone"),
        size=int(data.get("size",2)),
        time=datetime.fromisoformat(data["time"])
    )
    db.session.add(r); db.session.commit()
    return jsonify(r.to_dict()), 201

# CLI util: init DB
@app.cli.command("init-db")
def init_db_cmd():
    from seed import init_db
    init_db()
    print("Database initialized and seeded.")

if __name__ == "__main__":
    with app.app_context():
        from seed import ensure_db
        ensure_db()
    socketio.run(app, host="0.0.0.0", port=5001, debug=True)
