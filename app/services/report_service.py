from typing import List, Dict, Any
from database.connection import get_connection

class ReportService:
    """
    Handles analytical queries required by the assignment (Intermediate SQL Queries).
    """

    def get_top_5_products(self) -> List[Dict[str, Any]]:
        """
        Intermediate SQL Query 1: Top 5 best-selling products.
        Uses JOIN, GROUP BY, SUM, ORDER BY, LIMIT
        """
        conn = get_connection()
        if not conn: return []
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT p.name, SUM(oi.quantity) as total_sold
                    FROM order_items oi
                    JOIN products p ON oi.product_id = p.id
                    JOIN orders o ON oi.order_id = o.id
                    WHERE o.status != 'CANCELLED'
                    GROUP BY p.id, p.name
                    ORDER BY total_sold DESC
                    LIMIT 5
                """)
                return cursor.fetchall()
        finally:
            conn.close()

    def get_monthly_sales(self, year: int) -> List[Dict[str, Any]]:
        """
        Intermediate SQL Query 4: Monthly sales.
        Groups sales by month for a given year.
        """
        conn = get_connection()
        if not conn: return []
        try:
            with conn.cursor() as cursor:
                # Optimized range query approach avoiding YEAR() function on column
                start_date = f"{year}-01-01 00:00:00"
                end_date = f"{year+1}-01-01 00:00:00"
                
                cursor.execute("""
                    SELECT MONTH(order_date) as month, SUM(total_amount) as revenue
                    FROM orders
                    WHERE status IN ('CONFIRMED', 'PROCESSING', 'SHIPPED', 'DELIVERED')
                      AND order_date >= %s AND order_date < %s
                    GROUP BY MONTH(order_date)
                    ORDER BY month ASC
                """, (start_date, end_date))
                return cursor.fetchall()
        finally:
            conn.close()

    def get_highly_rated_products(self) -> List[Dict[str, Any]]:
        """
        Intermediate SQL Query 5: Products with average rating above 4.
        Uses AVG(), GROUP BY, HAVING
        """
        conn = get_connection()
        if not conn: return []
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT p.name, AVG(r.rating) as avg_rating, COUNT(r.id) as review_count
                    FROM products p
                    JOIN reviews r ON p.id = r.product_id
                    GROUP BY p.id, p.name
                    HAVING AVG(r.rating) >= 4.0
                    ORDER BY avg_rating DESC
                """)
                return cursor.fetchall()
        finally:
            conn.close()
            
    def get_top_customers(self) -> List[Dict[str, Any]]:
        """
        Intermediate SQL Query 3: Customer with most orders.
        """
        conn = get_connection()
        if not conn: return []
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT u.full_name, u.email, COUNT(o.id) as order_count, SUM(o.total_amount) as total_spent
                    FROM users u
                    JOIN orders o ON u.id = o.user_id
                    WHERE o.status != 'CANCELLED'
                    GROUP BY u.id, u.full_name, u.email
                    ORDER BY order_count DESC
                    LIMIT 10
                """)
                return cursor.fetchall()
        finally:
            conn.close()
