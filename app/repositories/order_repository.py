from typing import List, Optional, Dict, Any
from app.models import Order, OrderItem
from database.connection import get_connection

class OrderRepository:
    def get_by_id(self, order_id: int) -> Optional[Order]:
        conn = get_connection()
        if not conn: return None
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM orders WHERE id = %s LIMIT 1", (order_id,))
                row = cursor.fetchone()
                if row:
                    return Order(**row)
        finally:
            conn.close()
        return None

    def get_by_user_id(self, user_id: int) -> List[Order]:
        conn = get_connection()
        orders = []
        if not conn: return orders
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM orders WHERE user_id = %s ORDER BY id DESC", (user_id,))
                for row in cursor.fetchall():
                    orders.append(Order(**row))
        finally:
            conn.close()
        return orders

    def get_all(self, status: str = None) -> List[Order]:
        conn = get_connection()
        orders = []
        if not conn: return orders
        try:
            with conn.cursor() as cursor:
                if status:
                    cursor.execute("SELECT * FROM orders WHERE status = %s ORDER BY id DESC", (status,))
                else:
                    cursor.execute("SELECT * FROM orders ORDER BY id DESC")
                for row in cursor.fetchall():
                    orders.append(Order(**row))
        finally:
            conn.close()
        return orders

    def get_order_items(self, order_id: int) -> List[OrderItem]:
        conn = get_connection()
        items = []
        if not conn: return items
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM order_items WHERE order_id = %s", (order_id,))
                for row in cursor.fetchall():
                    items.append(OrderItem(**row))
        finally:
            conn.close()
        return items

    def update_status(self, order_id: int, status: str) -> bool:
        conn = get_connection()
        if not conn: return False
        try:
            with conn.cursor() as cursor:
                cursor.execute("UPDATE orders SET status = %s WHERE id = %s", (status, order_id))
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def count_orders(self) -> int:
        conn = get_connection()
        if not conn: return 0
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) as total FROM orders")
                row = cursor.fetchone()
                return row['total'] if row else 0
        finally:
            conn.close()

    def get_total_sales(self) -> float:
        conn = get_connection()
        if not conn: return 0.0
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT SUM(total_amount) as total FROM orders WHERE status != 'CANCELLED'")
                row = cursor.fetchone()
                return float(row['total']) if row and row['total'] else 0.0
        finally:
            conn.close()
