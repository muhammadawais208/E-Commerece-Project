from typing import List, Optional
from app.models import Payment
from database.connection import get_connection

class PaymentRepository:
    def get_by_order_id(self, order_id: int) -> Optional[Payment]:
        conn = get_connection()
        if not conn: return None
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM payments WHERE order_id = %s LIMIT 1", (order_id,))
                row = cursor.fetchone()
                if row:
                    return Payment(**row)
        finally:
            conn.close()
        return None

    def get_all(self) -> List[Payment]:
        conn = get_connection()
        payments = []
        if not conn: return payments
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM payments ORDER BY id DESC")
                for row in cursor.fetchall():
                    payments.append(Payment(**row))
        finally:
            conn.close()
        return payments
        
    def update_status(self, payment_id: int, status: str) -> bool:
        conn = get_connection()
        if not conn: return False
        try:
            with conn.cursor() as cursor:
                cursor.execute("UPDATE payments SET payment_status = %s WHERE id = %s", (status, payment_id))
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
