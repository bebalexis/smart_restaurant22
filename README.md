# Smart Restaurant (Flask + SQLite)

A minimal, full-stack-ready backend with REST routes, Socket.IO events, and a simple browser panel.
Includes a pre-seeded SQLite database.

## Quick Start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
python app.py
```

Open http://localhost:5000

## API routes (high level)
- GET /api/menu — list menu items
- POST /api/menu — create item
- GET /api/menu/<id> — get one
- PUT /api/menu/<id> — update
- DELETE /api/menu/<id> — delete

- GET /api/tables
- POST /api/tables
- GET /api/tables/<id>
- PUT /api/tables/<id>
- DELETE /api/tables/<id>

- GET /api/orders
- POST /api/orders  (payload: {table_id, items:[{menu_id, qty}]})
- GET /api/orders/<id>

- GET /api/reservations
- POST /api/reservations

Realtime:
- Socket.IO `new_order` emitted on new order creation.

## Seed data
The database is pre-seeded. To reset:
```bash
rm -f database.db
python seed.py
```
