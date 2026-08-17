from typing import List, Dict, Any
from app.models import Order, OrderItem
from database.connection import get_connection
from decimal import Decimal

class OrderService:
    def checkout(self, user_id: int, cart_items: List[Dict[str, Any]], shipping_address: str, payment_method: str) -> bool:
        """
        Performs the checkout process inside a database transaction.
        cart_items should be a list of dicts: {'product_id': int, 'quantity': int, 'unit_price': float}
        """
        conn = get_connection()
        if not conn: return False
        
        try:
            with conn.cursor() as cursor:
                # 1. Calculate total and validate stock with row-level locking
                total_amount = Decimal('0.00')
                for item in cart_items:
                    pid = item['product_id']
                    qty = Decimal(str(item['quantity']))
                    price = item['unit_price']
                    
                    # Lock the row for update to prevent concurrent stock changes
                    cursor.execute("SELECT stock_quantity FROM products WHERE id = %s FOR UPDATE", (pid,))
                    product_row = cursor.fetchone()
                    
                    if not product_row or product_row['stock_quantity'] < qty:
                        raise ValueError(f"Insufficient stock for product ID {pid}")
                        
                    total_amount += (qty * price)

                # 2. Insert Order
                cursor.execute("""
                    INSERT INTO orders (user_id, status, total_amount, shipping_address)
                    VALUES (%s, 'CONFIRMED', %s, %s)
                """, (user_id, total_amount, shipping_address))
                order_id = cursor.lastrowid
                
                # 3. Insert Order Items and Update Stock
                for item in cart_items:
                    pid = item['product_id']
                    qty = item['quantity']
                    price = item['unit_price']
                    subtotal = qty * price
                    
                    cursor.execute("""
                        INSERT INTO order_items (order_id, product_id, quantity, unit_price, subtotal)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (order_id, pid, qty, price, subtotal))
                    
                    cursor.execute("""
                        UPDATE products SET stock_quantity = stock_quantity - %s WHERE id = %s
                    """, (qty, pid))
                    
                # 4. Insert Payment Record
                cursor.execute("""
                    INSERT INTO payments (order_id, payment_method, amount, payment_status)
                    VALUES (%s, %s, %s, 'PENDING')
                """, (order_id, payment_method, total_amount))
                
            conn.commit()
            return True
            
        except Exception as e:
            conn.rollback()
            print(f"Checkout Transaction Failed: {e}")
            raise e
        finally:
            conn.close()
