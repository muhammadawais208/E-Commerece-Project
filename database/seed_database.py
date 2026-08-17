import os
import sys
import random
from datetime import datetime, timedelta
from faker import Faker
from argon2 import PasswordHasher

# Add the parent directory to sys.path so we can import database.connection
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.connection import get_connection

fake = Faker()
ph = PasswordHasher()

# Target counts
NUM_USERS = 100
NUM_CATEGORIES = 10
NUM_PRODUCTS = 200
NUM_ORDERS = 500
NUM_ORDER_ITEMS = 1000
NUM_PAYMENTS = 500
NUM_REVIEWS = 300

def seed_database():
    conn = get_connection()
    if not conn:
        print("Cannot connect to database. Exiting seed script.")
        return

    try:
        with conn.cursor() as cursor:
            # Disable foreign key checks for truncation
            cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
            print("Truncating tables...")
            cursor.execute("TRUNCATE TABLE reviews;")
            cursor.execute("TRUNCATE TABLE payments;")
            cursor.execute("TRUNCATE TABLE order_items;")
            cursor.execute("TRUNCATE TABLE orders;")
            cursor.execute("TRUNCATE TABLE products;")
            cursor.execute("TRUNCATE TABLE categories;")
            cursor.execute("TRUNCATE TABLE users;")
            cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")
            conn.commit()

            print("Seeding Users...")
            user_ids = []
            
            # Create Demo Accounts
            admin_hash = ph.hash("Admin@12345")
            customer_hash = ph.hash("Customer@12345")
            
            cursor.execute("""
                INSERT INTO users (full_name, email, password_hash, phone, address, role, is_active)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, ('System Admin', 'admin@example.com', admin_hash, '1234567890', 'Admin HQ', 'ADMIN', True))
            user_ids.append(cursor.lastrowid)
            
            cursor.execute("""
                INSERT INTO users (full_name, email, password_hash, phone, address, role, is_active)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, ('Demo Customer', 'customer@example.com', customer_hash, '0987654321', 'Customer St.', 'CUSTOMER', True))
            user_ids.append(cursor.lastrowid)

            # Generate other users
            default_password = ph.hash("User@1234")
            for _ in range(NUM_USERS - 2):
                name = fake.name()
                email = fake.unique.email()
                phone = fake.phone_number()[:20]
                address = fake.address().replace('\n', ', ')
                cursor.execute("""
                    INSERT INTO users (full_name, email, password_hash, phone, address, role)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (name, email, default_password, phone, address, 'CUSTOMER'))
                user_ids.append(cursor.lastrowid)
            
            print("Seeding Categories...")
            category_ids = []
            categories = ['Electronics', 'Computers', 'Smartphones', 'Home Appliances', 
                          'Books', 'Clothing', 'Sports', 'Toys', 'Automotive', 'Health & Beauty']
            for cat_name in categories:
                desc = fake.sentence(nb_words=10)
                cursor.execute("""
                    INSERT INTO categories (name, description)
                    VALUES (%s, %s)
                """, (cat_name, desc))
                category_ids.append(cursor.lastrowid)
                
            print("Seeding Products...")
            product_ids = []
            for _ in range(NUM_PRODUCTS):
                cat_id = random.choice(category_ids)
                name = fake.company() + " " + fake.word().capitalize()
                desc = fake.paragraph(nb_sentences=3)
                price = round(random.uniform(5.0, 1500.0), 2)
                stock = random.randint(0, 500)
                sku = fake.unique.bothify(text='SKU-????-####').upper()
                cursor.execute("""
                    INSERT INTO products (category_id, name, description, price, stock_quantity, sku)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (cat_id, name, desc, price, stock, sku))
                product_ids.append(cursor.lastrowid)
                
            print("Seeding Orders & Items & Payments...")
            order_ids = []
            # We need to maintain a record of product prices for the order items
            cursor.execute("SELECT id, price FROM products")
            products_data = {row['id']: row['price'] for row in cursor.fetchall()}
            
            statuses = ['PENDING', 'CONFIRMED', 'PROCESSING', 'SHIPPED', 'DELIVERED', 'CANCELLED']
            payment_methods = ['Cash on Delivery', 'Credit/Debit Card', 'Bank Transfer']
            
            items_seeded = 0
            for i in range(NUM_ORDERS):
                u_id = random.choice(user_ids)
                order_date = fake.date_time_between(start_date='-2y', end_date='now')
                status = random.choices(statuses, weights=[10, 10, 10, 20, 40, 10])[0]
                addr = fake.address().replace('\n', ', ')
                
                # We will update total_amount after generating items
                cursor.execute("""
                    INSERT INTO orders (user_id, order_date, status, total_amount, shipping_address)
                    VALUES (%s, %s, %s, %s, %s)
                """, (u_id, order_date, status, 0.00, addr))
                o_id = cursor.lastrowid
                order_ids.append(o_id)
                
                # Generate 1 to 5 items for this order
                num_items = random.randint(1, 5)
                order_total = 0.00
                chosen_products = random.sample(product_ids, k=num_items)
                
                for p_id in chosen_products:
                    qty = random.randint(1, 4)
                    unit_price = float(products_data[p_id])
                    subtotal = round(qty * unit_price, 2)
                    order_total += subtotal
                    
                    cursor.execute("""
                        INSERT INTO order_items (order_id, product_id, quantity, unit_price, subtotal)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (o_id, p_id, qty, unit_price, subtotal))
                    items_seeded += 1
                
                # Update order total
                cursor.execute("""
                    UPDATE orders SET total_amount = %s WHERE id = %s
                """, (order_total, o_id))
                
                # Generate Payment (limit to NUM_PAYMENTS)
                if i < NUM_PAYMENTS:
                    p_method = random.choice(payment_methods)
                    p_status = 'PAID' if status in ['SHIPPED', 'DELIVERED'] else 'PENDING'
                    if status == 'CANCELLED':
                        p_status = 'REFUNDED'
                    tx_ref = fake.unique.bothify(text='TXN-##########') if p_method != 'Cash on Delivery' else None
                    paid_at = order_date + timedelta(hours=random.randint(1, 48)) if p_status == 'PAID' else None
                    
                    cursor.execute("""
                        INSERT INTO payments (order_id, payment_method, amount, payment_status, transaction_reference, paid_at)
                        VALUES (%s, %s, %s, %s, %s, %s)
                    """, (o_id, p_method, order_total, p_status, tx_ref, paid_at))

            print("Seeding Reviews...")
            # Generate valid user-product pairs to ensure uniqueness constraint
            review_pairs = set()
            while len(review_pairs) < NUM_REVIEWS:
                u_id = random.choice(user_ids)
                p_id = random.choice(product_ids)
                review_pairs.add((u_id, p_id))
                
            for u_id, p_id in review_pairs:
                rating = random.randint(1, 5)
                comment = fake.paragraph(nb_sentences=2) if random.random() > 0.2 else None
                cursor.execute("""
                    INSERT INTO reviews (user_id, product_id, rating, comment)
                    VALUES (%s, %s, %s, %s)
                """, (u_id, p_id, rating, comment))

            conn.commit()
            print("Database successfully seeded!")
            print(f"Users: {len(user_ids)}")
            print(f"Categories: {len(category_ids)}")
            print(f"Products: {len(product_ids)}")
            print(f"Orders: {len(order_ids)}")
            print(f"Order Items: {items_seeded}")
            print(f"Payments: {NUM_PAYMENTS}")
            print(f"Reviews: {len(review_pairs)}")

    except Exception as e:
        conn.rollback()
        print(f"An error occurred: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    seed_database()
