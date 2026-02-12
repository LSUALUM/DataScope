"""Generate realistic e-commerce demo data in SQLite.

Creates ~5,000 orders across 800 customers and 150 products spanning 18 months.
Includes patterns: seasonal spikes, higher churn in free tier, support tickets
correlating with certain product categories.
"""

from __future__ import annotations

import random
import sqlite3
import sys
from datetime import datetime, timedelta
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "demo.db"

# Reproducible but realistic
random.seed(42)

# ── Constants ──────────────────────────────────────────────────────────

REGIONS = ["North America", "Europe", "Asia Pacific", "Latin America", "Middle East"]
TIERS = ["free", "pro", "enterprise"]
TIER_WEIGHTS = [0.55, 0.35, 0.10]

CATEGORIES = {
    "Electronics": ["Headphones", "Chargers", "Cables", "Speakers", "Webcams"],
    "Office Supplies": ["Notebooks", "Pens", "Desk Organizers", "Sticky Notes", "Binders"],
    "Software": ["Licenses", "Subscriptions", "Add-ons", "Support Plans", "Plugins"],
    "Furniture": ["Desks", "Chairs", "Monitor Stands", "Shelving", "Lamps"],
    "Accessories": ["Phone Cases", "Laptop Sleeves", "Mouse Pads", "Stickers", "Keycaps"],
}

ORDER_STATUSES = ["completed", "completed", "completed", "completed", "shipped", "processing", "cancelled", "refunded"]
TICKET_PRIORITIES = ["low", "medium", "medium", "high", "critical"]
TICKET_CATEGORIES = ["billing", "shipping", "product_defect", "account", "feature_request", "other"]

# Categories that generate more support tickets
PROBLEM_CATEGORIES = {"Electronics", "Software"}

FIRST_NAMES = [
    "Emma", "Liam", "Olivia", "Noah", "Ava", "Ethan", "Sophia", "Mason",
    "Isabella", "William", "Mia", "James", "Charlotte", "Benjamin", "Amelia",
    "Lucas", "Harper", "Henry", "Evelyn", "Alexander", "Abigail", "Daniel",
    "Emily", "Michael", "Madison", "Sebastian", "Elizabeth", "Jack", "Sofia",
    "Aiden", "Avery", "Owen", "Ella", "Samuel", "Scarlett", "Ryan", "Grace",
    "Nathan", "Victoria", "Leo", "Riley", "Caleb", "Aria", "Isaac", "Lily",
    "Luke", "Hannah", "David", "Layla", "Gabriel", "Zoey", "Julian", "Nora",
    "Matthew", "Penelope", "Jayden", "Camila", "Carter", "Aurora", "Wyatt",
]

LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller",
    "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez",
    "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin",
    "Lee", "Perez", "Thompson", "White", "Harris", "Sanchez", "Clark",
    "Ramirez", "Lewis", "Robinson", "Walker", "Young", "Allen", "King",
    "Wright", "Scott", "Torres", "Nguyen", "Hill", "Flores", "Green",
    "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell", "Mitchell",
    "Carter", "Roberts", "Gomez", "Phillips", "Evans", "Turner", "Diaz",
]

START_DATE = datetime(2024, 7, 1)
END_DATE = datetime(2025, 12, 31)


def _random_date(start: datetime, end: datetime) -> datetime:
    delta = end - start
    offset = random.randint(0, int(delta.total_seconds()))
    return start + timedelta(seconds=offset)


def _seasonal_weight(dt: datetime) -> float:
    """Higher order probability in Nov-Dec (holiday season) and Jan (returns/new year)."""
    month = dt.month
    if month in (11, 12):
        return 1.8
    if month == 1:
        return 1.3
    if month in (6, 7):
        return 0.8  # summer dip
    return 1.0


def create_schema(cur: sqlite3.Cursor) -> None:
    cur.executescript("""
        DROP TABLE IF EXISTS support_tickets;
        DROP TABLE IF EXISTS order_items;
        DROP TABLE IF EXISTS orders;
        DROP TABLE IF EXISTS products;
        DROP TABLE IF EXISTS customers;

        CREATE TABLE customers (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            signup_date DATE NOT NULL,
            region TEXT NOT NULL,
            tier TEXT NOT NULL CHECK (tier IN ('free', 'pro', 'enterprise'))
        );

        CREATE TABLE products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            subcategory TEXT NOT NULL,
            cost_price REAL NOT NULL,
            retail_price REAL NOT NULL,
            is_active INTEGER NOT NULL DEFAULT 1
        );

        CREATE TABLE orders (
            id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL REFERENCES customers(id),
            order_date DATE NOT NULL,
            status TEXT NOT NULL,
            total_amount REAL NOT NULL,
            discount_applied REAL NOT NULL DEFAULT 0.0
        );

        CREATE TABLE order_items (
            id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL REFERENCES orders(id),
            product_id INTEGER NOT NULL REFERENCES products(id),
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL
        );

        CREATE TABLE support_tickets (
            id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL REFERENCES customers(id),
            order_id INTEGER REFERENCES orders(id),
            created_at DATETIME NOT NULL,
            resolved_at DATETIME,
            priority TEXT NOT NULL,
            category TEXT NOT NULL
        );

        CREATE INDEX idx_orders_customer ON orders(customer_id);
        CREATE INDEX idx_orders_date ON orders(order_date);
        CREATE INDEX idx_order_items_order ON order_items(order_id);
        CREATE INDEX idx_order_items_product ON order_items(product_id);
        CREATE INDEX idx_tickets_customer ON support_tickets(customer_id);
        CREATE INDEX idx_tickets_order ON support_tickets(order_id);
    """)


