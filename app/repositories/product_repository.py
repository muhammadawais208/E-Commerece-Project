from typing import List, Optional
from app.models import Product
from database.connection import get_connection

class ProductRepository:
    def get_by_id(self, product_id: int) -> Optional[Product]:
        conn = get_connection()
        if not conn: return None
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM products WHERE id = %s LIMIT 1", (product_id,))
                row = cursor.fetchone()
                if row:
                    return Product(**row)
        finally:
            conn.close()
        return None

    def get_all(self, search: str = None, category_id: int = None, in_stock_only: bool = False) -> List[Product]:
        conn = get_connection()
        products = []
        if not conn: return products
        try:
            with conn.cursor() as cursor:
                query = "SELECT * FROM products WHERE 1=1"
                params = []
                
                if search:
                    query += " AND (name LIKE %s OR sku LIKE %s)"
                    like_search = f"%{search}%"
                    params.extend([like_search, like_search])
                if category_id:
                    query += " AND category_id = %s"
                    params.append(category_id)
                if in_stock_only:
                    query += " AND stock_quantity > 0"
                    
                query += " ORDER BY id DESC"
                
                cursor.execute(query, tuple(params))
                for row in cursor.fetchall():
                    products.append(Product(**row))
        finally:
            conn.close()
        return products

    def get_out_of_stock(self) -> List[Product]:
        conn = get_connection()
        products = []
        if not conn: return products
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM products WHERE stock_quantity = 0 ORDER BY name ASC")
                for row in cursor.fetchall():
                    products.append(Product(**row))
        finally:
            conn.close()
        return products

    def create(self, product: Product) -> bool:
        conn = get_connection()
        if not conn: return False
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO products (category_id, name, description, price, stock_quantity, sku, is_active, image_path)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (product.category_id, product.name, product.description, product.price, 
                      product.stock_quantity, product.sku, product.is_active, product.image_path))
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def update(self, product: Product) -> bool:
        conn = get_connection()
        if not conn: return False
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    UPDATE products
                    SET category_id = %s, name = %s, description = %s, price = %s, 
                        stock_quantity = %s, sku = %s, is_active = %s, image_path = %s
                    WHERE id = %s
                """, (product.category_id, product.name, product.description, product.price, 
                      product.stock_quantity, product.sku, product.is_active, product.image_path, product.id))
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
            
    def get_product_stats(self, product_id: int) -> tuple[float, int]:
        """Returns (average_rating, review_count)"""
        conn = get_connection()
        if not conn: return (0.0, 0)
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT AVG(rating) as avg_rating, COUNT(id) as review_count
                    FROM reviews
                    WHERE product_id = %s
                """, (product_id,))
                row = cursor.fetchone()
                if row and row['review_count'] > 0:
                    # Convert Decimal to float if necessary
                    return (float(row['avg_rating']), int(row['review_count']))
                return (0.0, 0)
        finally:
            conn.close()
            
    def count_products(self) -> int:
        conn = get_connection()
        if not conn: return 0
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) as total FROM products")
                row = cursor.fetchone()
                return row['total'] if row else 0
        finally:
            conn.close()
