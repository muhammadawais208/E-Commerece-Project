from typing import List, Optional
from app.models import Category
from database.connection import get_connection

class CategoryRepository:
    def get_all(self) -> List[Category]:
        conn = get_connection()
        categories = []
        if not conn: return categories
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM categories ORDER BY name ASC")
                for row in cursor.fetchall():
                    categories.append(Category(**row))
        finally:
            conn.close()
        return categories

    def get_by_id(self, category_id: int) -> Optional[Category]:
        conn = get_connection()
        if not conn: return None
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM categories WHERE id = %s LIMIT 1", (category_id,))
                row = cursor.fetchone()
                if row:
                    return Category(**row)
        finally:
            conn.close()
        return None

    def create(self, category: Category) -> bool:
        conn = get_connection()
        if not conn: return False
        try:
            with conn.cursor() as cursor:
                cursor.execute("INSERT INTO categories (name, description) VALUES (%s, %s)", 
                               (category.name, category.description))
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
            
    def update(self, category: Category) -> bool:
        conn = get_connection()
        if not conn: return False
        try:
            with conn.cursor() as cursor:
                cursor.execute("UPDATE categories SET name = %s, description = %s WHERE id = %s", 
                               (category.name, category.description, category.id))
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def delete(self, category_id: int) -> bool:
        conn = get_connection()
        if not conn: return False
        try:
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM categories WHERE id = %s", (category_id,))
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