def generate_customers(cur: sqlite3.Cursor, count: int = 800) -> list[dict]:
    customers = []
    used_emails: set[str] = set()

    for i in range(1, count + 1):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        name = f"{first} {last}"

        # Ensure unique emails
        base_email = f"{first.lower()}.{last.lower()}"
        email = f"{base_email}@example.com"
        suffix = 1
        while email in used_emails:
            email = f"{base_email}{suffix}@example.com"
            suffix += 1
        used_emails.add(email)

        signup = _random_date(START_DATE - timedelta(days=180), END_DATE - timedelta(days=30))
        region = random.choice(REGIONS)
        tier = random.choices(TIERS, weights=TIER_WEIGHTS, k=1)[0]

        customers.append({
            "id": i, "name": name, "email": email,
            "signup_date": signup.strftime("%Y-%m-%d"),
            "region": region, "tier": tier,
        })

    cur.executemany(
        "INSERT INTO customers (id, name, email, signup_date, region, tier) VALUES (:id, :name, :email, :signup_date, :region, :tier)",
        customers,
    )
    return customers


def generate_products(cur: sqlite3.Cursor) -> list[dict]:
    products = []
    pid = 1

    for category, subcategories in CATEGORIES.items():
        for sub in subcategories:
            # 6 variants per subcategory
            for variant in range(1, 7):
                cost = round(random.uniform(5, 200), 2)
                margin = random.uniform(1.3, 2.5)
                retail = round(cost * margin, 2)
                is_active = 1 if random.random() > 0.1 else 0

                products.append({
                    "id": pid,
                    "name": f"{sub} {'Pro ' if variant > 3 else ''}v{variant}",
                    "category": category,
                    "subcategory": sub,
                    "cost_price": cost,
                    "retail_price": retail,
                    "is_active": is_active,
                })
                pid += 1

    cur.executemany(
        "INSERT INTO products (id, name, category, subcategory, cost_price, retail_price, is_active) VALUES (:id, :name, :category, :subcategory, :cost_price, :retail_price, :is_active)",
        products,
    )
    return products


def generate_orders(
    cur: sqlite3.Cursor,
    customers: list[dict],
    products: list[dict],
    target_orders: int = 5000,
) -> list[dict]:
    active_products = [p for p in products if p["is_active"]]
    orders = []
    order_items = []
    oid = 1
    iid = 1

    # Free-tier customers order less frequently
    tier_order_factor = {"free": 0.6, "pro": 1.2, "enterprise": 2.0}

    # Generate orders weighted by date (seasonal) and tier
    attempts = 0
    while len(orders) < target_orders and attempts < target_orders * 10:
        attempts += 1
        cust = random.choice(customers)
        signup = datetime.strptime(cust["signup_date"], "%Y-%m-%d")

        # Customer can only order after signing up
        order_date = _random_date(max(signup, START_DATE), END_DATE)

        # Apply seasonal weighting — reject some orders in slow months
        if random.random() > _seasonal_weight(order_date) / 1.8:
            continue

        # Apply tier weighting
        if random.random() > tier_order_factor[cust["tier"]] / 2.0:
            continue

        # 1–5 items per order
        num_items = random.choices([1, 2, 3, 4, 5], weights=[30, 35, 20, 10, 5], k=1)[0]
        chosen_products = random.sample(active_products, min(num_items, len(active_products)))

        total = 0.0
        for prod in chosen_products:
            qty = random.choices([1, 2, 3], weights=[60, 30, 10], k=1)[0]
            price = prod["retail_price"]
            total += price * qty
            order_items.append({
                "id": iid, "order_id": oid, "product_id": prod["id"],
                "quantity": qty, "unit_price": price,
            })
            iid += 1

        # Enterprise customers get larger discounts
        discount = 0.0
        if cust["tier"] == "enterprise" and random.random() > 0.4:
            discount = round(total * random.uniform(0.05, 0.20), 2)
        elif cust["tier"] == "pro" and random.random() > 0.7:
            discount = round(total * random.uniform(0.03, 0.10), 2)

        status = random.choice(ORDER_STATUSES)

        orders.append({
            "id": oid,
            "customer_id": cust["id"],
            "order_date": order_date.strftime("%Y-%m-%d"),
            "status": status,
            "total_amount": round(total - discount, 2),
            "discount_applied": discount,
        })
        oid += 1

    cur.executemany(
        "INSERT INTO orders (id, customer_id, order_date, status, total_amount, discount_applied) VALUES (:id, :customer_id, :order_date, :status, :total_amount, :discount_applied)",
        orders,
    )
    cur.executemany(
        "INSERT INTO order_items (id, order_id, product_id, quantity, unit_price) VALUES (:id, :order_id, :product_id, :quantity, :unit_price)",
        order_items,
    )
    return orders


