import os
import random
from datetime import datetime, timedelta
from faker import Faker
import psycopg2

fake = Faker()

# Connect to Postgres using environment variables
conn = psycopg2.connect(
    host=os.getenv("POSTGRES_HOST", "db"),
    database=os.getenv("POSTGRES_DB", "mydb"),
    user=os.getenv("POSTGRES_USER", "myuser"),
    password=os.getenv("POSTGRES_PASSWORD", "mypassword")
)
conn.autocommit = True
cur = conn.cursor()

def seed():
    print("🌱 Starting database seeding...")

    # 1. Seed 20 Employees
    print("Adding employees...")
    for i in range(1, 21):
        cur.execute(
            "INSERT INTO employees (first_name, last_name, email, role, hire_date) VALUES (%s, %s, %s, %s, %s)",
            (fake.first_name(), fake.last_name(), f"emp{i}_{fake.unique.email()}", 
             random.choice(['Manager', 'Support', 'Sales', 'Admin']), 
             fake.date_between(start_date='-5y', end_date='today'))
        )

    # 2. Seed 100 Customers
    print("Adding customers...")
    for i in range(1, 101):
        cur.execute(
            "INSERT INTO customers (first_name, last_name, email, phone, address) VALUES (%s, %s, %s, %s, %s)",
            (fake.first_name(), fake.last_name(), f"cust{i}_{fake.unique.email()}", 
             fake.phone_number(), fake.address())
        )

    # 3. Seed 100 Orders (linking to random customers and employees)
    print("Adding orders...")
    for i in range(1, 101):
        cust_id = random.randint(1, 100)
        emp_id = random.randint(1, 20)
        amount = round(random.uniform(10.0, 500.0), 2)
        cur.execute(
            "INSERT INTO orders (customer_id, employee_id, order_date, status, total_amount) VALUES (%s, %s, %s, %s, %s)",
            (cust_id, emp_id, fake.date_time_between(start_date='-1y', end_date='now'), 
             random.choice(['Pending', 'Shipped', 'Delivered', 'Cancelled']), amount)
        )

    # 4. Seed 100 Payments (one for each order)
    print("Adding payments...")
    for i in range(1, 101):
        cur.execute("SELECT total_amount FROM orders WHERE id = %s", (i,))
        amount = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO payments (order_id, payment_date, amount, method) VALUES (%s, %s, %s, %s)",
            (i, fake.date_time_between(start_date='-1y', end_date='now'), amount, 
             random.choice(['Credit Card', 'PayPal', 'Bank Transfer', 'Crypto']))
        )

    # 5. Seed 20 Refunds (random subset of payments)
    print("Adding refunds...")
    refund_payment_ids = random.sample(range(1, 101), 20)
    for p_id in refund_payment_ids:
        cur.execute("SELECT amount FROM payments WHERE id = %s", (p_id,))
        amount = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO refunds (payment_id, refund_date, amount, reason) VALUES (%s, %s, %s, %s)",
            (p_id, fake.date_time_between(start_date='-6m', end_date='now'), amount, 
             random.choice(['Defective item', 'Changed mind', 'Wrong size', 'Late delivery']))
        )

    # 6. Seed 50 Tickets
    print("Adding tickets...")
    for _ in range(50):
        cur.execute(
            "INSERT INTO tickets (customer_id, employee_id, subject, description, status) VALUES (%s, %s, %s, %s, %s)",
            (random.randint(1, 100), random.randint(1, 20), fake.sentence(nb_words=6), 
             fake.paragraph(nb_sentences=3), random.choice(['Open', 'In Progress', 'Resolved', 'Closed']))
        )

    print("✅ Seeding completed successfully!")

if __name__ == "__main__":
    try:
        seed()
    except Exception as e:
        print(f"❌ Error seeding database: {e}")
    finally:
        cur.close()
        conn.close()