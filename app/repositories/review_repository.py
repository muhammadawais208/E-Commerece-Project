from typing import List, Optional
from app.models import Review
from database.connection import get_connection

class ReviewRepository:
    def get_all(self) -> List[Review]:
        conn = get_connection()
        reviews = []
        if not conn: return reviews
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM reviews ORDER BY id DESC")
                for row in cursor.fetchall():
                    reviews.append(Review(**row))
        finally:
            conn.close()
        return reviews

    def get_by_product_id(self, product_id: int) -> List[Review]:
        conn = get_connection()
        reviews = []
        if not conn: return reviews
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM reviews WHERE product_id = %s ORDER BY id DESC", (product_id,))
                for row in cursor.fetchall():
                    reviews.append(Review(**row))
        finally:
            conn.close()
        return reviews

    def get_by_user_id(self, user_id: int) -> List[Review]:
        conn = get_connection()
        reviews = []
        if not conn: return reviews
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM reviews WHERE user_id = %s ORDER BY id DESC", (user_id,))
                for row in cursor.fetchall():
                    reviews.append(Review(**row))
        finally:
            conn.close()
        return reviews

    def create(self, review: Review) -> bool:
        conn = get_connection()
        if not conn: return False
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO reviews (user_id, product_id, rating, comment)
                    VALUES (%s, %s, %s, %s)
                """, (review.user_id, review.product_id, review.rating, review.comment))
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def delete(self, review_id: int) -> bool:
        conn = get_connection()
        if not conn: return False
        try:
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM reviews WHERE id = %s", (review_id,))
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