def generate_tickets(
    cur: sqlite3.Cursor,
    customers: list[dict],
    orders: list[dict],
    products: list[dict],
) -> None:
    tickets = []
    tid = 1

    # Build lookup: order_id → list of product categories in that order
    order_categories: dict[int, set[str]] = {}
    # We need order_items to know product categories, but we already inserted them
    # So we'll query from the DB
    cur.execute("""
        SELECT oi.order_id, p.category
        FROM order_items oi JOIN products p ON oi.product_id = p.id
    """)
    for row in cur.fetchall():
        order_categories.setdefault(row[0], set()).add(row[1])

    for order in orders:
        cats = order_categories.get(order["id"], set())
        has_problem_product = bool(cats & PROBLEM_CATEGORIES)

        # Base ticket probability: 8%. Higher for problem products (20%).
        ticket_prob = 0.20 if has_problem_product else 0.08

        if random.random() > ticket_prob:
            continue

        created = datetime.strptime(order["order_date"], "%Y-%m-%d") + timedelta(
            days=random.randint(0, 14),
            hours=random.randint(8, 20),
        )

        # Resolution time: critical = fast, low = slow
        priority = random.choice(TICKET_PRIORITIES)
        resolve_hours = {
            "critical": random.randint(1, 8),
            "high": random.randint(4, 48),
            "medium": random.randint(12, 120),
            "low": random.randint(24, 336),
        }[priority]

        # 15% of tickets are still unresolved
        resolved = None
        if random.random() > 0.15:
            resolved = (created + timedelta(hours=resolve_hours)).strftime("%Y-%m-%d %H:%M:%S")

        category = "product_defect" if has_problem_product and random.random() > 0.4 else random.choice(TICKET_CATEGORIES)

        tickets.append({
            "id": tid,
            "customer_id": order["customer_id"],
            "order_id": order["id"],
            "created_at": created.strftime("%Y-%m-%d %H:%M:%S"),
            "resolved_at": resolved,
            "priority": priority,
            "category": category,
        })
        tid += 1

    # Also add some tickets not tied to orders (account/billing issues)
    for cust in random.sample(customers, k=min(80, len(customers))):
        created = _random_date(START_DATE, END_DATE)
        priority = random.choice(["low", "medium"])
        resolve_hours = random.randint(12, 168)
        resolved = None
        if random.random() > 0.10:
            resolved = (created + timedelta(hours=resolve_hours)).strftime("%Y-%m-%d %H:%M:%S")

        tickets.append({
            "id": tid,
            "customer_id": cust["id"],
            "order_id": None,
            "created_at": created.strftime("%Y-%m-%d %H:%M:%S"),
            "resolved_at": resolved,
            "priority": priority,
            "category": random.choice(["account", "billing", "feature_request"]),
        })
        tid += 1

    cur.executemany(
        "INSERT INTO support_tickets (id, customer_id, order_id, created_at, resolved_at, priority, category) VALUES (:id, :customer_id, :order_id, :created_at, :resolved_at, :priority, :category)",
        tickets,
    )
    print(f"  support_tickets: {len(tickets)} rows")


def main() -> None:
    db_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DB_PATH

    if db_path.exists():
        db_path.unlink()
        print(f"Removed existing {db_path}")

    conn = sqlite3.connect(str(db_path))
    cur = conn.cursor()

    print(f"Seeding {db_path}...")

    create_schema(cur)
    print("  Schema created")

    customers = generate_customers(cur)
    print(f"  customers: {len(customers)} rows")

    products = generate_products(cur)
    print(f"  products: {len(products)} rows")

    orders = generate_orders(cur, customers, products)
    print(f"  orders: {len(orders)} rows")

    generate_tickets(cur, customers, orders, products)

    conn.commit()

    # Quick sanity check
    for table in ["customers", "products", "orders", "order_items", "support_tickets"]:
        count = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  {table}: {count} rows (verified)")

    conn.close()
    print("Done.")


if __name__ == "__main__":
    main()
